# SPDX-License-Identifier: MIT
"""Optional per-account automatic sleep and screen locking. Leave personal sway configs alone."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import settings

CONFIG = settings.CONFIG / 'erdos/idle.json'
UNIT = 'erdos-idle.service'
LOCK = '/usr/bin/erdos-lock'


def missing():
    return [name for name in ('swaylock', 'swayidle') if not shutil.which(name)]


SHORTCUT = ('W-l', 'erdos-lock')


def add_shortcut():
    original = settings.keyboard_source()
    keys = [key for key, _ in settings.keyboard()]
    custom = settings.custom_keyboard()
    updated = settings.save_keyboard(keys, [*custom, SHORTCUT], original)
    return original, updated


def read():
    prefs = dict(style='config', color='202326', minutes=10, automatic=False, sleep=False, suspend_minutes=0)
    if CONFIG.exists():
        prefs.update(json.loads(CONFIG.read_text()))
    if (prefs['style'] not in ('config', 'blur', 'solid')
            or not re.fullmatch('[0-9a-fA-F]{6}', prefs['color'])
            or any(type(prefs[key]) is not bool for key in ('automatic', 'sleep'))
            or type(prefs['suspend_minutes']) is not int or not 0 <= prefs['suspend_minutes'] <= 1440
            or type(prefs['minutes']) is not int or not 1 <= prefs['minutes'] <= 240):
        raise ValueError('Check your ErdOS idle settings in ' + str(CONFIG))
    return prefs


def enabled(prefs):
    return prefs['automatic'] or prefs['sleep'] or bool(prefs['suspend_minutes'])


def watch_args(prefs):
    args = ['swayidle', '-w', '-C', '/dev/null']
    if prefs['automatic']:
        args.extend(['timeout', str(prefs['minutes'] * 60), LOCK])
    if prefs['sleep']:
        args.extend(['before-sleep', LOCK])
    if prefs['suspend_minutes']:
        # Let swayidle handle logind's before-sleep notification while suspending.
        args.extend(['timeout', str(prefs['suspend_minutes'] * 60),
                     '/usr/bin/systemctl --no-block suspend'])
    return args


def other_handler():
    result = subprocess.run(['pgrep', '-u', str(os.getuid()), '-x', 'swayidle'],
                            capture_output=True, text=True)
    if result.returncode == 1:
        return False
    if result.returncode:
        raise RuntimeError('Could not check for another swayidle process.')
    owned = settings.run('systemctl', '--user', 'show', '-p', 'MainPID', '--value', UNIT)
    return any(pid != owned for pid in result.stdout.split())


def check_start(prefs):
    absent = missing()
    if 'swayidle' in absent:
        raise RuntimeError('Install swayidle to use automatic sleep or locking.')
    if 'swaylock' in absent and (prefs['automatic'] or prefs['sleep']):
        raise RuntimeError('Install swaylock before enabling automatic locking.')
    if other_handler():
        raise RuntimeError('Another swayidle is running. Stop it and disable its startup entry before using the ErdOS idle timer.')


def login():
    prefs = read()
    if enabled(prefs):
        check_start(prefs)
        settings.run('systemctl', '--user', 'restart', UNIT)


def save(changes):
    # Sleep and lock controls save independently, including during one Apply.
    previous = read()
    prefs = {**previous, **changes}
    changed = watch_args(previous) != watch_args(prefs)
    if enabled(prefs):
        check_start(prefs)
    original = CONFIG.read_text() if CONFIG.exists() else None
    settings.write(CONFIG, json.dumps(prefs) + '\n')
    try:
        if enabled(prefs):
            settings.run('systemctl', '--user', 'restart' if changed else 'start', UNIT)
            if settings.run('systemctl', '--user', 'is-active', UNIT) != 'active':
                raise RuntimeError('The idle monitor did not start.')
        elif enabled(previous):
            settings.run('systemctl', '--user', 'stop', UNIT)
    except Exception:
        if original is None:
            CONFIG.unlink(missing_ok=True)
        else:
            settings.write(CONFIG, original)
        if enabled(previous):
            settings.run('systemctl', '--user', 'restart', UNIT)
        raise


def blurred_wallpaper():
    # Downsample before smoothing. Only the wallpaper enters this in-memory PNG.
    import gi
    gi.require_version('GdkPixbuf', '2.0')
    from gi.repository import GdkPixbuf
    image = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(settings.selected_wallpaper_path()), 512, 512, True)
    width, height = image.get_width(), image.get_height()
    for factor in (12, 16):
        image = image.scale_simple(max(1, width // factor), max(1, height // factor),
                                   GdkPixbuf.InterpType.BILINEAR)
        image = image.scale_simple(width, height, GdkPixbuf.InterpType.BILINEAR)
    return image.save_to_bufferv('png', [], [])[1]


def launch():
    if sys.argv[1:] == ['--watch']:
        prefs = read()
        if enabled(prefs):
            args = watch_args(prefs)
            os.execvp(args[0], args)
        return
    if sys.argv[1:]:
        raise SystemExit('Usage: erdos-lock [--watch]')
    # -f returns only after locking. swayidle -w waits for this before sleep.
    args = ['swaylock', '-f']
    try:
        prefs = read()
        if prefs['style'] != 'config':
            args.extend(['-C', '/dev/null', '-c', prefs['color']])
        if prefs['style'] == 'blur':
            png = blurred_wallpaper()
            # The image loader resolves /proc/self/fd links. Give it a private
            # runtime file until swaylock confirms the screen is locked.
            with tempfile.NamedTemporaryFile(dir=os.environ['XDG_RUNTIME_DIR'], suffix='.png') as image:
                image.write(png)
                image.flush()
                result = subprocess.run([*args, '-s', 'fill', '-i', image.name])
                raise SystemExit(result.returncode)
    except Exception as error:
        print(f'Lock screen appearance unavailable: {error}', file=sys.stderr)
        args = ['swaylock', '-f', '-C', '/dev/null', '-c', '202326']
    os.execvp('swaylock', args)

# SPDX-License-Identifier: MIT
"""Small, per-user settings backend. No resident service or root access."""
import configparser
import ctypes
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
SYSTEM_GESTURES = Path('/etc/erdos/gestures.conf')
PREFERENCES = CONFIG / 'erdos/settings.json'
DEFAULT_WALLPAPER = Path('/usr/share/erdos/backgrounds/default.png')
DEFAULTS = dict(terminal_app='system', background='#202326', background_image=False, background_layout='fill', natural=True, tapping=True, clickfinger=True,
                speed=0.0, disable_while_typing=True, disable_on_mouse=False,
                automatic_displays=True, dynamic_workspaces=True, workspace_count=2, super_overview=True, menu_touchpad=True, menu_mouse=True)
NS = ''

# Stock startup script from before ErdOS shipped its own authorization prompt.
LEGACY_AUTOSTART = b"""#!/bin/sh
export XDG_CURRENT_DESKTOP=labwc
export XDG_SESSION_DESKTOP=labwc
export XDG_SESSION_TYPE=wayland
dbus-update-activation-environment --systemd WAYLAND_DISPLAY DISPLAY XDG_CURRENT_DESKTOP XDG_SESSION_DESKTOP XDG_SESSION_TYPE
erdos-settings --apply-session
lxpolkit &
"""


def run(*args, input=None, timeout=20):
    result = subprocess.run(args, input=input, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=timeout,
                            env={**os.environ, 'LC_ALL': 'C'})
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or f'{args[0]} failed')
    return result.stdout.strip()


def write(path, content):
    """Atomic replacement, private new files, one previous version for recovery."""
    if path.is_symlink():
        path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup = path.with_name(path.name + '.previous')
        backup.write_bytes(path.read_bytes())
        backup.chmod(0o600)
    fd, name = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(content)
            if path.exists():
                os.fchmod(stream.fileno(), path.stat().st_mode & 0o777)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


SESSION_KEYS = {'dynamic_workspaces', 'workspace_count', 'super_overview', 'menu_touchpad'}


def preferences():
    saved = json.loads(PREFERENCES.read_text()) if PREFERENCES.exists() else {}
    prefs = {**DEFAULTS, 'background_image': DEFAULT_WALLPAPER.is_file(),
             **{key: value for key, value in saved.items() if key not in SESSION_KEYS}}
    session = configparser.ConfigParser(interpolation=None)
    session.read(CONFIG / 'erdos/session.ini')
    for key in SESSION_KEYS:
        if session.has_option('session', key):
            read = session.getint if key == 'workspace_count' else session.getboolean
            prefs[key] = read('session', key)
    return prefs


def save_preferences(**values):
    # The compositor and Settings share session.ini. Leave personal keys in
    # that file alone when saving an unrelated preference.
    session_values = {key: values.pop(key) for key in SESSION_KEYS & values.keys()}
    if session_values:
        from gi.repository import GLib
        path = CONFIG / 'erdos/session.ini'
        session = GLib.KeyFile()
        if path.exists():
            session.load_from_file(str(path), GLib.KeyFileFlags.KEEP_COMMENTS)
        for key, value in session_values.items():
            session.set_string('session', key, str(value).lower())
        write(path, session.to_data()[0])
    if values:
        saved = json.loads(PREFERENCES.read_text()) if PREFERENCES.exists() else {}
        saved.update(values)
        write(PREFERENCES, json.dumps(saved, indent=2) + '\n')
    return preferences()


TOUCHPAD_FIELDS = {
    'natural': ('naturalScroll', 'yes', 'no'),
    'tapping': ('tap', 'yes', 'no'),
    'clickfinger': ('clickMethod', 'clickfinger', 'buttonAreas'),
    'disable_while_typing': ('disableWhileTyping', 'yes', 'no'),
    'disable_on_mouse': ('sendEventsMode', 'disabledOnExternalMouse', 'yes'),
}


def touchpad_values():
    _, _, root = labwc_config()
    device = root.find("libinput/device[@category='touchpad']")
    prefs = {key: DEFAULTS[key] for key in (*TOUCHPAD_FIELDS, 'speed')}
    if device is not None:
        for key, (name, enabled, _) in TOUCHPAD_FIELDS.items():
            value = device.findtext(name, device.get(name))
            if value is not None:
                prefs[key] = value.lower() in ('yes', 'true', '1') if enabled == 'yes' else value.lower() == enabled.lower()
        prefs['speed'] = float(device.findtext('pointerSpeed', device.get('pointerSpeed', '0')))
    return prefs


def touchpad(prefs):
    path, source, root = labwc_config()
    libinput = root.find('libinput')
    if libinput is None:
        libinput = ET.SubElement(root, 'libinput')
    device = libinput.find("device[@category='touchpad']")
    if device is None:
        device = ET.SubElement(libinput, 'device', {'category': 'touchpad'})
    values = {name: enabled if prefs[key] else disabled
              for key, (name, enabled, disabled) in TOUCHPAD_FIELDS.items() if key in prefs}
    if 'speed' in prefs:
        values['pointerSpeed'] = str(prefs['speed'])
    for name, value in values.items():
        if name in device.attrib:
            device.set(name, value)
        node = device.find(name)
        if node is None and name not in device.attrib:
            node = ET.SubElement(device, name)
        if node is not None:
            node.text = value
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')


WALLPAPER_MODES = {'fill': 'fill', 'fit': 'fit', 'center': 'center', 'tile': 'tile'}


def wallpaper_path():
    return CONFIG / 'erdos/background-image'


def selected_wallpaper_path():
    custom = wallpaper_path()
    return custom if custom.is_file() else DEFAULT_WALLPAPER


def validate_background(path):
    import gi
    gi.require_version('GdkPixbuf', '2.0')
    from gi.repository import GdkPixbuf
    try:
        GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 1, 1, True)
    except Exception as error:
        raise ValueError('This file cannot be decoded. Try PNG or JPEG.') from error


def apply_background(prefs=None):
    run('systemctl', '--user', 'restart', 'erdos-background.service')


def set_background(color, image=False, layout='fill', source=None):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
        raise ValueError('Choose a valid desktop color.')
    if layout not in WALLPAPER_MODES:
        raise ValueError('Choose a valid image layout.')
    path = wallpaper_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    candidate = None
    try:
        if image:
            selected = Path(source).expanduser() if source else selected_wallpaper_path()
            if not selected.is_file():
                raise ValueError('Choose a readable image file first.')
            if source:
                fd, name = tempfile.mkstemp(prefix='.background-', dir=path.parent)
                candidate = Path(name)
                with os.fdopen(fd, 'wb') as target, selected.open('rb') as original:
                    shutil.copyfileobj(original, target)
                validate_background(candidate)
                os.replace(candidate, path)
            else:
                validate_background(selected)
        save_preferences(background=color, background_image=bool(image), background_layout=layout)
        if not image:
            path.unlink(missing_ok=True)  # Only our private copy; never the user's original.
        apply_background()
    finally:
        if candidate:
            candidate.unlink(missing_ok=True)


def desktop_appearance():
    from gi.repository import Gio
    source=Gio.SettingsSchemaSource.get_default()
    schema=source.lookup('org.gnome.desktop.interface',True) if source else None
    if schema is None or not schema.has_key('color-scheme'):
        return None
    return Gio.Settings.new_full(schema,None,None)


def prefers_dark(fallback=True):
    interface=desktop_appearance()
    value=interface.get_string('color-scheme') if interface else 'default'
    return True if value=='prefer-dark' else False if value=='prefer-light' else fallback


def set_color_scheme(dark, initialize=False):
    from gi.repository import Gio
    interface=desktop_appearance()
    if interface is None:
        raise RuntimeError('System color-scheme support is unavailable. Check gsettings-desktop-schemas.')
    if initialize and interface.get_user_value('color-scheme') is not None:
        return
    if not interface.set_string('color-scheme','prefer-dark' if dark else 'prefer-light'):
        raise RuntimeError('Could not save the system color scheme. Check your desktop settings permissions.')
    Gio.Settings.sync()


def theme_roots():
    user_data = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
    system_data = os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share:/opt/share'
    return (Path.home() / '.themes', user_data / 'themes',
            *(Path(path) / 'themes' for path in system_data.split(':') if path))


def theme_names(*patterns):
    return {path.parent.parent.name for root in theme_roots()
            for pattern in patterns for path in root.glob(pattern) if path.is_file()}


def icon_theme_names(search_paths):
    names = set()
    for search_path in search_paths:
        for path in Path(search_path).glob('*/index.theme'):
            parser = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                parser.read(path)
                if parser.get('Icon Theme', 'Directories', fallback='').strip():
                    names.add(path.parent.name)
            except (configparser.Error, UnicodeError, OSError):
                continue
    return names


def update_labwc(path, source, updated):
    if source == updated:
        return
    write(path, updated)
    try:
        run('labwc', '--reconfigure')
    except Exception:
        if source is None:
            path.unlink(missing_ok=True)
        else:
            write(path, source)
        raise


def parse_config_xml(text):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True, insert_pis=True))
    return ET.fromstring(text, parser)


def labwc_config():
    path = CONFIG / 'labwc/rc.xml'
    source = path.read_text() if path.exists() else None
    root = parse_config_xml(source) if source is not None else ET.Element('labwc_config')
    return path, source, root


def mouse_values():
    _, _, root = labwc_config()
    node = root.find("libinput/device[@category='non-touch']")
    value = node.findtext if node is not None else lambda key, default: default
    return dict(speed=float(value('pointerSpeed', '0')), scroll=float(value('scrollFactor', '1')),
                natural=value('naturalScroll', 'no') == 'yes', left=value('leftHanded', 'no') == 'yes',
                profile=value('accelProfile', '') or 'default')


def set_mouse(speed, scroll, natural, left, profile):
    if not (-1 <= speed <= 1 and 0.1 <= scroll <= 5 and profile in ('default', 'flat', 'adaptive')):
        raise ValueError('Invalid mouse settings.')
    path, source, root = labwc_config()
    libinput = root.find('libinput')
    if libinput is None:
        libinput = ET.SubElement(root, 'libinput')
    device = libinput.find("device[@category='non-touch']")
    if device is None:
        device = ET.SubElement(libinput, 'device', {'category': 'non-touch'})
    values = dict(pointerSpeed=f'{speed:.2f}', scrollFactor=f'{scroll:.2f}',
                  naturalScroll='yes' if natural else 'no', leftHanded='yes' if left else 'no',
                  accelProfile=profile if profile != 'default' else None)
    for key, value in values.items():
        node = device.find(key)
        if value is None:
            if node is not None:
                device.remove(node)
            continue
        if node is None:
            node = ET.SubElement(device, key)
        node.text = value
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')


XKB_LAYOUT_KEYS = ('XKB_DEFAULT_LAYOUT', 'XKB_DEFAULT_VARIANT', 'XKB_DEFAULT_OPTIONS')


def keyboard_layout_options():
    catalog = ET.parse('/usr/share/X11/xkb/rules/evdev.xml')
    layouts = {}
    for node in catalog.findall('layoutList/layout'):
        name = node.findtext('configItem/name')
        layouts[name] = {v.text for v in node.findall('variantList/variant/configItem/name')}
    switches = {node.findtext('configItem/name'): node.findtext('configItem/description')
                for node in catalog.findall('optionList/group/option')
                if node.findtext('configItem/name', '').startswith('grp:')}
    return layouts, switches


def keyboard_layout_labels():
    catalog = ET.parse('/usr/share/X11/xkb/rules/evdev.xml')
    names, variants = {}, {}
    for node in catalog.findall('layoutList/layout'):
        name = node.findtext('configItem/name')
        names[name] = node.findtext('configItem/description', name)
        variants[name] = {variant.findtext('configItem/name'):
                          variant.findtext('configItem/description')
                          for variant in node.findall('variantList/variant')}
    return names, variants


def keyboard_environment(source):
    values = {key: os.environ.get(key, '') for key in XKB_LAYOUT_KEYS}
    for line in source.splitlines():
        key, _, value = line.partition('=')
        if key.strip() in values:
            values[key.strip()] = value.strip()
    return values


def keyboard_layout():
    path = CONFIG / 'labwc/environment'
    values = keyboard_environment(path.read_text() if path.exists() else '')
    layouts, variants, options = (values[key] for key in XKB_LAYOUT_KEYS)
    switch = next((option for option in options.split(',') if option.startswith('grp:')), '')
    return layouts or 'us', variants, switch


def set_keyboard_layout(layouts, variants, switch):
    catalog, switches = keyboard_layout_options()
    layouts = [value.strip() for value in layouts.split(',')]
    variants = [value.strip() for value in variants.split(',')] if variants.strip() else []
    if not 1 <= len(layouts) <= 4 or any(layout not in catalog for layout in layouts):
        raise ValueError('Enter one to four valid keyboard layout codes, such as us,gb.')
    if len(variants) > len(layouts) or any(variant and variant not in catalog[layout]
                                          for layout, variant in zip(layouts, variants)):
        raise ValueError('Enter variants in layout order, with commas for blank entries.')
    if switch and (switch not in switches or len(layouts) < 2):
        raise ValueError('Choose at least two layouts to use a switching shortcut.')
    path = CONFIG / 'labwc/environment'
    source = path.read_text() if path.exists() else None
    values = keyboard_environment(source or '')
    options = [value for value in values['XKB_DEFAULT_OPTIONS'].split(',')
               if value and not value.startswith('grp:')]
    if switch:
        options.append(switch)
    new_values = dict(zip(XKB_LAYOUT_KEYS, (','.join(layouts), ','.join(variants), ','.join(options))))
    lines = [line for line in (source or '').splitlines() if line.partition('=')[0].strip() not in new_values]
    lines.extend(f'{key}={value}' for key, value in new_values.items())
    update_labwc(path, source, '\n'.join(lines) + '\n')


def labwc_theme():
    path = CONFIG / 'labwc/rc.xml'
    return ET.parse(path).findtext('theme/name', '').strip() if path.exists() else ''


def set_labwc_theme(name):
    path, source, root = labwc_config()
    theme = root.find('theme')
    if theme is None:
        if not name:
            return
        theme = ET.SubElement(root, 'theme')
    node = theme.find('name')
    if name == theme.findtext('name', '').strip():
        return
    if not name:
        theme.remove(node)
    else:
        if node is None:
            node = ET.SubElement(theme, 'name')
        node.text = name
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')


def gtk_settings_file():
    from gi.repository import GLib
    path = CONFIG / 'gtk-3.0/settings.ini'
    source = path.read_text() if path.exists() else None
    settings = GLib.KeyFile()
    if source:
        flags = GLib.KeyFileFlags.KEEP_COMMENTS | GLib.KeyFileFlags.KEEP_TRANSLATIONS
        settings.load_from_bytes(GLib.Bytes.new(source.encode()), flags)
    return path, source, settings


def gtk_settings_values():
    _, _, settings = gtk_settings_file()
    if not settings.has_group('Settings'):
        return {}
    return {key: settings.get_string('Settings', key) for key in settings.get_keys('Settings')[0]}


def gtk_settings_changes(values):
    path, source, settings = gtk_settings_file()
    keys = settings.get_keys('Settings')[0] if settings.has_group('Settings') else ()
    if all(key in keys and settings.get_string('Settings', key) == value for key, value in values.items()):
        return path, source, source
    for key, value in values.items():
        settings.set_string('Settings', key, value)
    return path, source, settings.to_data()[0]


def set_gtk_appearance(theme, font, dark, icon_theme):
    path, source, updated = gtk_settings_changes({'gtk-theme-name': theme, 'gtk-font-name': font,
        'gtk-application-prefer-dark-theme': str(dark).lower(), 'gtk-icon-theme-name': icon_theme})
    if updated != source:
        write(path, updated)
    set_color_scheme(dark)


def accent_files():
    return (CONFIG / 'labwc/themerc-override', CONFIG / 'gtk-3.0/gtk.css')


def accent_block(path):
    source = path.read_text() if path.exists() else ''
    if path.name == 'gtk.css':
        begin, end = '/* ErdOS accent begin */', '/* ErdOS accent end */'
    else:
        begin, end = '# ErdOS accent begin', '# ErdOS accent end'
    pattern = re.compile(r'^' + re.escape(begin) + r'\n(.*?)^' + re.escape(end) + r'(?:\n|$)', re.M | re.S)
    return source, pattern, begin, end


def accents():
    colors = []
    shared = False
    for path in accent_files():
        source, pattern, _, _ = accent_block(path)
        block = pattern.search(source)
        color = re.search(r'#[0-9a-fA-F]{6}', block[1]) if block else None
        colors.append(color[0].lower() if color else None)
        if path.name == 'gtk.css' and block:
            shared = block[1].startswith('/* Follow the desktop accent */\n')
    return (*colors, shared)


def accent_foreground(color):
    rgb = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in rgb]
    luminance = sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))
    return '#000000' if luminance >= 0.179 else '#ffffff'


def save_accents(desktop, applications, shared=False):
    if shared:
        applications = desktop
    for color in (desktop, applications):
        if color is not None and not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
            raise ValueError('Choose a valid accent color.')
    changes = []
    for path, color in zip(accent_files(), (desktop, applications)):
        source, pattern, begin, end = accent_block(path)
        updated = pattern.sub('', source)
        rules = ''
        if color:
            foreground = accent_foreground(color)
            if path.name == 'gtk.css':
                rules = (
                    f'@define-color theme_selected_bg_color {color};\n'
                    f'@define-color theme_selected_fg_color {foreground};\n'
                    'menu menuitem:hover, row:selected, .view:selected,\n'
                    'iconview cell:selected, treeview.view:selected, text selection,\n'
                    'switch:checked, check:checked, radio:checked, scale highlight,\n'
                    'progressbar progress, button.suggested-action {\n'
                    '  background-image: none;\n'
                    '  background-color: @theme_selected_bg_color;\n'
                    '  color: @theme_selected_fg_color;\n'
                    '}\n'
                )
            else:
                rules = (f'menu.items.active.bg.color: {color}\n'
                         f'menu.items.active.text.color: {foreground}\n')
        if path.name == 'gtk.css' and shared:
            rules = '/* Follow the desktop accent */\n' + rules
        if rules:
            if updated and not updated.endswith('\n'):
                updated += '\n'
            updated += f'{begin}\n{rules}{end}\n'
        if updated != source:
            changes.append((path, source if path.exists() else None, updated))

    written = []
    try:
        for path, previous, updated in changes:
            write(path, updated)
            written.append((path, previous))
        if any(path.name == 'themerc-override' for path, _, _ in changes):
            run('labwc', '--reconfigure')
    except Exception:
        for path, previous in reversed(written):
            if previous is None:
                path.unlink(missing_ok=True)
            else:
                write(path, previous)
        raise


def editable_command(bind):
    # The launcher editor represents exactly one command. A hand-extended
    # launcher stays a native binding so editing its key preserves its XML.
    if bind.get('erdos-custom') != 'true' or set(bind.attrib) != {'key', 'erdos-custom'} or len(bind) != 1:
        return None
    action = bind[0]
    if action.tag != 'action' or action.attrib != {'name': 'Execute'} or len(action) != 1:
        return None
    command = action[0]
    if command.tag == 'command' and not command.attrib and not len(command):
        return command.text or ''
    return None


def keyboard():
    _, _, root = labwc_config()
    rows = []
    for bind in root.findall('keyboard/keybind'):
        if editable_command(bind) is not None:
            continue
        label = ''
        action = bind.find('action')
        if action is not None:
            name = action.get('name', '')
            label = action.findtext('command', action.get('command')) or name
            if name == 'ShowMenu':
                label = 'ShowMenu ' + action.findtext('menu', action.get('menu', 'root-menu'))
            elif name == 'SnapToEdge':
                label = 'Tile ' + action.findtext('direction', action.get('direction', ''))
            elif name in ('SnapToRegion', 'ToggleSnapToRegion'):
                label += ' ' + action.findtext('region', action.get('region', ''))
            target = action.findtext('to', action.get('to'))
            if target:
                label += ' ' + target
        rows.append((bind.get('key', ''), label))
    return rows


def custom_keyboard():
    _, _, root = labwc_config()
    return [(bind.get('key', ''), command) for bind in root.findall('keyboard/keybind')
            if (command := editable_command(bind)) is not None]


MEDIA_KEYS = {'Print': 'Print Screen', 'XF86AudioRaiseVolume': 'Volume up',
              'XF86AudioLowerVolume': 'Volume down', 'XF86AudioMute': 'Mute sound',
              'XF86AudioMicMute': 'Mute microphone', 'XF86MonBrightnessUp': 'Brightness up',
              'XF86MonBrightnessDown': 'Brightness down', 'XF86KbdBrightnessUp': 'Keyboard light up',
              'XF86KbdBrightnessDown': 'Keyboard light down', 'XF86PowerOff': 'Power button'}


def shortcut_label(value):
    names = {'W':'Super', 'C':'Ctrl', 'A':'Alt', 'S':'Shift', 'M':'Mod5', 'H':'Mod3'}
    keys = {'Return':'Enter', 'space':'Space', 'Escape':'Esc', **MEDIA_KEYS}
    return ' / '.join(' + '.join([*(names.get(p,p) for p in combo.split('-')[:-1]),
        keys.get(combo.split('-')[-1],combo.split('-')[-1].upper() if len(combo.split('-')[-1])==1 else combo.split('-')[-1])]) for combo in value.split())


def shortcut_value(value):
    for key, label in MEDIA_KEYS.items():
        value = re.sub(r'\b' + re.escape(label) + r'\b', key, value, flags=re.I)
    value = re.sub(r'\s*\+\s*', '-', value.strip())
    value = re.sub(r'\s*[,/]\s*', ' ', value)
    modifiers = {'super':'W','ctrl':'C','control':'C','alt':'A','shift':'S','mod5':'M','mod3':'H'}
    keys = {'enter':'Return','esc':'Escape','space':'space'}
    result=[]
    for combo in value.split():
        parts=combo.split('-')
        result.append('-'.join([*(modifiers.get(p.lower(),p) for p in parts[:-1]),keys.get(parts[-1].lower(),parts[-1])]))
    return ' '.join(result)


def validate_shortcuts(values):
    # Use the same keysym lookup and lowercasing as labwc, including aliases.
    xkb = ctypes.CDLL('libxkbcommon.so.0')
    xkb.xkb_keysym_from_name.argtypes = [ctypes.c_char_p, ctypes.c_int]
    xkb.xkb_keysym_from_name.restype = ctypes.c_uint32
    xkb.xkb_keysym_to_lower.argtypes = [ctypes.c_uint32]
    xkb.xkb_keysym_to_lower.restype = ctypes.c_uint32
    seen=set()
    for value in values:
        if not value.strip():
            raise ValueError('Every action needs a shortcut.')
        for combo in value.split():
            if not re.fullmatch(r'(?:(?:W|A|C|S|M|H)-)*[A-Za-z0-9_]+',combo):
                raise ValueError(f'Invalid shortcut: {combo}. Use a key name such as Return or F1.')
            parts=combo.split('-')
            if parts[-1].lower().startswith('0x'):
                raise ValueError('Use key names instead of X11 keycodes.')
            symbol=xkb.xkb_keysym_to_lower(xkb.xkb_keysym_from_name(parts[-1].encode(),1))
            if not symbol:
                raise ValueError(f'Unknown key name: {parts[-1]}')
            normalized=(frozenset(parts[:-1]),symbol)
            if normalized in seen:
                raise ValueError(f'Shortcut used twice: {shortcut_label(combo)}')
            seen.add(normalized)


def shortcut_snapshot(root):
    # Repeat and layout settings share this section with shortcuts. Only the
    # bindings and their order belong to the shortcut editor.
    return tuple(ET.tostring(bind, encoding='unicode').strip()
                 for bind in root.findall('keyboard/keybind'))


def keyboard_source():
    return shortcut_snapshot(labwc_config()[2])


def save_keyboard(keys, custom=None, original=None):
    path, source, root = labwc_config()
    keyboard_node = root.find('keyboard')
    if keyboard_node is None:
        raise ValueError('The keyboard configuration changed. Close and reopen Settings.')
    if original is not None and shortcut_snapshot(root) != original:
        raise ValueError('Shortcuts changed outside this editor. Close and reopen Settings before applying.')
    native = []
    launchers = {}
    for bind in keyboard_node.findall('keybind'):
        if editable_command(bind) is None:
            native.append(bind)
        else:
            launchers[bind.get('key')] = bind
    if custom is None:
        custom = [(key, editable_command(bind)) for key, bind in launchers.items()]
    for _, command in custom:
        if not command.strip() or any(ord(c) < 32 for c in command):
            raise ValueError('Every custom shortcut needs a command without control characters.')
    if len(keys) != len(native):
        raise ValueError('Shortcuts changed outside Settings. Close and reopen Settings.')
    validate_shortcuts([*keys, *(key for key, _ in custom)])
    for bind, key in zip(native, keys):
        bind.set('key', key.strip())
    for key, command in custom:
        key = key.strip()
        bind = launchers.pop(key, None)
        if bind is None:
            bind = ET.SubElement(keyboard_node, 'keybind', {'key': key, 'erdos-custom': 'true'})
            action = ET.SubElement(bind, 'action', {'name': 'Execute'})
            ET.SubElement(action, 'command')
        bind.find('action/command').text = command.strip()
    for bind in launchers.values():
        keyboard_node.remove(bind)
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')
    return shortcut_snapshot(root)


def menu_triggers(touchpad_menu, mouse_menu):
    path, source, root = labwc_config()
    mouse = root.find('mouse')
    if mouse is None:
        raise ValueError('labwc configuration has no mouse section.')
    # Only replace bindings owned by this feature; keep window actions intact.
    for context in mouse.findall('context'):
        for binding in list(context):
            if binding.get('erdos-menu') == 'yes':
                context.remove(binding)
    for name in ('Frame', 'Desktop'):
        context = next((node for node in mouse if node.get('name') == name), None)
        if context is None:
            context = ET.SubElement(mouse, 'context', {'name': name})
        for button, enabled in (('Task', touchpad_menu), ('W-Right', mouse_menu)):
            if enabled:
                binding = ET.SubElement(context, 'mousebind',
                    {'button': button, 'action': 'Press', 'erdos-menu': 'yes'})
                action = ET.SubElement(binding, 'action', {'name': 'ShowMenu'})
                ET.SubElement(action, 'menu').text = 'root-menu'
    save_preferences(menu_touchpad=bool(touchpad_menu), menu_mouse=bool(mouse_menu))
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')
    return 'Menu triggers applied.'


def startup_file():
    path = CONFIG / 'labwc/autostart'
    if path.exists():
        return path.read_text()
    for fallback in (Path('/etc/skel/.config/labwc/autostart'), Path('/etc/xdg/labwc/autostart')):
        if fallback.is_file():
            return fallback.read_text()
    return '#!/bin/sh\n'


def save_startup(original, content):
    if startup_file() != original:
        raise ValueError('Startup configuration changed outside Settings. Reload before saving.')
    if '\0' in content:
        raise ValueError('Startup commands cannot contain NUL characters.')
    content = content if content.endswith('\n') else content + '\n'
    # Parse only: saving must never execute startup commands.
    run('sh', '-n', input=content)
    write(CONFIG / 'labwc/autostart', content)
    return 'Startup commands saved. They will run at your next desktop login.'


def gestures():
    parser = configparser.ConfigParser(interpolation=None)
    parser.read([SYSTEM_GESTURES, CONFIG / 'erdos/gestures.conf'])
    return parser


def save_gestures(distance, bindings):
    from gi.repository import GLib

    defaults = configparser.ConfigParser(interpolation=None)
    defaults.read(SYSTEM_GESTURES)
    path = CONFIG / 'erdos/gestures.conf'
    overrides = GLib.KeyFile()
    if path.exists():
        overrides.load_from_file(str(path), GLib.KeyFileFlags.KEEP_COMMENTS)
    changes = [('bindings', key, action) for key, action in bindings.items()]
    if distance is not None:
        changes.append(('swipe', 'distance', str(distance)))
    for section, key, value in changes:
        if value != defaults.get(section, key, fallback=None):
            overrides.set_string(section, key, value)
        elif overrides.has_group(section) and key in overrides.get_keys(section)[0]:
            overrides.remove_key(section, key)
    content, _ = overrides.to_data()
    if content or path.exists():
        write(path, content)
    run('labwc', '--reconfigure')


def display_policy(enabled):
    save_preferences(automatic_displays=enabled)
    run('labwc', '--reconfigure')
    if enabled:
        run('erdos-displays', '--apply')


def personal_desktop_entries(directory):
    from gi.repository import Gio, GLib
    for path in sorted(directory.glob('*.desktop')):
        try:
            app = Gio.DesktopAppInfo.new_from_filename(str(path))
        except (TypeError, GLib.Error):
            continue
        if app and app.get_show_in('labwc'):
            yield path, app


def set_startup_enabled(path, enabled):
    from gi.repository import GLib
    entry = GLib.KeyFile()
    entry.load_from_file(str(path), GLib.KeyFileFlags.KEEP_COMMENTS | GLib.KeyFileFlags.KEEP_TRANSLATIONS)
    entry.set_boolean('Desktop Entry', 'Hidden', not enabled)
    write(path, entry.to_data()[0])


def apply_session_appearance():
    # Publish defaults on first login; preserve explicit user choices.
    gtk = gtk_settings_values()
    dark = gtk.get('gtk-application-prefer-dark-theme', 'true').strip().lower()
    if dark not in configparser.ConfigParser.BOOLEAN_STATES:
        raise ValueError(f'Invalid gtk-application-prefer-dark-theme setting: {dark!r}')
    set_color_scheme(configparser.ConfigParser.BOOLEAN_STATES[dark], initialize=True)
    buttons = window_preferences()
    if buttons and buttons.get_user_value('button-layout') is None:
        fallback = 'close:' if window_button_side() == 'left' else ':close'
        buttons.set_string('button-layout', gtk.get('gtk-decoration-layout', fallback))


def upgrade_stock_workspace_keys():
    """Upgrade only the original Frigate keyboard section, once at login."""
    import hashlib
    path, source, root = labwc_config()
    keyboards = root.findall('keyboard')
    if len(keyboards) != 1:
        return False
    keyboard = keyboards[0]
    # Compare the 2.2.0 defaults independently of unrelated display and mouse edits.
    canonical = ET.canonicalize(ET.tostring(keyboard), strip_text=True)
    if hashlib.sha256(canonical.encode()).hexdigest() != '84e4d13124cb3cbb0d25d5c55fe1e625c865c12519db37f013aafdfeb4229f1f':
        return False
    for n in range(1, 10):
        switch = keyboard.find(f"keybind[@key='W-S-{n} W-F{n}']")
        move = keyboard.find(f"keybind[@key='W-C-S-{n}']")
        switch.set('key', f'W-{n}')
        move.set('key', f'W-S-{n}')
        move.find('action/follow').text = 'yes'
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')
    return True


def upgrade_stock_window_rules():
    """Add the default only to an unchanged Frigate 2.2.1 profile."""
    import hashlib
    path, source, root = labwc_config()
    if not source or path.is_symlink() or root.find('windowRules') is not None:
        return False
    # The workspace shortcut migration may have reformatted the XML.
    canonical = ET.canonicalize(source, strip_text=True, with_comments=True)
    if hashlib.sha256(canonical.encode()).hexdigest() != 'f1f91c966cf2d76d407ec82a650acc09052748cebbd35c7be893faeb17ce6bd0':
        return False
    rules = ET.SubElement(root, 'windowRules')
    rule = ET.SubElement(rules, 'windowRule', type='normal')
    ET.SubElement(rule, 'action', name='Maximize')
    ET.indent(root)
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')
    return True


def upgrade_stock_menu():
    """Only migrate the byte-for-byte original Frigate menu at login."""
    path = CONFIG / 'labwc/menu.xml'
    if path.is_symlink() or not path.is_file() or path.with_name('menu.xml.previous').exists():
        return
    import hashlib
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() == 'f7d8371df02475c708bd81fc22a640756f933eba1c6d190a357d80c81ff30498':
        apps = '    <menu id="erdos-applications"'
        write(path, data.decode().replace(apps, '    <separator />\n' + apps, 1))


POWER_PROMPT = 'erdos-menu --confirm poweroff'


def desktop_power_key():
    """Add the default to older Frigate profiles without replacing user bindings."""
    path, source, root = labwc_config()
    keyboard = root.find('keyboard')
    if keyboard is None:
        return False
    for bind in keyboard.findall('keybind'):
        if 'xf86poweroff' in bind.get('key', '').lower().split():
            return bind.findtext('action/command') == POWER_PROMPT
    # Leave external profiles and deliberately reassigned shortcuts alone.
    commands = {command.text for command in keyboard.iter('command')}
    if path.is_symlink() or 'erdos-settings' not in commands or POWER_PROMPT in commands:
        return False
    bind = ET.SubElement(keyboard, 'keybind', key='XF86PowerOff', onRelease='yes')
    action = ET.SubElement(bind, 'action', name='Execute')
    ET.SubElement(action, 'command').text = POWER_PROMPT
    update_labwc(path, source, ET.tostring(root, encoding='unicode') + '\n')
    return True


def power_key_inhibitor():
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    reply, handles = bus.call_with_unix_fd_list_sync(
        'org.freedesktop.login1', '/org/freedesktop/login1',
        'org.freedesktop.login1.Manager', 'Inhibit',
        GLib.Variant('(ssss)', ('handle-power-key', 'ErdOS', 'Confirm power off', 'block')),
        GLib.VariantType.new('(h)'), Gio.DBusCallFlags.NONE, 3000, None, None)
    return handles.get(reply.unpack()[0])


def start_session_agent():
    # Keep the requesting PID alive for logind. The agent watches labwc's
    # pidfd, so the lock is released automatically when the desktop exits.
    fd = None
    try:
        if os.environ.get('LABWC_PID') and desktop_power_key():
            fd = power_key_inhibitor()
            os.set_inheritable(fd, True)
    except Exception as error:
        print(f'ErdOS power button: {error}', file=sys.stderr)
    try:
        os.execlp('erdos-polkit-agent', 'erdos-polkit-agent')
    finally:
        if fd is not None:
            os.close(fd)


def apply_idle():
    if (CONFIG / 'erdos/idle.json').is_file():
        import idle_settings
        idle_settings.login()


def apply_session():
    # A masked wallpaper service or a failed personal command must not skip
    # the other login steps, including display setup and legacy authorization.
    for step, initialize in (
        ('desktop menu', upgrade_stock_menu),
        ('workspace shortcuts', upgrade_stock_workspace_keys),
        ('window defaults', upgrade_stock_window_rules),
        ('appearance', apply_session_appearance),
        ('user services', lambda: run('systemctl', '--user', 'daemon-reload')),
        ('idle monitor', apply_idle),
        ('wallpaper', apply_background),
        ('displays', lambda: run('erdos-displays', '--apply')),
    ):
        try:
            initialize()
        except Exception as error:
            print(f'ErdOS {step}: {error}', file=sys.stderr)
    startup = CONFIG / 'labwc/autostart'
    if startup.is_file():
        with startup.open('rb') as stream:
            old_default = stream.read(len(LEGACY_AUTOSTART) + 1) == LEGACY_AUTOSTART
        if old_default and not shutil.which('lxpolkit'):
            agent = shutil.which('erdos-polkit-agent')
            if agent:
                subprocess.Popen([agent], start_new_session=True)


def start_personal_apps():
    from gi.repository import GLib
    for path, app in personal_desktop_entries(CONFIG / 'autostart'):
        if not app.get_is_hidden():
            try:
                app.launch([], None)
            except GLib.Error as error:
                print(f'{path}: {error}', file=sys.stderr)


def audio_graph():
    return json.loads(run('pw-dump'))


def audio_nodes(graph):
    return [(str(node['id']), props) for node in graph
            if (props := node.get('info', {}).get('props', {})).get('media.class')
            in ('Audio/Sink', 'Audio/Source')]


def audio_choices():
    graph = audio_graph()
    nodes = audio_nodes(graph)
    defaults = {entry['key']: entry['value']['name']
                for obj in graph if obj.get('props', {}).get('metadata.name') == 'default'
                for entry in obj.get('metadata', [])
                if entry['key'] in ('default.audio.sink', 'default.audio.source')
                and isinstance(entry.get('value'), dict) and 'name' in entry['value']}
    choices = {'Audio/Sink': {}, 'Audio/Source': {}}
    active = {}
    for node_id, props in nodes:
        kind = props['media.class']
        name = props['node.name']
        label = props.get('node.description', name)
        choices[kind][name] = (label, node_id, None)
        default_key = 'default.audio.sink' if kind == 'Audio/Sink' else 'default.audio.source'
        if name == defaults.get(default_key):
            active[kind] = name

    for card in graph:
        info = card.get('info', {})
        props = info.get('props', {})
        if not card['type'].endswith(':Device') or props.get('device.api') != 'alsa':
            continue
        params = info.get('params', {})
        profiles = {profile['index']: profile for profile in params.get('EnumProfile', [])}
        current = next(iter(params.get('Profile', [])), {})
        active_routes = {item['device']: item['name'] for item in params.get('Route', [])
                         if item.get('direction') == 'Output' and 'device' in item}
        for route in params.get('EnumRoute', []):
            route_name = route['name']
            if route.get('direction') != 'Output' or route.get('available') == 'no':
                continue
            if route_name != 'analog-output-speaker' and not route_name.startswith('hdmi-output-'):
                continue
            candidates = [profiles[index] for index in route.get('profiles', []) if index in profiles
                          and profiles[index].get('available') != 'no'
                          and profiles[index]['name'].split('+')[0].startswith(
                              ('output:analog-stereo', 'output:hdmi-stereo'))]
            if not candidates:
                continue
            profile = max(candidates, key=lambda item: item.get('priority', 0))
            existing = next(((node, p['card.profile.device']) for node, p in nodes if p.get('device.id') == card['id']
                             and p.get('card.profile.device') in route.get('devices', [])
                             and p['media.class'] == 'Audio/Sink'), None)
            if route_name == 'analog-output-speaker':
                label = 'Built-in Speakers'
            else:
                route_info = route.get('info', [0])[1:]
                properties = dict(zip(route_info[::2], route_info[1::2]))
                label = properties.get('device.product.name') or route.get('description', 'HDMI')
                if 'HDMI' not in label:
                    label += ' (HDMI)'
            if existing:
                node_id, profile_device = existing
                if active_routes.get(profile_device, route_name) != route_name:
                    continue
                for key, (_, existing_id, _) in choices['Audio/Sink'].items():
                    if node_id == existing_id:
                        choices['Audio/Sink'][key] = (label, node_id, None)
                        break
                continue
            key = f"{props['device.name']}/{route_name}"
            switch = (props['device.name'], profile['name'], current.get('name'), route_name)
            choices['Audio/Sink'][key] = (label, None, switch)
    return choices, active


def resolve_audio_node(name):
    for node_id, props in audio_nodes(audio_graph()):
        if props.get('node.name') == name:
            return node_id
    raise RuntimeError('Audio device disconnected. Refresh devices and try again.')


def switch_audio_output(switch):
    card_name, profile_name, previous_name, route_name = switch
    graph = audio_graph()
    card = next((obj for obj in graph if obj.get('info', {}).get('props', {})
                 .get('device.name') == card_name), None)
    if card is None:
        raise RuntimeError('Audio device disconnected. Refresh devices and try again.')
    params = card['info']['params']
    profiles = {profile['name']: profile for profile in params.get('EnumProfile', [])}
    profile = profiles.get(profile_name)
    route = next((item for item in params.get('EnumRoute', []) if item['name'] == route_name), None)
    if not profile or profile.get('available') == 'no' or not route or route.get('available') == 'no':
        raise RuntimeError('Output is unavailable. Refresh devices and try again.')
    previous_name = next(iter(params.get('Profile', [])), {}).get('name', previous_name)
    card_id = str(card['id'])
    run('wpctl', 'set-profile', card_id, str(profile['index']))
    try:
        for attempt in range(20):
            if attempt:
                time.sleep(0.1)
            for node_id, props in audio_nodes(audio_graph()):
                if (props['media.class'] == 'Audio/Sink' and props.get('device.id') == card['id']
                        and props.get('card.profile.device') in route.get('devices', [])):
                    run('wpctl', 'set-default', node_id)
                    return
        raise RuntimeError('The selected audio output did not become ready.')
    except Exception:
        if previous_name in profiles:
            run('wpctl', 'set-profile', card_id, str(profiles[previous_name]['index']))
        raise


def nm_lines(*args):
    # Escaping is required: SSIDs and connection names can contain colons/backslashes.
    text = run('nmcli', '-t', *args)
    rows = []
    for line in text.splitlines():
        fields, current, escaped = [], '', False
        for char in line:
            if escaped:
                current += char; escaped = False
            elif char == '\\':
                escaped = True
            elif char == ':':
                fields.append(current); current = ''
            else:
                current += char
        fields.append(current); rows.append(fields)
    return rows


def power_info():
    batteries, connected = [], False
    def read(device, name):
        try:
            return (device / name).read_text().strip()
        except OSError:
            return ''
    for device in sorted(Path('/sys/class/power_supply').glob('*')):
        kind = read(device, 'type')
        if kind == 'Battery':
            info = {'name':device.name, 'status':read(device,'status') or 'Unknown',
                    'capacity':read(device,'capacity'), 'cycles':read(device,'cycle_count')}
            for unit in ('energy','charge'):
                full, design = read(device,unit+'_full'), read(device,unit+'_full_design')
                if full.isdigit() and design.isdigit() and int(design):
                    info['health'] = round(100 * int(full)/int(design))
                    break
            batteries.append(info)
        elif read(device, 'online') == '1':
            connected = True
    return batteries, connected


MENU_NS = ''


def menu_entries():
    """Keep original nodes so editing the root menu preserves nested/pipe menus."""
    source = (CONFIG / 'labwc/menu.xml').read_text()
    tree = parse_config_xml(source)
    root = tree.find("menu[@id='root-menu']")
    if root is None:
        raise ValueError('No root-menu found in labwc menu.xml.')
    entries = []
    for node in root:
        if not isinstance(node.tag, str):
            continue
        actions = node.findall('action')
        editable = (node.tag == 'item' and not node.get('erdos-status') and len(actions) == 1
                    and actions[0].get('name') == 'Execute'
                    and actions[0].find('command') is not None)
        kind = 'Command' if editable else ('Separator' if node.tag == 'separator' else 'Built-in / submenu')
        command = actions[0].findtext('command', '') if editable else ''
        entries.append((node.get('label', ''), command, kind, ET.tostring(node, encoding='unicode')))
    return source, entries


def save_menu(source, entries):
    path = CONFIG / 'labwc/menu.xml'
    if path.read_text() != source:
        raise ValueError('The menu changed outside Settings. Close and reopen Settings before applying.')
    tree = parse_config_xml(source)
    root = tree.find("menu[@id='root-menu']")
    if root is None:
        raise ValueError('No root-menu found.')
    nodes = []
    for label, command, kind, original in entries:
        if kind not in ('Command', 'Separator', 'Built-in / submenu'):
            raise ValueError('Unknown menu entry type.')
        if kind == 'Command' and not label.strip():
            raise ValueError('Every menu item needs a name.')
        if kind == 'Command' and (not command.strip() or any(ord(c) < 32 for c in command)):
            raise ValueError('Every command item needs a command without control characters.')
        if original:
            node = parse_config_xml(original)
        elif kind == 'Command':
            node = ET.Element('item')
            action = ET.SubElement(node, 'action', {'name': 'Execute'})
            ET.SubElement(action, 'command')
        elif kind == 'Separator':
            node = ET.Element('separator')
        else:
            raise ValueError('Built-in entries must come from the existing menu.')
        if label.strip():
            node.set('label', label.strip())
        else:
            node.attrib.pop('label', None)
        if kind == 'Command':
            previous = node.findtext('action/command', '')
            node.find('action/command').text = command.strip()
            if previous != command.strip():
                try: parts = shlex.split(command)
                except ValueError: parts = []
                if len(parts) == 3 and parts[:2] == ['erdos-settings', '--launch-app']:
                    from default_apps import desktop_app, icon_name
                    node.set('icon', icon_name(desktop_app(parts[2])))
                elif not original:
                    node.set('icon', 'application-x-executable')
        nodes.append(node)
    for index, node in enumerate(root):
        if not isinstance(node.tag, str):
            nodes.insert(index, node)
    root[:] = nodes
    update_labwc(path, source, ET.tostring(tree, encoding='unicode') + '\n')


def apply_desktop_files(changes):
    """Save related per-user settings together; restore them if reload fails."""
    written = []
    try:
        for path, previous, updated in changes:
            actual = path.read_text() if path.exists() else None
            if actual != previous:
                raise ValueError('Configuration changed outside Settings. Reopen this section before saving.')
            if previous != updated:
                write(path, updated)
                written.append((path, previous))
        run('labwc', '--reconfigure')
    except Exception:
        for path, previous in reversed(written):
            if previous is None:
                path.unlink(missing_ok=True)
            else:
                write(path, previous)
        # Reload restored files as well, if the compositor is reachable.
        try:
            run('labwc', '--reconfigure')
        except Exception:
            pass
        raise


def environment_changes(values):
    path = CONFIG / 'labwc/environment'
    source = path.read_text() if path.exists() else None
    lines = [line for line in (source or '').splitlines()
             if line.partition('=')[0].strip() not in values]
    lines.extend(f'{key}={value}' for key, value in values.items())
    return path, source, '\n'.join(lines) + '\n'


def cursor_themes():
    paths = os.environ.get('XCURSOR_PATH')
    roots = [Path(os.path.expandvars(part)).expanduser() for part in paths.split(':') if part] if paths else [
        Path.home() / '.local/share/icons', Path.home() / '.icons',
        Path('/usr/share/icons'), Path('/usr/share/pixmaps'), Path.home() / '.cursors',
        Path('/usr/share/cursors/xorg-x11'), Path('/usr/X11R6/lib/X11/icons')]
    return {path.parent.name for root in roots for path in root.glob('*/cursors') if path.is_dir()}


def cursor_values():
    gtk = gtk_settings_values()
    path = CONFIG / 'labwc/environment'
    env = dict(line.split('=', 1) for line in path.read_text().splitlines()
               if '=' in line and not line.lstrip().startswith('#')) if path.exists() else {}
    theme = env.get('XCURSOR_THEME', gtk.get('gtk-cursor-theme-name', 'Adwaita')).strip()
    size = int(env.get('XCURSOR_SIZE', gtk.get('gtk-cursor-theme-size', '24')))
    return theme, size


def set_cursor(theme, size):
    if theme not in cursor_themes() or not re.fullmatch(r'[\w. +()-]+', theme):
        raise ValueError('Choose an installed cursor theme.')
    if type(size) is not int or not 16 <= size <= 96:
        raise ValueError('Choose a cursor size between 16 and 96 pixels.')
    apply_desktop_files([environment_changes({'XCURSOR_THEME': theme, 'XCURSOR_SIZE': str(size)}),
                         gtk_settings_changes({'gtk-cursor-theme-name': theme, 'gtk-cursor-theme-size': str(size)})])
    return 'Cursor saved. Reopen applications that still show their previous cursor.'


CAPS_OPTIONS = {'default': 'Default', 'caps:swapescape': 'Swap Caps Lock and Esc',
                'ctrl:nocaps': 'Caps Lock acts as Ctrl', 'caps:escape': 'Caps Lock acts as Esc',
                'caps:none': 'Disable Caps Lock', 'custom': 'Keep custom mapping'}


def keyboard_behavior():
    _, _, root = labwc_config()
    path = CONFIG / 'labwc/environment'
    options = keyboard_environment(path.read_text() if path.exists() else '')['XKB_DEFAULT_OPTIONS'].split(',')
    caps = [option for option in options if option.startswith('caps:') or option in ('ctrl:nocaps', 'ctrl:swapcaps')]
    current = caps[0] if len(caps) == 1 and caps[0] in CAPS_OPTIONS else 'custom' if caps else 'default'
    return int(root.findtext('keyboard/repeatRate', '25')), int(root.findtext('keyboard/repeatDelay', '600')), current


def set_keyboard_behavior(rate, delay, caps):
    if type(rate) is not int or type(delay) is not int or not (0 <= rate <= 100 and 100 <= delay <= 2000) or caps not in CAPS_OPTIONS:
        raise ValueError('Invalid repeat or Caps Lock settings.')
    path, source, root = labwc_config()
    keyboard = root.find('keyboard')
    if keyboard is None:
        keyboard = ET.SubElement(root, 'keyboard')
    for key, value in {'repeatRate': rate, 'repeatDelay': delay}.items():
        node = keyboard.find(key)
        if node is None:
            node = ET.SubElement(keyboard, key)
        node.text = str(value)
    changes = [(path, source, ET.tostring(root, encoding='unicode') + '\n')]
    if caps != 'custom':
        env_path = CONFIG / 'labwc/environment'
        env = keyboard_environment(env_path.read_text() if env_path.exists() else '')
        options = [option for option in env['XKB_DEFAULT_OPTIONS'].split(',') if option
                   and not option.startswith('caps:') and option not in ('ctrl:nocaps', 'ctrl:swapcaps')]
        if caps != 'default':
            options.append(caps)
        changes.append(environment_changes({'XKB_DEFAULT_OPTIONS': ','.join(options)}))
    apply_desktop_files(changes)



def window_button_side():
    _, _, root = labwc_config()
    layout = root.findtext('theme/titlebar/layout', 'close:')
    left, _, right = layout.partition(':')
    return 'left' if 'close' in left.split(',') else 'right' if 'close' in right.split(',') else 'custom'


def window_preferences():
    from gi.repository import Gio
    source = Gio.SettingsSchemaSource.get_default()
    schema = source.lookup('org.gnome.desktop.wm.preferences', True) if source else None
    return Gio.Settings.new_full(schema, None, None) if schema and schema.has_key('button-layout') else None


def window_button_options():
    _, _, root = labwc_config()
    names = root.findtext('theme/titlebar/layout', 'close:').replace(':', ',').split(',')
    return 'iconify' in names, 'max' in names


def set_window_buttons(side, minimize=False, maximize=False):
    if side not in ('left', 'right'):
        raise ValueError('Choose Left or Right for window buttons.')
    if not isinstance(minimize, bool) or not isinstance(maximize, bool):
        raise ValueError('Window button choices must be enabled or disabled.')
    path, source, root = labwc_config()
    node = root.find('theme')
    if node is None: node = ET.SubElement(root, 'theme')
    titlebar = node.find('titlebar')
    if titlebar is None: titlebar = ET.SubElement(node, 'titlebar')
    layout = titlebar.find('layout')
    if layout is None: layout = ET.SubElement(titlebar, 'layout')
    optional = (['iconify'] if minimize else []) + (['max'] if maximize else [])
    layout.text = ','.join(['close', *optional]) + ':' if side == 'left' else ':' + ','.join([*optional, 'close'])
    gtk_optional = (['minimize'] if minimize else []) + (['maximize'] if maximize else [])
    gtk_layout = ','.join(['close', *gtk_optional]) + ':' if side == 'left' else ':' + ','.join([*gtk_optional, 'close'])
    apply_desktop_files([(path, source, ET.tostring(root, encoding='unicode') + '\n'),
                         gtk_settings_changes({'gtk-decoration-layout': gtk_layout})])
    preferences = window_preferences()
    if preferences:
        preferences.set_string('button-layout', gtk_layout)
    return 'Window buttons saved. Reopen apps that retain their previous decorations.'


def cpu_sample():
    """Return aggregate busy and elapsed ticks, excluding duplicate guest fields."""
    try:
        with Path('/proc/stat').open() as stats:
            fields = stats.readline().split()
        if not fields or fields[0] != 'cpu' or len(fields) < 9:
            return None
        ticks = [int(x) for x in fields[1:9]]
        total = sum(ticks)
        return total - ticks[3] - ticks[4], total
    except (OSError, ValueError):
        return None


def cpu_fraction(previous, current):
    if not previous or not current:
        return None
    busy = current[0] - previous[0]
    elapsed = current[1] - previous[1]
    return busy / elapsed if elapsed > 0 and 0 <= busy <= elapsed else None


def resource_usage():
    """Current used and total bytes. Each reading can fail independently."""
    try:
        memory = {}
        for line in Path('/proc/meminfo').read_text().splitlines():
            key, _, value = line.partition(':')
            if key in ('MemTotal', 'MemAvailable'):
                memory[key] = int(value.split()[0]) * 1024
        total = memory['MemTotal']
        ram = (total - memory['MemAvailable'], total)
    except (OSError, KeyError, IndexError, ValueError):
        ram = (0, 0)
    try:
        disk = shutil.disk_usage('/')
        storage = (disk.used, disk.total)
    except OSError:
        storage = (0, 0)
    return {'RAM': ram, 'Storage': storage}


def system_information():
    """On-demand report, deliberately excluding hostnames, serials and addresses."""
    import platform
    def read(path):
        try:
            return Path(path).read_text().strip()
        except OSError:
            return ''
    release = read('/etc/erdos-release') or read('/etc/os-release')
    values = dict(line.split('=', 1) for line in release.splitlines() if '=' in line)
    model = ' '.join(value for value in (read('/sys/class/dmi/id/sys_vendor'), read('/sys/class/dmi/id/product_name')) if value)
    cpu = next((line.split(':', 1)[1].strip() for line in read('/proc/cpuinfo').splitlines() if line.startswith(('model name', 'Hardware'))), platform.machine())
    try:
        compositor = run('labwc', '--version', timeout=3)
    except (OSError, RuntimeError, subprocess.SubprocessError):
        compositor = 'Unavailable'
    def package_record(filename):
        try:
            return json.loads(read(Path('/usr/share/erdos') / filename))
        except ValueError:
            return {}
    components = package_record('components.json')
    build = package_record('labwc-build.json')
    try:
        twig_version = run('dpkg-query', '-W', '-f=${Version}', 'twig')
    except (OSError, RuntimeError, subprocess.SubprocessError):
        twig_version = 'Unavailable'
    component_lines = [
        'Desktop package: ' + components.get('package_version', 'Unpackaged / legacy installation'),
        'Desktop source: ' + components.get('source_revision', 'Not recorded'),
        'Installed labwc: ' + build.get('labwc', components.get('labwc', 'Not recorded')),
        'Bundled wlroots: ' + build.get('wlroots', components.get('wlroots', 'Not recorded')),
        'Installed Twig: ' + twig_version,
    ]
    pid = os.environ.get('LABWC_PID', '')
    installed_hash = build.get('sha256') or components.get('labwc_binary_sha256')
    if pid.isdigit() and installed_hash:
        try:
            import hashlib
            with Path('/proc', pid, 'exe').open('rb') as stream:
                running = hashlib.file_digest(stream, 'sha256').hexdigest()
            if running != installed_hash:
                component_lines.append('Session: log out and back in to load the installed compositor update')
        except OSError:
            pass
    return '\n'.join([
        'Base image: ' + values.get('NAME', 'ErdOS').strip('"') + ' ' + values.get('VERSION', values.get('VERSION_ID', 'unknown')).strip('"')
        + (f' ({values["CODENAME"]})' if values.get('CODENAME') else ''),
        'Image build date: ' + values.get('BUILD_DATE', 'unknown'),
        'Kernel: ' + platform.release(), 'Architecture: ' + platform.machine(),
        'Computer: ' + (model or 'Not reported'), 'Processor: ' + cpu,
        'Firmware boot: ' + ('UEFI' if Path('/sys/firmware/efi').exists() else 'BIOS / not reported'),
        'Desktop: ' + os.environ.get('XDG_CURRENT_DESKTOP', 'unknown'),
        'Session: ' + os.environ.get('XDG_SESSION_TYPE', 'unknown'), 'Running compositor: ' + os.environ.get('LABWC_VER', 'Not reported by this session'), *component_lines,
    ])


def launch_maintenance(action, *arguments):
    if action not in ('account', 'password', 'update', 'upgrade', 'autopurge', 'clean', 'setup-printing', 'setup-lock', 'setup-idle', 'language', 'translations', 'lid', 'charge-limit'):
        raise ValueError('Unknown maintenance action.')
    if action == 'account':
        import account_settings
        if len(arguments) != 3:
            raise ValueError('Choose an account and an action.')
        account_settings.validate(*arguments)
    elif action == 'language':
        import language_settings
        if len(arguments) != 2:
            raise ValueError('Choose a language and regional format.')
        language_settings.validate(*arguments)
    elif action == 'lid':
        import power_settings
        power_settings.validate_lid(arguments)
    elif action == 'charge-limit':
        import power_settings
        if len(arguments) != 2:
            raise ValueError('Choose a battery and charge limit.')
        power_settings.validate_charge(*arguments)
    elif arguments:
        raise ValueError('Unexpected maintenance arguments.')
    terminal = shutil.which('x-terminal-emulator')
    helper = shutil.which('erdos-maintenance')
    if not terminal or not helper:
        raise RuntimeError('Install a system terminal and the ErdOS maintenance helper first.')
    messages = {
        'account': 'Account updated. Sign out and back in for group changes to take effect.',
        'password': 'Password changed.',
        'lid': 'Lid behavior saved. Restart the computer to activate it.',
        'charge-limit': 'Charge limit saved and applied.',
        'language': 'Language and region saved. Sign out and back in to use them.',
        'translations': 'App translation download completed.',
        'setup-idle': 'Idle monitor installed.',
        'setup-lock': 'Screen locking installed.',
        'setup-printing': 'Printing setup completed. Sign out and back in for printer administration.',
        'update': 'Package lists refreshed.', 'upgrade': 'Updates completed.',
        'autopurge': 'Unused-package review completed.', 'clean': 'Downloaded package cache cleared.',
    }
    def job():
        # Only the unprivileged terminal writes this private completion receipt.
        # The path is never passed to sudo or to any root configuration helper.
        with tempfile.TemporaryDirectory(prefix='erdos-maintenance-') as temporary:
            directory = Path(temporary)
            process = subprocess.Popen([terminal, '-e', helper, '--report', temporary, action, *arguments], cwd=Path.home())
            startup_deadline = time.monotonic() + 15
            while True:
                terminal_status = process.poll()
                receipt = directory/'result'
                if receipt.exists():
                    code = int(receipt.read_text().strip())
                    if code:
                        if code in (129, 130, 143):
                            raise RuntimeError('Operation cancelled or terminal closed. Some changes may already have been made; check the system before trying again.')
                        raise RuntimeError(f'Operation failed or was cancelled (exit {code}). Read the terminal output. Your edits have not been marked saved.')
                    return messages[action]
                started = directory/'started'
                if started.exists():
                    try: pid = int(started.read_text().strip())
                    except ValueError:
                        time.sleep(0.1); continue
                    if pid < 2: raise RuntimeError('Invalid terminal completion report.')
                    try:
                        os.kill(pid, 0)
                        # A detached terminal may leave its dead helper unreaped.
                        if (Path('/proc')/str(pid)/'stat').read_text().rsplit(')', 1)[-1].split()[0] == 'Z':
                            raise ProcessLookupError
                    except (ProcessLookupError, FileNotFoundError):
                        if receipt.exists(): continue
                        raise RuntimeError('The terminal closed without confirming completion. Check the system before trying again.')
                elif terminal_status not in (None, 0):
                    raise RuntimeError(f'The terminal could not start the operation (exit {terminal_status}).')
                elif time.monotonic() > startup_deadline:
                    raise RuntimeError('The terminal did not start the operation. Check your default terminal and try again.')
                # Terminal launchers may detach or reuse an existing window, so
                # their exit status alone cannot confirm the maintenance result.
                time.sleep(0.1)
    return job

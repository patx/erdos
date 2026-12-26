#!/usr/bin/env python3
"""Configuration persistence and safety at the file/command boundary; no desktop writes."""
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import runpy
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / 'config/includes.chroot/usr/lib/erdos'


class DesktopSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='erdos-settings-test-')
        self.root = Path(self.temp.name)
        self.config = self.root / 'config'
        shutil.copytree(ROOT / 'config/includes.chroot/etc/skel/.config', self.config)
        self.bin = self.root / 'bin'; self.bin.mkdir()
        self.env = patch.dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=str(self.config),
                              PATH=str(self.bin) + os.pathsep + os.environ['PATH'], GSETTINGS_BACKEND='memory')
        self.env.start()
        self.addCleanup(self.env.stop); self.addCleanup(self.temp.cleanup)
        self.executable('labwc', '#!/bin/sh\n[ "${FAIL_RELOAD:-0}" = 0 ] || exit 1\nprintf "labwc test compositor\\n"\n')
        spec = importlib.util.spec_from_file_location('settings', LIB / 'settings.py')
        self.settings = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.settings)
        spec = importlib.util.spec_from_file_location('display_settings', LIB / 'display_settings.py')
        self.displays = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, settings=self.settings):
            spec.loader.exec_module(self.displays)

    def executable(self, name, content):
        path = self.bin / name; path.write_text(content); path.chmod(0o755)
        return path

    def test_upgrade_stock_workspace_shortcuts(self):
        path = self.config / 'labwc/rc.xml'
        root = ET.parse(path).getroot()
        root.find('desktops').set('number', '5')
        expected = ET.tostring(root)
        for n in range(1, 10):
            switch = root.find(f"keyboard/keybind[@key='W-{n}']")
            move = root.find(f"keyboard/keybind[@key='W-S-{n}']")
            switch.set('key', f'W-S-{n} W-F{n}')
            move.set('key', f'W-C-S-{n}')
            move.find('action/follow').text = 'no'
        stock = ET.tostring(root)
        root.find('keyboard/keybind').set('key', 'W-1')
        custom = ET.tostring(root)
        path.write_bytes(custom)
        self.assertFalse(self.settings.upgrade_stock_workspace_keys())
        self.assertEqual(path.read_bytes(), custom)
        path.write_bytes(stock)
        self.assertTrue(self.settings.upgrade_stock_workspace_keys())
        self.assertEqual(ET.tostring(ET.parse(path).getroot()), expected)
        self.assertFalse(self.settings.upgrade_stock_workspace_keys())

    def test_maximize_normal_windows_on_new_and_stock_profiles(self):
        path = self.config / 'labwc/rc.xml'
        stock = ET.parse(path).getroot()
        rules = stock.find('windowRules')
        rule, = rules
        self.assertEqual(rule.attrib, {'type': 'normal'})
        action, = rule
        self.assertEqual(action.attrib, {'name': 'Maximize'})
        expected = ET.canonicalize(path.read_text(), strip_text=True)
        self.assertFalse(self.settings.upgrade_stock_window_rules())
        stock.remove(rules)
        previous = ET.tostring(stock)
        path.write_bytes(previous)
        with patch.dict(os.environ, FAIL_RELOAD='1'), self.assertRaises(RuntimeError):
            self.settings.upgrade_stock_window_rules()
        self.assertEqual(path.read_bytes(), previous)
        self.assertTrue(self.settings.upgrade_stock_window_rules())
        self.assertEqual(ET.canonicalize(path.read_text(), strip_text=True), expected)
        self.assertFalse(self.settings.upgrade_stock_window_rules())

    def test_window_defaults_preserve_custom_profiles(self):
        path = self.config / 'labwc/rc.xml'
        root = ET.parse(path).getroot()
        rules = root.find('windowRules')
        rules[0].set('identifier', 'personal-app')
        custom = [ET.tostring(root)]
        rules.clear()
        custom.append(ET.tostring(root))
        root.remove(rules)
        original = ET.tostring(root)
        root.find('desktops').set('number', '5')
        custom.append(ET.tostring(root))
        for profile in custom:
            path.write_bytes(profile)
            self.assertFalse(self.settings.upgrade_stock_window_rules())
            self.assertEqual(path.read_bytes(), profile)
        path.unlink()
        self.assertFalse(self.settings.upgrade_stock_window_rules())
        external = self.root / 'personal.xml'
        external.write_bytes(original)
        path.symlink_to(external)
        self.assertFalse(self.settings.upgrade_stock_window_rules())
        self.assertEqual(external.read_bytes(), original)

    def test_numbered_workspace_shortcuts(self):
        root = ET.parse(self.config / 'labwc/rc.xml')
        bindings = {}
        for bind in root.findall('keyboard/keybind'):
            for key in bind.get('key').split():
                bindings.setdefault(key, []).append(bind.find('action'))
        for n in range(1, 10):
            switch, = bindings[f'W-{n}']
            move, = bindings[f'W-S-{n}']
            self.assertEqual(switch.get('name'), 'GoToDesktop')
            self.assertEqual(move.get('name'), 'SendToDesktop')
            self.assertEqual(switch.findtext('to'), str(n))
            self.assertEqual(move.findtext('to'), str(n))
            self.assertEqual(move.findtext('follow'), 'yes')
            self.assertNotIn(f'W-F{n}', bindings)
            self.assertNotIn(f'W-C-S-{n}', bindings)

    def test_cpu_samples_exclude_guest_and_idle_time(self):
        with patch.object(Path, 'open', return_value=io.StringIO('cpu 10 2 3 40 5 1 2 1 7 2\ncpu0 1 2 3 4\n')):
            self.assertEqual(self.settings.cpu_sample(), (19, 64))
        with patch.object(Path, 'open', side_effect=OSError):
            self.assertIsNone(self.settings.cpu_sample())
        self.assertEqual(self.settings.cpu_fraction((19, 64), (24, 84)), .25)
        for sample in (None, (19, 64), (0, 0), (40, 65)):
            self.assertIsNone(self.settings.cpu_fraction((19, 64), sample))

    def test_live_usage_uses_available_memory_and_root_filesystem(self):
        info = 'MemTotal: 8192 kB\nMemFree: 30 kB\nMemAvailable: 6144 kB\n'
        disk = type(shutil.disk_usage('/'))(1000, 300, 650)
        with patch.object(Path, 'read_text', return_value=info) as read, patch.object(shutil, 'disk_usage', return_value=disk) as usage:
            self.assertEqual(self.settings.resource_usage(), {'RAM': (2048 * 1024, 8192 * 1024), 'Storage': (300, 1000)})
            usage.assert_called_once_with('/')
            read.return_value = 'MemTotal: 8192 kB'
            self.assertEqual(self.settings.resource_usage(), {'RAM': (0, 0), 'Storage': (300, 1000)})
            read.return_value = info
            usage.side_effect = OSError()
            self.assertEqual(self.settings.resource_usage(), {'RAM': (2048 * 1024, 8192 * 1024), 'Storage': (0, 0)})

    def test_optional_lock_start_stop_and_conflict(self):
        spec = importlib.util.spec_from_file_location('idle_settings', LIB / 'idle_settings.py')
        idle = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, settings=self.settings):
            spec.loader.exec_module(idle)
        with patch.dict(sys.modules, idle_settings=idle), patch.object(self.settings, 'run', return_value='active') as run, \
                patch.object(idle, 'missing', return_value=[]), patch.object(idle, 'other_handler', return_value=False) as other:
            self.settings.apply_idle()
            prefs = idle.read()
            self.assertFalse(idle.enabled(prefs))
            idle.save(dict(prefs, style='solid'))
            self.settings.apply_idle()
            run.assert_not_called()
            active = dict(prefs, automatic=True, sleep=True, minutes=5)
            other.return_value = True
            with self.assertRaisesRegex(RuntimeError, 'Another swayidle'):
                idle.save(active)
            self.assertFalse(idle.enabled(idle.read()))
            run.assert_not_called()
            other.return_value = False
            idle.save(active)
            self.assertEqual(idle.watch_args(idle.read()), ['swayidle', '-w', '-C', '/dev/null',
                             'timeout', '300', idle.LOCK, 'before-sleep', idle.LOCK])
            self.settings.apply_idle()
            run.assert_called_with('systemctl', '--user', 'restart', idle.UNIT)
            idle.save(prefs)
            run.assert_called_with('systemctl', '--user', 'stop', idle.UNIT)
            with patch.object(idle, 'missing', return_value=['swaylock']):
                idle.save(dict(suspend_minutes=17))
                self.assertEqual(idle.watch_args(idle.read()), ['swayidle', '-w', '-C', '/dev/null',
                                 'timeout', '1020', '/usr/bin/systemctl --no-block suspend'])
                with self.assertRaisesRegex(RuntimeError, 'Install swaylock'):
                    idle.save(dict(sleep=True))
            idle.save(dict(sleep=True, automatic=True))
            self.assertEqual(idle.read()['suspend_minutes'], 17)
            idle.save(dict(suspend_minutes=0))
            self.assertTrue(idle.read()['sleep'])
            self.assertTrue(idle.read()['automatic'])
            idle.save(prefs)
            run.return_value = 'failed'
            with self.assertRaisesRegex(RuntimeError, 'did not start'):
                idle.save(active)
            self.assertEqual(idle.read(), prefs)

    def test_lock_shortcut_only_changes_on_setup_and_respects_conflicts(self):
        spec = importlib.util.spec_from_file_location('idle_settings', LIB / 'idle_settings.py')
        idle = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, settings=self.settings):
            spec.loader.exec_module(idle)
        keys = [key for key, _ in self.settings.keyboard()]
        legacy = [('C-l', 'erdos-lock')]
        self.settings.save_keyboard(keys, legacy)
        self.settings.apply_idle()
        self.assertEqual(self.settings.custom_keyboard(), legacy)
        occupied = [('W-L', 'husk')]
        self.settings.save_keyboard(keys, occupied)
        with self.assertRaisesRegex(ValueError, 'Shortcut used twice'):
            idle.add_shortcut()
        self.assertEqual(self.settings.custom_keyboard(), occupied)
        self.settings.save_keyboard(keys, [('C-l', 'husk')])
        idle.add_shortcut()
        self.assertEqual(self.settings.custom_keyboard(), [('C-l', 'husk'), ('W-l', 'erdos-lock')])

    def test_lock_setup_only_requests_missing_tools(self):
        helper = ROOT / 'config/includes.chroot/usr/bin/erdos-maintenance'
        self.executable('sudo', '#!/bin/sh\necho "mock $*"\n')
        with patch.dict(os.environ, PATH=str(self.bin)):
            result = subprocess.run([helper, 'setup-idle'], input='\n', capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('mock -- apt-get install --no-install-recommends swayidle\n', result.stdout)
            self.assertNotIn('swaylock', result.stdout)
            for missing in (' swaylock swayidle', ' swayidle', ''):
                result = subprocess.run([helper, 'setup-lock'], input='\n', capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                if missing:
                    self.assertIn('mock -- apt-get install --no-install-recommends' + missing + '\n', result.stdout)
                    self.executable(missing.split()[0], '#!/bin/sh\nexit 1\n')
                else:
                    self.assertNotIn('mock', result.stdout)
            self.assertEqual(subprocess.run([helper, 'setup-lock', 'extra']).returncode, 2)

    def test_packaged_launcher_can_use_one_personal_module(self):
        modules = self.root / '.local/lib/erdos'
        modules.mkdir(parents=True)
        module = modules / 'default_apps.py'
        module.write_text("from settings import DEFAULTS\nROLES = {'personal': None}\n"
                          "def launch(role): print(role, DEFAULTS['background'])\n")
        launcher = LIB.parent.parent / 'bin/erdos-launch'
        env = os.environ.copy()
        env.pop('PYTHONNOUSERSITE', None)
        def launch(*flags):
            return subprocess.run(['/usr/bin/python3', *flags, launcher, 'personal'],
                                  env=env, capture_output=True, text=True, timeout=10)
        result = launch()
        if os.geteuid() == 0:
            self.assertTrue(result.stderr.startswith('Usage: erdos-launch'), result)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'personal ' + self.settings.DEFAULTS['background'])
        self.assertTrue(launch('-I').stderr.startswith('Usage: erdos-launch'))
        module.unlink()
        self.assertTrue(launch().stderr.startswith('Usage: erdos-launch'))

    def test_stock_menu_uses_personal_category_icons_individually(self):
        data = self.root / 'custom-data'
        apps = data / 'applications'
        apps.mkdir(parents=True)
        for category in ('Graphics', 'Network'):
            (apps / f'{category}.desktop').write_text(
                f'[Desktop Entry]\nType=Application\nName={category}\nExec=true\nCategories={category};\n')
        icons = data / 'erdos/menu-icons'
        icons.mkdir(parents=True)
        packaged = LIB.parent.parent / 'share/erdos/menu-icons'
        shutil.copyfile(packaged / 'graphics.png', icons / 'graphics.png')
        modules = self.root / '.local/lib/erdos'
        modules.mkdir(parents=True)
        (modules / 'default_apps.py').write_text("def icon_name(app): return 'personal-icon'\n")
        env = {**os.environ, 'XDG_DATA_HOME': str(data), 'XDG_DATA_DIRS': str(data)}
        for key in ('PYTHONNOUSERSITE', 'PYTHONDONTWRITEBYTECODE', 'PYTHONPYCACHEPREFIX'):
            env.pop(key, None)
        result = subprocess.run([LIB.parent.parent / 'bin/erdos-applications'], check=True,
                                capture_output=True, text=True, timeout=10, env=env)
        root = ET.fromstring(result.stdout)
        menu = {item.get('label'): item.get('icon') for item in root.findall('menu')}
        self.assertEqual(menu['Graphics'], str(icons / 'graphics.png'))
        self.assertEqual(menu['Internet'], str(packaged / 'web-browser.png'))
        if os.geteuid() != 0:
            self.assertEqual(root.find('menu/item').get('icon'), 'personal-icon')
            self.assertFalse((modules / '__pycache__').exists())

    def test_masked_wallpaper_leaves_personal_display_setup_working(self):
        self.executable('systemctl', '#!/bin/sh\nif [ "$2" = restart ]; then echo "wallpaper masked" >&2; exit 1; fi\n')
        self.executable('erdos-displays', '#!/bin/sh\nprintf "%s\\n" "$@" > "$HOME/display-args"\n')
        errors = io.StringIO()
        with patch.object(self.settings, 'apply_session_appearance'), redirect_stderr(errors):
            self.settings.apply_session()
        self.assertEqual((self.root/'display-args').read_text(), '--apply\n')
        self.assertIn('wallpaper masked', errors.getvalue())

    def test_gesture_edits_inherit_updates_and_preserve_existing_overrides(self):
        defaults = self.root / 'defaults.conf'
        defaults.write_text('[swipe]\ndistance=120\n[bindings]\n3_up=overview-show\n4_up=none\n')
        user = self.config / 'erdos/gestures.conf'
        user.parent.mkdir(exist_ok=True)
        user.write_text('# personal settings\n[bindings]\n3_left=window-next\n4_right=exec my-panel "Volume 50%"\n')
        with patch.object(self.settings, 'SYSTEM_GESTURES', defaults):
            self.settings.save_gestures(120, {'4_up': 'workspaces-menu'})
            defaults.write_text('[swipe]\ndistance=200\n[bindings]\n3_up=none\n4_up=none\n')
            active = self.settings.gestures()
            self.assertEqual(active.getint('swipe', 'distance'), 200)
            self.assertEqual(active['bindings']['3_up'], 'none')
            self.assertEqual(active['bindings']['4_up'], 'workspaces-menu')
            self.assertEqual(active['bindings']['3_left'], 'window-next')
            self.assertEqual(active['bindings']['4_right'], 'exec my-panel "Volume 50%"')
            self.assertIn('# personal settings', user.read_text())
            self.settings.save_gestures(180, {'4_up': 'none'})
            defaults.write_text('[swipe]\ndistance=220\n[bindings]\n4_up=overview-show\n')
            active = self.settings.gestures()
            self.assertEqual(active.getint('swipe', 'distance'), 180)
            self.assertEqual(active['bindings']['4_up'], 'overview-show')

    def test_lid_policy_preserves_other_logind_files_and_restores_defaults(self):
        spec = importlib.util.spec_from_file_location('power_settings', LIB/'power_settings.py')
        power = importlib.util.module_from_spec(spec); spec.loader.exec_module(power)
        target = self.root/'logind.conf.d/90-erdos-lid.conf'
        target.parent.mkdir()
        other = target.parent/'50-hardware.conf'; other.write_text('[Login]\nHandlePowerKey=ignore\n')
        with patch.object(power, 'LID_FILE', target):
            self.assertEqual(power.lid_values(), ('default',)*3)
            power.save_lid(('ignore', 'suspend', 'default'))
            self.assertIn('HandleLidSwitch=ignore', target.read_text())
            self.assertIn('HandleLidSwitchExternalPower=suspend', target.read_text())
            self.assertNotIn('HandleLidSwitchDocked=', target.read_text())
            self.assertEqual(power.lid_values(), ('ignore', 'suspend', 'default'))
            saved = target.read_bytes()
            for invalid in [('ignore',), ('suspend', 'hibernate', 'default'), ('ignore\nHandlePowerKey=poweroff', 'default', 'default')]:
                with self.assertRaises(ValueError): power.save_lid(invalid)
                self.assertEqual(target.read_bytes(), saved)
            with patch.object(power.os, 'replace', side_effect=OSError('write failed')):
                with self.assertRaises(OSError): power.save_lid(('suspend',)*3)
            self.assertEqual(target.read_bytes(), saved)
            self.assertEqual(list(target.parent.glob('.erdos-lid-*')), [])
            target.write_text(power.MARKER+'[Login]\nHandlePowerKey=ignore\n')
            with self.assertRaises(ValueError): power.save_lid(('default',)*3)
            target.write_bytes(saved)
            power.save_lid(('default',)*3)
            self.assertFalse(target.exists())
            self.assertEqual(other.read_text(), '[Login]\nHandlePowerKey=ignore\n')
            target.symlink_to(other)
            with self.assertRaises(ValueError): power.save_lid(('ignore',)*3)
            self.assertEqual(other.read_text(), '[Login]\nHandlePowerKey=ignore\n')

    def charge_fixture(self, start=None):
        spec = importlib.util.spec_from_file_location('power_settings', LIB/'power_settings.py')
        power = importlib.util.module_from_spec(spec); spec.loader.exec_module(power)
        supplies = self.root/'power_supply'; battery = supplies/'BAT0'; battery.mkdir(parents=True)
        (battery/'type').write_text('Battery\n')
        (battery/'charge_control_end_threshold').write_text('100\n')
        if start is not None: (battery/'charge_control_start_threshold').write_text(str(start)+'\n')
        power.POWER_SUPPLIES = supplies; power.CHARGE_FILE = self.root/'etc/erdos/charge-limits.json'
        return power, battery

    def test_charge_limit_enable_boot_restore_and_disable_preserve_previous_thresholds(self):
        power, battery = self.charge_fixture(start=90)
        end = battery/'charge_control_end_threshold'; start = battery/'charge_control_start_threshold'
        write = Path.write_text
        def driver(path, text, *args, **kwargs):
            # Independent kernel constraint: start must never exceed stop.
            if path == end and int(text) < int(start.read_text()): raise OSError('stop below start')
            if path == start and int(text) > int(end.read_text()): raise OSError('start above stop')
            return write(path, text, *args, **kwargs)
        with patch.object(Path, 'write_text', driver):
            self.assertEqual(power.charge_batteries(), [dict(name='BAT0', current=100, enabled=False)])
            power.set_charge_limit('BAT0', 'on')
            self.assertEqual((int(end.read_text()), int(start.read_text())), (80,75))
            self.assertEqual(power.charge_batteries(), [dict(name='BAT0',current=80,enabled=True)])
            # Repeat saves must not replace the pre-ErdOS values with 80/75.
            power.set_charge_limit('BAT0', 'on')
            write(end, '100\n'); write(start, '0\n')
            power.restore_charge_limit('BAT0')
            self.assertEqual((int(end.read_text()), int(start.read_text())), (80,75))
            power.set_charge_limit('BAT0', 'off')
            self.assertEqual((int(end.read_text()), int(start.read_text())), (100,90))
            self.assertFalse(power.CHARGE_FILE.exists())
            power.restore_charge_limit('BAT0')
            self.assertEqual(int(end.read_text()),100)

    def test_charge_limit_rejection_and_save_failure_restore_hardware_without_persisting(self):
        power, battery = self.charge_fixture()
        end = battery/'charge_control_end_threshold'; write = Path.write_text
        def rounded(path, text, *args, **kwargs):
            return write(path, '85\n' if path == end and int(text) == 80 else text, *args, **kwargs)
        with patch.object(Path, 'write_text', rounded):
            with self.assertRaisesRegex(RuntimeError, 'reported limit: 85%'):
                power.set_charge_limit('BAT0','on')
        self.assertEqual(int(end.read_text()),100)
        self.assertFalse(power.CHARGE_FILE.exists())
        with patch.object(power.os, 'replace', side_effect=OSError('disk full')):
            with self.assertRaises(OSError): power.set_charge_limit('BAT0','on')
        self.assertEqual(int(end.read_text()),100)
        self.assertFalse(power.CHARGE_FILE.exists())
        self.assertEqual(list(power.CHARGE_FILE.parent.glob('.charge-limits-*')),[])
        for name, state in [('../BAT0','on'), ('BAT0','80'), ('BAT0',None), ('BAT0/charge_control_end_threshold','on')]:
            with self.assertRaises(ValueError): power.set_charge_limit(name,state)
        other = {'BAT1': dict(original_end=95,original_start=None,start=None)}
        power._save_charge_policy(other)
        power.set_charge_limit('BAT0','on');power.set_charge_limit('BAT0','off')
        self.assertEqual(power.charge_policy(),other)
        self.assertEqual(int(end.read_text()),100)
        power.CHARGE_FILE.unlink();power.CHARGE_FILE.symlink_to(self.root/'external-policy')
        with self.assertRaises(ValueError): power.set_charge_limit('BAT0','on')
        self.assertEqual(int(end.read_text()),100)
        power.CHARGE_FILE.unlink()
        end.chmod(0o444)
        self.assertEqual(power.charge_batteries(),[])
        end.unlink()
        self.assertEqual(power.charge_batteries(),[])

    def test_main_menu_icons_cover_every_action_and_submenu(self):
        root = ET.parse(self.config / 'labwc/menu.xml').find("menu[@id='root-menu']")
        for item in root:
            if item.tag == 'separator':
                continue
            icon = item.get('icon')
            self.assertTrue(icon, item.get('label'))
            if icon.startswith('/'):
                self.assertTrue((ROOT / 'config/includes.chroot' / icon.lstrip('/')).is_file(), icon)

    def render_menu(self):
        program = ROOT / 'config/includes.chroot/usr/bin/erdos-menu'
        return ET.fromstring(subprocess.check_output([sys.executable, str(program)], timeout=3))

    def test_menu_confirms_session_actions_without_rewriting_custom_commands(self):
        path = self.config / 'labwc/menu.xml'
        tree = ET.parse(path)
        root = tree.find("menu[@id='root-menu']")
        root.append(ET.fromstring('<item label="Custom"><action name="Execute">'
                                  '<command>systemctl reboot --help</command></action></item>'))
        root.append(ET.fromstring('<item label="Chain"><action name="Exit"/>'
                                  '<action name="Execute"><command>example</command></action></item>'))
        tree.write(path)
        saved = path.read_bytes()
        menu = self.render_menu()
        for label, key in [('Logout', 'logout'), ('Reboot', 'reboot'), ('Power off', 'poweroff')]:
            action, = menu.find(f"item[@label='{label}']")
            self.assertEqual(action.get('name'), 'Execute')
            self.assertEqual(action.findtext('command'), f'erdos-menu --confirm {key}')
        self.assertEqual(menu.findtext("item[@label='Custom']/action/command"), 'systemctl reboot --help')
        self.assertEqual(menu.find("item[@label='Chain']/action").get('name'), 'Exit')
        self.assertEqual(path.read_bytes(), saved)

    def test_default_menu_separates_settings_from_applications(self):
        menu = self.render_menu()
        entries = [item.get('label', item.tag) for item in menu]
        start = entries.index('Settings')
        self.assertEqual(entries[start:start+3], ['Settings', 'separator', 'Applications'])

    def test_only_unchanged_frigate_menus_get_the_divider_at_login(self):
        path = self.config / 'labwc/menu.xml'
        current = path.read_bytes()
        old = current.replace(b'    <separator />\n', b'', 1)
        custom = old.replace(b'label="Settings"', b'label="Preferences"')
        path.write_bytes(custom)
        self.settings.upgrade_stock_menu()
        self.assertEqual(path.read_bytes(), custom)
        path.write_bytes(old)
        self.settings.upgrade_stock_menu()
        self.assertEqual(path.read_bytes(), current)
        self.assertEqual(path.with_name('menu.xml.previous').read_bytes(), old)
        self.settings.upgrade_stock_menu()
        self.assertEqual(path.with_name('menu.xml.previous').read_bytes(), old)

    def test_volume_menu_reads_default_output_and_handles_missing_audio(self):
        self.executable('wpctl', """#!/bin/sh
[ "$*" = 'get-volume @DEFAULT_AUDIO_SINK@' ] || exit 2
[ "$OUTPUT" != error ] || exit 1
echo "$OUTPUT"
""")
        for output, expected in [('Volume: 0.65', '65%'), ('Volume: 0.00', '0%'),
                                 ('Volume: 0.32 [MUTED]', 'Muted'), ('error', 'Unavailable'),
                                 ('bad response', 'Unavailable')]:
            with self.subTest(output=output), patch.dict(os.environ, OUTPUT=output):
                menu = self.render_menu()
                labels = [item.get('label') for item in menu
                          if item.findtext('action/command') == 'erdos-settings --sound']
                self.assertEqual(labels, ['Volume: ' + expected])

    def test_wifi_menu_uses_active_access_point_and_preserves_status_actions(self):
        self.executable('nmcli', """#!/bin/sh
cat <<'EOF'
GENERAL.TYPE:wifi
GENERAL.STATE:30 (disconnected)
GENERAL.TYPE:wifi
GENERAL.STATE:100 (connected)
AP[1].IN-USE:
AP[2].IN-USE:*
AP[1].SSID:Neighbour
AP[2].SSID:Home_5G: Café & <lab>
AP[1].SIGNAL:97
AP[2].SIGNAL:74
EOF
""")
        menu = self.render_menu()
        actions = [item.findtext('action/command') for item in menu]
        index = actions.index('erdos-settings --network')
        self.assertEqual(actions[index-1], 'erdos-settings --time')
        self.assertEqual(actions[index+1:index+3], ['erdos-settings --sound', 'erdos-settings --power'])
        self.assertEqual(menu[index].get('label'), 'Wi-Fi: Home__5G: Café & <lab>')
        self.assertEqual(menu[index+2].get('erdos-status'), 'battery')

    def test_wifi_menu_refreshes_and_handles_missing_hardware_or_service(self):
        self.executable('nmcli', """#!/bin/sh
[ "$STATE" != error ] || exit 1
echo GENERAL.TYPE:ethernet
echo GENERAL.STATE:100
[ "$STATE" != absent ] || exit 0
echo GENERAL.TYPE:wifi
echo GENERAL.STATE:$STATE
""")
        for state, expected in [('30', 'Disconnected'), ('70', 'Connecting…'),
                                ('100', 'Connected'), ('20', 'Unavailable'),
                                ('error', 'Unavailable'), ('absent', None)]:
            with self.subTest(state=state), patch.dict(os.environ, STATE=state):
                menu = self.render_menu()
                labels = [item.get('label') for item in menu
                          if item.findtext('action/command') == 'erdos-settings --network']
                self.assertEqual(labels, ['Wi-Fi: ' + expected] if expected else [])
                self.assertIsNotNone(menu.find("item[@label='Logout']"))

    def test_menu_edit_preserves_personal_icons_omissions_and_comments(self):
        import xml.etree.ElementTree as ET
        path=self.config/'labwc/menu.xml';tree=ET.parse(path)
        root=tree.find("menu[@id='root-menu']")
        for node in root: node.attrib.pop('icon',None)
        terminal=root.find("item[@label='Terminal']");terminal.set('icon','custom-terminal')
        browser=root.find("item[@label='Web Browser']");browser.set('label','My browser')
        root.insert(0, ET.Comment('Keep this manual menu note'))
        path.write_text(ET.tostring(tree.getroot(),encoding='unicode'))
        source,rows=self.settings.menu_entries()
        rows=[('Renamed terminal',command,kind,original) if name=='Terminal' else (name,command,kind,original)
              for name,command,kind,original in rows]
        self.settings.save_menu(source,rows)
        self.assertEqual(ET.parse(path).find("menu/item[@label='Renamed terminal']").get('icon'),'custom-terminal')
        self.assertIn('Keep this manual menu note', path.read_text())
        self.assertIsNone(ET.parse(path).find("menu/item[@label='My browser']").get('icon'))

    def test_saving_a_linked_configuration_updates_its_target(self):
        target = self.root/'dotfiles'/'startup'
        target.parent.mkdir()
        target.write_text('#!/bin/sh\n')
        target.chmod(0o750)
        link = self.config/'labwc/autostart'
        link.unlink()
        link.symlink_to(target)
        self.settings.save_startup(target.read_text(), '#!/bin/sh\nmy-panel &\n')
        self.assertTrue(link.is_symlink())
        self.assertIn('my-panel', target.read_text())
        self.assertEqual(target.stat().st_mode & 0o777, 0o750)

    def test_repeated_power_key_shares_one_dialog_until_dismissed(self):
        menu = runpy.run_path(str(ROOT / 'config/includes.chroot/usr/bin/erdos-menu'))
        confirm = menu['confirm_session_action']
        opened = []

        def show(key):
            opened.append(key)
            if len(opened) == 1:
                confirm('poweroff')

        with patch.dict(os.environ, XDG_RUNTIME_DIR=str(self.root), LABWC_PID='321'), \
                patch.dict(confirm.__globals__, show_session_dialog=show):
            confirm('poweroff')
            self.assertEqual(opened, ['poweroff'])
            confirm('poweroff')
            self.assertEqual(opened, ['poweroff', 'poweroff'])

    def test_power_key_login_upgrades_once_and_respects_custom_actions(self):
        path = self.config / 'labwc/rc.xml'
        tree = ET.parse(path)
        keyboard = tree.find('keyboard')
        key = keyboard.find("keybind[@key='XF86PowerOff']")
        self.assertEqual(key.get('onRelease'), 'yes')
        self.assertEqual(key.findtext('action/command'), 'erdos-menu --confirm poweroff')
        keyboard.remove(key)
        tree.write(path)
        with patch.object(self.settings, 'run') as reload:
            self.assertTrue(self.settings.desktop_power_key())
            self.assertTrue(self.settings.desktop_power_key())
            reload.assert_called_once_with('labwc', '--reconfigure')
        tree = ET.parse(path)
        key, = tree.findall("keyboard/keybind[@key='XF86PowerOff']")
        key.find('action/command').text = 'my-power-menu'
        tree.write(path)
        original = path.read_bytes()
        self.assertFalse(self.settings.desktop_power_key())
        self.assertEqual(path.read_bytes(), original)

    def test_session_agent_holds_only_the_power_key_lock(self):
        from gi.repository import Gio, GLib
        read, write = os.pipe()
        self.addCleanup(os.close, read)
        handles = Gio.UnixFDList.new()
        index = handles.append(write)
        os.close(write)
        with patch.dict(os.environ, LABWC_PID='123'), patch.object(Gio, 'bus_get_sync') as bus, \
                patch.object(os, 'execlp') as launch, patch.object(os, 'set_inheritable') as inherit:
            call = bus.return_value.call_with_unix_fd_list_sync
            call.return_value = (GLib.Variant('(h)', (index,)), handles)
            self.settings.start_session_agent()
            self.assertEqual(call.call_args.args[3], 'Inhibit')
            self.assertEqual(call.call_args.args[4].unpack(), ('handle-power-key', 'ErdOS', 'Confirm power off', 'block'))
            launch.assert_called_once_with('erdos-polkit-agent', 'erdos-polkit-agent')
            fd, enabled = inherit.call_args.args
            self.assertTrue(enabled)
            with self.assertRaises(OSError):
                os.fstat(fd)
            call.side_effect = RuntimeError('unavailable')
            with redirect_stderr(io.StringIO()):
                self.settings.start_session_agent()
            self.assertEqual(launch.call_count, 2)
            self.assertEqual(inherit.call_count, 1)

    def test_login_leaves_a_personal_startup_script_alone(self):
        startup = self.config / 'labwc/autostart'
        target = self.root / 'my-session'
        personal = '#!/bin/sh\nerdos-settings --apply-session\nlxpolkit &\nmy-panel &\n'
        target.write_text(personal)
        startup.unlink()
        startup.symlink_to(target)
        for command in ('systemctl', 'erdos-displays', 'erdos-polkit-agent', 'lxpolkit'):
            self.executable(command, '#!/bin/sh\nexit 0\n')

        result = subprocess.run([sys.executable, str(ROOT / 'config/includes.chroot/usr/bin/erdos-settings'),
                                 '--apply-session'], check=True, capture_output=True, text=True)
        self.assertNotIn('ErdOS settings:', result.stderr)
        self.assertTrue(startup.is_symlink())
        self.assertEqual(target.read_text(), personal)

    def test_extended_command_shortcut_survives_adding_another_shortcut(self):
        from xml.etree import ElementTree as ET
        path = self.config / 'labwc/rc.xml'
        # A launcher originally added in Settings was extended by hand.
        binding = ('<keybind key="W-C-F8" erdos-custom="true" onRelease="yes">'
                   '<action name="Execute"><command>twig</command></action>'
                   '<action name="SnapToRegion" region="wide" /></keybind>')
        path.write_text(path.read_text().replace('</keyboard>', binding + '</keyboard>'))
        keys = [key for key, _ in self.settings.keyboard()]
        commands = self.settings.custom_keyboard() + [('W-C-F9', 'husk')]
        self.settings.save_keyboard(keys, commands, self.settings.keyboard_source())
        saved = ET.parse(path).find("keyboard/keybind[@key='W-C-F8']")
        self.assertEqual(saved.get('onRelease'), 'yes')
        self.assertEqual([action.get('name') for action in saved.findall('action')],
                         ['Execute', 'SnapToRegion'])
        self.assertEqual(saved.findall('action')[1].get('region'), 'wide')
        self.assertIn(('W-C-F9', 'husk'), self.settings.custom_keyboard())

    def test_menu_and_shortcut_edits_can_be_retried_after_a_failed_reload(self):
        settings = self.settings
        menu_source, entries = settings.menu_entries()
        entries.append(('Retry test', 'true', 'Command', ''))
        keyboard_source = settings.keyboard_source()
        keys = [key for key, _ in settings.keyboard()]
        keys[0] = 'W-C-A-F12'
        for filename, save in (
            ('menu.xml', lambda: settings.save_menu(menu_source, entries)),
            ('rc.xml', lambda: settings.save_keyboard(keys, original=keyboard_source)),
        ):
            with self.subTest(filename=filename):
                path = self.config / 'labwc' / filename
                before = path.read_bytes()
                with patch.dict(os.environ, FAIL_RELOAD='1'), self.assertRaises(RuntimeError):
                    save()
                self.assertEqual(path.read_bytes(), before)
                save()
                self.assertNotEqual(path.read_bytes(), before)

    def test_cursor_persistence_and_failed_reload_restore_related_files(self):
        icons = self.root / 'icons/Test Cursor/cursors'; icons.mkdir(parents=True)
        with patch.dict(os.environ, XCURSOR_PATH=str(icons.parent.parent)):
            env = self.config / 'labwc/environment'
            env.write_text('CUSTOM=keep\nXKB_DEFAULT_LAYOUT=us\n')
            gtk = self.config / 'gtk-3.0/settings.ini'
            original = env.read_bytes(), gtk.read_bytes()
            with patch.dict(os.environ, FAIL_RELOAD='1'):
                with self.assertRaises(RuntimeError): self.settings.set_cursor('Test Cursor', 48)
            self.assertEqual((env.read_bytes(), gtk.read_bytes()), original)
            self.settings.set_cursor('Test Cursor', 48)
            self.assertEqual(self.settings.cursor_values(), ('Test Cursor', 48))
            self.assertIn('CUSTOM=keep', env.read_text())
            self.assertIn('gtk-font-name', gtk.read_text())
            self.assertTrue(gtk.with_name('settings.ini.previous').exists())

    def test_login_applies_displays_when_the_personal_theme_has_a_typo(self):
        path = self.config / 'gtk-3.0/settings.ini'
        personal = '[Settings\ngtk-theme-name=Adwaita\n'
        path.write_text(personal)
        self.executable('systemctl', '#!/bin/sh\nexit 0\n')
        self.executable('erdos-displays', '#!/bin/sh\nprintf "%s" "$1" > "$HOME/display-action"\n')
        result = subprocess.run([sys.executable, str(ROOT / 'config/includes.chroot/usr/bin/erdos-settings'),
                                 '--apply-session'], check=True, capture_output=True, text=True)
        self.assertIn('ErdOS appearance:', result.stderr)
        self.assertEqual((self.root / 'display-action').read_text(), '--apply')
        self.assertEqual(path.read_text(), personal)

    def test_gtk_controls_preserve_personal_keyfile_entries(self):
        from gi.repository import GLib
        path = self.config / 'gtk-3.0/settings.ini'
        target = self.root / 'personal-theme.ini'
        stock = path.read_text()
        path.unlink()
        path.symlink_to(target)
        icons = self.root / '.local/share/icons/Personal/cursors'
        icons.mkdir(parents=True)
        personal = ('\n# Keep the labels for my theme selector\n[MyTheme]\n'
                    'Label=Slate\nLabel[ga]=Slinn\nAccent=Blue\naccent=Green\n')
        changes = [
            (self.settings.set_gtk_appearance, ('Adwaita', 'Sans 13', True, 'Adwaita'), 'gtk-font-name', 'Sans 13'),
            (self.settings.set_cursor, ('Personal', 48), 'gtk-cursor-theme-size', '48'),
            (self.settings.set_window_buttons, ('right', True, False), 'gtk-decoration-layout', ':minimize,close'),
        ]
        for apply, args, key, expected in changes:
            with self.subTest(key=key):
                target.write_text(stock + personal)
                apply(*args)
                self.assertTrue(path.is_symlink())
                self.assertIn('# Keep the labels for my theme selector', target.read_text())
                actual = GLib.KeyFile()
                actual.load_from_file(str(target), GLib.KeyFileFlags.KEEP_TRANSLATIONS)
                self.assertEqual(actual.get_string('Settings', key), expected)
                self.assertEqual(actual.get_string('MyTheme', 'Accent'), 'Blue')
                self.assertEqual(actual.get_string('MyTheme', 'accent'), 'Green')
                self.assertEqual(actual.get_locale_string('MyTheme', 'Label', 'ga'), 'Slinn')

    def test_window_controls_change_both_layouts_without_touching_shortcuts(self):
        import configparser
        import xml.etree.ElementTree as ET
        keys=self.settings.keyboard()
        self.assertEqual(self.settings.window_button_options(), (False, False))
        cases = [('left', False, False, 'close:', 'close:'),
                 ('right', False, False, ':close', ':close'),
                 ('left', True, True, 'close,iconify,max:', 'close,minimize,maximize:'),
                 ('right', True, True, ':iconify,max,close', ':minimize,maximize,close'),
                 ('left', True, False, 'close,iconify:', 'close,minimize:'),
                 ('right', False, True, ':max,close', ':maximize,close')]
        for side,minimize,maximize,layout,gtk_layout in cases:
            self.settings.set_window_buttons(side, minimize, maximize)
            self.assertEqual(self.settings.window_button_options(), (minimize, maximize))
            self.assertEqual(self.settings.window_button_side(),side)
            self.assertEqual(ET.parse(self.config/'labwc/rc.xml').findtext('theme/titlebar/layout'),layout)
            parser=configparser.ConfigParser();parser.read(self.config/'gtk-3.0/settings.ini')
            self.assertEqual(parser['Settings']['gtk-decoration-layout'],gtk_layout)
            self.assertIn('gtk-font-name',parser['Settings'])
            self.assertEqual(self.settings.keyboard(),keys)

    def test_repeat_and_caps_preserve_layout_switching_and_shortcuts(self):
        env = self.config / 'labwc/environment'
        env.write_text('XKB_DEFAULT_LAYOUT=us,gb\nXKB_DEFAULT_OPTIONS=grp:win_space_toggle,numlock:mac,caps:escape\nCUSTOM=keep\n')
        original_keys = self.settings.keyboard()
        self.settings.set_keyboard_behavior(40, 300, 'ctrl:nocaps')
        self.assertEqual(self.settings.keyboard_behavior(), (40, 300, 'ctrl:nocaps'))
        self.assertEqual(self.settings.keyboard(), original_keys)
        self.assertIn('grp:win_space_toggle,numlock:mac,ctrl:nocaps', env.read_text())
        self.assertIn('XKB_DEFAULT_LAYOUT=us,gb', env.read_text())
        self.settings.set_keyboard_behavior(0, 600, 'default')
        self.assertIn('grp:win_space_toggle,numlock:mac', env.read_text())
        before = env.read_bytes()
        with self.assertRaises(ValueError): self.settings.set_keyboard_behavior(-1, 600, 'default')
        self.assertEqual(env.read_bytes(), before)

    def test_touchpad_options_preserve_other_device_configuration(self):
        import xml.etree.ElementTree as ET
        path = self.config / 'labwc/rc.xml'
        before = ET.parse(path).find('keyboard')
        prefs = self.settings.preferences()
        prefs.update(disable_while_typing=False, disable_on_mouse=True)
        self.settings.touchpad(prefs)
        tree = ET.parse(path)
        self.assertEqual(tree.findtext("libinput/device[@category='touchpad']/disableWhileTyping"), 'no')
        self.assertEqual(tree.findtext("libinput/device[@category='touchpad']/sendEventsMode"), 'disabledOnExternalMouse')
        self.assertEqual(ET.tostring(tree.find('keyboard')), ET.tostring(before))

    def mock_outputs(self):
        self.state = self.root / 'outputs.json'
        mode = dict(width=1280, height=800, refresh=60.0, preferred=True)
        items = [dict(name=name, enabled=enabled, modes=[{**mode, 'current': enabled}],
                      scale=1.0, position=dict(x=x, y=0), transform='normal')
                 for name, enabled, x in [('eDP-1', True, 0), ('HDMI-A-1', False, 1280)]]
        self.state.write_text(json.dumps(items))
        os.environ['ERDOS_TEST_OUTPUTS'] = str(self.state)
        self.addCleanup(os.environ.pop, 'ERDOS_TEST_OUTPUTS', None)
        self.executable('wlr-randr', '''#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
p=Path(os.environ['ERDOS_TEST_OUTPUTS']); items=json.loads(p.read_text()); args=sys.argv[1:]
if args==['--json']: print(json.dumps(items));sys.exit(0)
by_name={item['name']:item for item in items};i=0
while i<len(args):
 key=args[i];i+=1
 if key=='--output': item=by_name[args[i]];i+=1
 elif key in ('--on','--off'):
  item['enabled']=key=='--on'
  for mode in item['modes']:mode['current']=item['enabled']
 elif key=='--mode':
  value=args[i];i+=1
  for mode in item['modes']:mode['current']=value==f"{mode['width']}x{mode['height']}@{mode['refresh']}Hz"
 elif key=='--scale':item['scale']=float(args[i]);i+=1
 elif key=='--transform':item['transform']=args[i];i+=1
 elif key=='--pos':item['position']=dict(zip(('x','y'),map(int,args[i].split(','))));i+=1
 else:raise ValueError(key)
p.write_text(json.dumps(items))
''')

    def trial(self, targets, answer):
        process = subprocess.Popen([sys.executable, '-B', str(LIB / 'display_settings.py')],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        process.stdin.write(json.dumps(targets) + '\n'); process.stdin.flush()
        ready = json.loads(process.stdout.readline())
        self.assertEqual(ready['status'], 'ready')
        process.stdin.write(answer + '\n');process.stdin.flush()
        stdout, stderr = process.communicate(timeout=5)
        self.assertEqual(process.returncode, 0, stderr)
        return json.loads(stdout)['status']

    def test_display_enable_disable_confirm_restore_and_login_persistence(self):
        self.mock_outputs()
        items = self.displays.outputs()
        targets = {item['name']:self.displays.current_settings(item) for item in items}
        targets['eDP-1']['mode'] = None
        targets['HDMI-A-1']['mode'] = items[1]['preferred']
        # Cancelling must restore the previously enabled laptop output as well.
        self.assertEqual(self.trial(targets, 'revert'), 'restored')
        self.assertEqual([(item['name'], bool(item['mode'])) for item in self.displays.outputs()], [('eDP-1', True), ('HDMI-A-1', False)])
        self.assertEqual(self.trial(targets, 'keep'), 'kept')
        self.assertEqual([(item['name'], bool(item['mode'])) for item in self.displays.outputs()], [('eDP-1', False), ('HDMI-A-1', True)])
        prefs = self.settings.preferences()
        self.assertIsNone(prefs['display_modes']['configurations']['eDP-1']['mode'])
        # Simulate the compositor's next-login defaults; saved disabled states win.
        self.mock_outputs()
        self.displays.automatic()
        self.assertEqual([(item['name'], bool(item['mode'])) for item in self.displays.outputs()], [('eDP-1', False), ('HDMI-A-1', True)])
        for target in targets.values():target['mode']=None
        before=self.state.read_bytes()
        with self.assertRaisesRegex(ValueError, 'at least one'):self.displays.layout(self.displays.outputs(), targets)
        self.assertEqual(self.state.read_bytes(), before)

    def test_relative_monitor_positions_handle_scaling_rotation_chains_and_invalid_references(self):
        base = {'eDP-1':dict(mode='1920x1080@60Hz',scale=1.25,transform='normal',x=100,y=50),
                'HDMI-A-1':dict(mode='1920x1080@60Hz',scale=1.0,transform='90',x=0,y=0)}
        for direction,expected in [('right',(1636,50)),('left',(-980,50)),('above',(100,-1870)),('below',(100,914))]:
            actual=self.displays.arrange(base,{'HDMI-A-1':(direction,'eDP-1')})
            self.assertEqual((actual['HDMI-A-1']['x'],actual['HDMI-A-1']['y']),expected)
            self.assertEqual(base['HDMI-A-1']['x'],0)
        third={**base,'DP-1':dict(mode='1280x720@60Hz',scale=1,transform='normal',x=0,y=0)}
        actual=self.displays.arrange(third,{'HDMI-A-1':('right','eDP-1'),'DP-1':('below','HDMI-A-1')})
        self.assertEqual((actual['DP-1']['x'],actual['DP-1']['y']),(1636,1970))
        with self.assertRaisesRegex(ValueError,'loop'):
            self.displays.arrange(base,{'HDMI-A-1':('right','eDP-1'),'eDP-1':('left','HDMI-A-1')})
        disabled={**base,'eDP-1':{**base['eDP-1'],'mode':None}}
        with self.assertRaisesRegex(ValueError,'enabled screen'):
            self.displays.arrange(disabled,{'HDMI-A-1':('right','eDP-1')})

    def test_media_shortcuts_use_readable_names_without_changing_key_bindings(self):
        cases = [('W-Print', 'Super + Print Screen'),
                 ('XF86AudioRaiseVolume', 'Volume up'),
                 ('XF86AudioMute', 'Mute sound'),
                 ('XF86AudioMicMute', 'Mute microphone'),
                 ('S-XF86MonBrightnessDown', 'Shift + Brightness down')]
        for binding, label in cases:
            with self.subTest(binding=binding):
                self.assertEqual(self.settings.shortcut_label(binding), label)
                self.assertEqual(self.settings.shortcut_value(label), binding)

    def test_maintenance_reports_real_completion_and_failure_even_with_detached_terminals(self):
        helper = ROOT/'config/includes.chroot/usr/bin/erdos-maintenance'
        (self.bin/'erdos-maintenance').symlink_to(helper)
        self.executable('sudo', '#!/bin/sh\nexit "${ERDOS_TEST_EXIT:-0}"\n')
        self.executable('x-terminal-emulator', '\n'.join([
            '#!/usr/bin/python3', 'import os,subprocess,sys', 'from pathlib import Path',
            'command=sys.argv[2:]', 'mode=os.environ.get("ERDOS_TEST_TERMINAL", "normal")',
            'if mode=="closed":',
            ' Path(command[2],"started").write_text(str(os.getpid()))',
            ' os._exit(9)',
            'child=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)',
            'if mode!="detached": sys.exit(child.wait())', ''
        ]))
        with patch.object(self.settings.tempfile, 'tempdir', str(self.root)):
            for mode in ('normal','detached'):
                with self.subTest(terminal=mode), patch.dict(os.environ, ERDOS_TEST_TERMINAL=mode):
                    operation = self.settings.launch_maintenance('update')
                    self.assertTrue(callable(operation))
                    self.assertFalse(list(self.root.glob('erdos-maintenance-*')), 'launch must wait until the worker runs')
                    self.assertEqual(operation(), 'Package lists refreshed.')
                    for code in ('7','130'):
                        with patch.dict(os.environ,ERDOS_TEST_EXIT=code):
                            with self.assertRaises(RuntimeError): self.settings.launch_maintenance('upgrade')()
                    self.assertFalse(list(self.root.glob('erdos-maintenance-*')))
            # Success must be reported before the terminal's final Enter prompt.
            with tempfile.TemporaryDirectory(dir=self.root) as report:
                child = subprocess.Popen([str(helper),'--report',report,'update'],stdin=subprocess.PIPE,
                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,text=True)
                try:
                    import time
                    deadline = time.monotonic()+3
                    while not (Path(report)/'result').exists() and time.monotonic()<deadline: time.sleep(.02)
                    self.assertEqual((Path(report)/'result').read_text().strip(),'0')
                    self.assertIsNone(child.poll(), 'terminal should still be waiting for Enter')
                finally:
                    child.communicate('\n',timeout=3)
            with patch.dict(os.environ, ERDOS_TEST_TERMINAL='closed'):
                with self.assertRaisesRegex(RuntimeError,'without confirming completion'):
                    self.settings.launch_maintenance('update')()
            self.assertFalse(list(self.root.glob('erdos-maintenance-*')))

    def test_accounts_require_a_separate_current_administrator_and_stable_identity(self):
        with patch.object(sys, 'path', [str(LIB), *sys.path]):
            import account_settings as accounts
            for args in [('create', '-x', 'new'), ('grant', 'sam;id', '1234'),
                         ('remove', '../sam', '1234'), ('revoke', 'sam', '0'),
                         ('create', 'sam', '1234'), ('unknown', 'sam', '1234')]:
                with self.assertRaises(ValueError):
                    self.settings.launch_maintenance('account', *args)
            with self.assertRaises(ValueError):
                self.settings.launch_maintenance('password', 'sam')
        users = {'alex': accounts.Account('alex', 1000, True),
                 'sam': accounts.Account('sam', 1001, False)}
        with patch.object(accounts, 'accounts', return_value=users), patch.object(accounts.pwd, 'getpwnam') as lookup:
            lookup.side_effect = lambda name: type("Entry", (), {"pw_uid": users[name].uid})
            for action, name, uid, caller in [('remove','alex',1000,1000), ('revoke','alex',1000,1000),
                                              ('grant','sam',1001,1001), ('remove','sam',1002,1000),
                                              ('remove','root',1001,1000), ('revoke','sam',1001,1000)]:
                with self.assertRaises(ValueError):
                    accounts.check_change(action,name,str(uid),caller)
            accounts.check_change('grant','sam','1001',1000)

    def test_maintenance_allowlist_exit_status_and_interactive_commands(self):
        log=self.root/'sudo.json'
        with patch.dict(os.environ, ERDOS_TEST_SUDO=str(log)):
            self.executable('sudo', '''#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
Path(os.environ['ERDOS_TEST_SUDO']).write_text(json.dumps(sys.argv[1:]))
sys.exit(int(os.environ.get('ERDOS_TEST_EXIT','0')))
''')
            helper=ROOT/'config/includes.chroot/usr/bin/erdos-maintenance'
            for action, command in [('update',['update']),('upgrade',['--with-new-pkgs','upgrade']),('autopurge',['autoremove','--purge']),('clean',['clean'])]:
                result=subprocess.run([str(helper),action],input='\n',capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual(json.loads(log.read_text()),['--','apt-get',*command])
            result=subprocess.run([str(helper),'lid','ignore','suspend','default'],input='\n',capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(log.read_text()),['--','/usr/lib/erdos/configure-power','ignore','suspend','default'])
            self.assertIn('after restarting',result.stdout)
            result=subprocess.run([str(helper),'charge-limit','BAT0','on'],input='\n',capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(log.read_text()),['--','/usr/lib/erdos/configure-power','charge','BAT0','on'])
            log.unlink()
            self.assertEqual(subprocess.run([str(helper),'upgrade;touch bad'],capture_output=True).returncode,2)
            self.assertFalse(log.exists())
            with patch.dict(os.environ,ERDOS_TEST_EXIT='7'):
                self.assertEqual(subprocess.run([str(helper),'upgrade'],input='\n',capture_output=True,text=True).returncode,7)


if __name__=='__main__':unittest.main(verbosity=2)

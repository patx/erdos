#!/usr/bin/env python3
"""GTK interaction contracts with disposable config and explicit hardware fixtures."""
import os,sys,shutil,time,json,re,subprocess,importlib.util,importlib.machinery
import xml.etree.ElementTree as ET
import shlex
import runpy
from pathlib import Path
from unittest.mock import Mock, patch
ROOT=Path(__file__).resolve().parents[2]
root=Path(os.environ['ERDOS_TEST_DIR'])/'settings-ui';root.mkdir(exist_ok=True)
home=root/'home';home.mkdir(exist_ok=True)
shutil.copytree(str(ROOT/'config/includes.chroot/etc/skel'),home,dirs_exist_ok=True)
os.environ.update(HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),XDG_DATA_HOME=str(home/'.local/share'),GSETTINGS_BACKEND='memory',NO_AT_BRIDGE='1')
sys.dont_write_bytecode=True
lib=str(ROOT/'config/includes.chroot/usr/lib/erdos');sys.path.insert(0,lib)
import gi
gi.require_version('Gtk','3.0')
gi.require_version('GdkPixbuf','2.0')
from gi.repository import Gtk,Gdk,Gio,GLib,GdkPixbuf
import settings as backend,network_settings,display_settings,language_settings,power_settings
power_settings.LID_FILE=home/'logind.conf.d/90-erdos-lid.conf'
power_settings.CHARGE_FILE=home/'erdos-charge-limits.json'
power_settings.POWER_SUPPLIES=home/'power_supply'
battery=power_settings.POWER_SUPPLIES/'BAT0';battery.mkdir(parents=True)
(battery/'type').write_text('Battery\n')
(battery/'charge_control_end_threshold').write_text('100\n')

language_state=['C.utf8','en_US.UTF-8']
language_settings.system_values=lambda: tuple(language_state)
Gtk.init([])


def test_session_prompts():
    menu = runpy.run_path(str(ROOT / 'config/includes.chroot/usr/bin/erdos-menu'))
    for key, label, command in [
        ('logout', 'Log out', ['labwc', '--exit']),
        ('reboot', 'Restart', ['systemctl', 'reboot']),
        ('poweroff', 'Power off', ['systemctl', 'poweroff']),
    ]:
        for response in (Gtk.ResponseType.CANCEL, Gtk.ResponseType.DELETE_EVENT, Gtk.ResponseType.ACCEPT):
            observed = []
            def respond():
                dialog = next(w for w in Gtk.Window.list_toplevels() if isinstance(w, Gtk.MessageDialog))
                observed.append((dialog.get_default_widget() == dialog.get_widget_for_response(Gtk.ResponseType.CANCEL),
                                 dialog.get_widget_for_response(Gtk.ResponseType.ACCEPT).get_label()))
                dialog.response(response)
                return False

            with patch.object(subprocess, 'run') as execute:
                GLib.idle_add(respond)
                menu['confirm_session_action'](key)
                assert observed == [(True, label)]
                if response == Gtk.ResponseType.ACCEPT:
                    execute.assert_called_once_with(command, check=True)
                else:
                    execute.assert_not_called()


test_session_prompts()


def test_bluetooth_prompts():
    bt = object.__new__(bluetooth_settings.Bluetooth)
    bt.app = Mock(window=Gtk.Window())
    bt.devices = Mock()
    bt.owner, bt.closed, bt.pairing = 'owner', False, '/device'
    bt.devices.get_active_id.return_value = bt.pairing
    bt.objects = {bt.pairing: {bluetooth_settings.DEVICE: {'Adapter': '/adapter', 'Alias': 'Keyboard'}}}
    bt.operation, bt.call = Mock(), Mock()
    bt.pending = bt.dialog = None
    bt.forget()
    dialog = next(w for w in Gtk.Window.list_toplevels() if isinstance(w, Gtk.MessageDialog))
    assert dialog.get_default_widget() == dialog.get_widget_for_response(Gtk.ResponseType.CANCEL)
    assert dialog.get_widget_for_response(Gtk.ResponseType.YES).get_style_context().has_class('destructive-action')
    dialog.response(Gtk.ResponseType.CANCEL)
    bt.operation.assert_not_called()
    invocation = Mock()
    bt.agent(None, bt.owner, None, None, 'RequestConfirmation', GLib.Variant('(ou)', (bt.pairing, 42)), invocation)
    assert '000042' in bt.dialog.get_property('secondary-text')
    assert bt.dialog.get_default_widget() == bt.dialog.get_widget_for_response(Gtk.ResponseType.CANCEL)
    bt.dialog.response(Gtk.ResponseType.OK)
    invocation.return_value.assert_called_once_with(None)
    bt.app.window.destroy()


import bluetooth_settings
test_bluetooth_prompts()
print('PASS Bluetooth forget cancellation and pairing code confirmation')
print('PASS session confirmation buttons, default cancellation and dismissal')

# Explicit device fixtures: UI behavior is tested without touching host devices.
network_settings.snapshot=lambda: dict(radio=True,wifi=[['wlan0','wifi','connected','Home Wi-Fi']],devices=[['wlan0','wifi','connected','Home Wi-Fi']],aps=[['*','aa:bb:cc:dd:ee:ff','Home Wi-Fi','85','WPA2'],['','aa:bb:cc:dd:ee:01','Guest','65','WPA2']],profiles=[['one','Home Wi-Fi','wifi','yes']],connections=[['one','Home Wi-Fi','wifi','yes']],internet='full')
outputs=[dict(name='eDP-1',primary=True,modes=['1366x768@60Hz','1280x720@60Hz'],mode='1366x768@60Hz',preferred='1366x768@60Hz',scale=1.0,x=0,y=0,transform='normal'),dict(name='HDMI-A-1',primary=False,modes=['1920x1080@60Hz'],mode='1920x1080@60Hz',preferred='1920x1080@60Hz',scale=1.0,x=1366,y=0,transform='normal')]
backend.audio_choices=lambda: ({'Audio/Sink':{'speakers':('Laptop speakers','10',None),'headphones':('Headphones','11',None)},'Audio/Source':{'mic':('Built-in microphone','12',None)}},{'Audio/Sink':'speakers','Audio/Source':'mic'})
backend.resolve_audio_node=lambda name: {'speakers':'10','headphones':'11','mic':'12'}[name]
backend.power_info=lambda: ([dict(name='Battery',status='Charging',capacity='76',health=93,cycles='182')],True)
backend.system_information=lambda: 'ErdOS 1.0.0-rc.1\nDebian 13\nSession: Wayland\nlabwc 0.9.7'
time_state={'NTP':'yes','NTPSynchronized':'yes'}
def run(*args,**kwargs):
 if args[:2]==('wlr-randr','--json'): return json.dumps([dict(name=o['name'],enabled=True,description='Test monitor' if not o['primary'] else 'Laptop panel',modes=[dict(width=int(m.split('x')[0]),height=int(m.split('x')[1].split('@')[0]),refresh=float(m.split('@')[1].removesuffix('Hz')),current=m==o['mode'],preferred=m==o['preferred']) for m in o['modes']],scale=o['scale'],position=dict(x=o['x'],y=o['y']),transform='normal') for o in outputs])
 if args[:2]==('wpctl','get-volume'): return 'Volume: 0.50'
 if args[:2]==('timedatectl','list-timezones'): return 'America/New_York\nEurope/London\nEurope/Paris'
 if args[:2]==('timedatectl','set-ntp'):
  time_state['NTP']='yes' if args[2]=='true' else 'no';return ''
 if args and args[0]=='timedatectl': return 'America/New_York' if '--value' in args else '\n'.join(key+'='+value for key,value in time_state.items())
 if args[:2]==('bash','-n'):
  import subprocess
  return subprocess.run(args,input=kwargs.get('input'),text=True,check=True,capture_output=True).stdout
 return ''
backend.run=run
data=home/'.local/share/applications';data.mkdir(parents=True,exist_ok=True)
(data/'audit-start.desktop').write_text('[Desktop Entry]\nType=Application\nName=Test startup app\nExec=/usr/bin/touch "' + str(root/'startup-launched') + '"\nIcon=application-x-executable\n')
(home/'.config/erdos').mkdir(exist_ok=True)
panel_dir = home/'.config/erdos/settings.d'
panel_dir.mkdir()
(panel_dir/'dock.desktop').write_text('[Desktop Entry]\nType=Application\nName=Dock controls\nExec=/usr/bin/touch "' + str(root/'dock-opened') + '"\n')
startup_dir = home/'.config/autostart'
startup_dir.mkdir()
widget = startup_dir/'widget.desktop'
widget.write_text('# my widget\n[Desktop Entry]\nType=Application\nName=Desktop widget\nExec=/usr/bin/touch "' + str(root/'widget-started') + '"\nOnlyShowIn=labwc;\n')
gesture_file = home/'.config/erdos/gestures.conf'
personal_swipe = 'exec my-desktop-panel "Volume 50%"'
gesture_file.write_text((ROOT/'config/includes.chroot/etc/erdos/gestures.conf').read_text().replace('4_up = none', '4_up = ' + personal_swipe))
(home/'.config/labwc/environment').write_text('XKB_DEFAULT_LAYOUT=us,gb\nXKB_DEFAULT_VARIANT=,\nXKB_DEFAULT_OPTIONS=grp:alt_shift_toggle\n')
loader=importlib.machinery.SourceFileLoader('settings_ui',str(ROOT/'config/includes.chroot/usr/bin/erdos-settings'))
spec=importlib.util.spec_from_loader(loader.name,loader);ui=importlib.util.module_from_spec(spec);loader.exec_module(ui)
app=ui.Settings();app.register(None)
original_load=app.load_section
def load(page,fetch,populate,on_error=None):
 if fetch.__name__=='capabilities': return populate(page,['Suspend','Hibernate'])
 return original_load(page,fetch,populate,on_error)
app.load_section=load
app.activate()
def settle(seconds=.15):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  while Gtk.events_pending(): Gtk.main_iteration_do(False)
  time.sleep(.01)
def walk_widgets(root):
 yield root
 if isinstance(root,Gtk.Container):
  for child in root.get_children(): yield from walk_widgets(child)

def page(name):
 app.stack.set_visible_child_name(name);settle(.3)
 child=app.stack.get_visible_child();return child.get_child().get_child()
settle(2)
assert app.stack.get_visible_child_name() == 'Appearance'
assert not hasattr(app, 'network_page'), 'default launch must not query NetworkManager'
assert not hasattr(app, 'bluetooth_page'), 'Bluetooth must not start before its page is opened'
assert len(app.page_builders)==len(app.stack.get_children())-1, 'unopened settings must remain uninitialized'
print('PASS unopened pages do not create controls or start Bluetooth queries',flush=True)
gib = 1024**3
import itertools
with patch.object(backend, 'cpu_sample', side_effect=((i, 4*i) for i in itertools.count(1))), patch.object(backend, 'resource_usage', return_value={'RAM':(gib, 4*gib), 'Storage':(32*gib, 64*gib)}) as read_usage:
 about = page('About')
 bars = {w.get_accessible().get_name():w for w in walk_widgets(about) if isinstance(w, Gtk.ProgressBar)}
 assert bars['CPU'].get_fraction()==0
 assert bars['RAM'].get_fraction()==.25 and bars['Storage'].get_fraction()==.5
 read_usage.return_value = {'RAM':(2*gib,4*gib), 'Storage':(0,0)}
 settle(4.2)
 assert bars['CPU'].get_fraction()==.25
 assert bars['RAM'].get_fraction()==.5 and bars['Storage'].get_fraction()==0
 copy_button = next(w for w in walk_widgets(about) if isinstance(w,Gtk.Button) and w.get_label()=='Copy system information')
 with patch.object(Gtk.Clipboard, 'get') as clipboard:
  copy_button.clicked()
  report = clipboard.return_value.set_text.call_args.args[0]
  assert 'CPU: 25%' in report
  assert 'RAM: 2.00 of 4.00 GiB used · 50%' in report and 'Storage: Unavailable' in report
 page('Appearance')
 count = read_usage.call_count
 settle(4.2)
 assert read_usage.call_count==count
 page('About')
 assert read_usage.call_count>count
 assert bars['CPU'].get_fraction()==0
print('PASS live About meters, clipboard and hidden-page timer shutdown', flush=True)
import account_settings
Account = account_settings.Account
demo_users = {'alex': Account('alex', os.getuid(), True), 'sam': Account('sam', 4321, False)}
with patch.object(account_settings, 'accounts', return_value=demo_users):
 accounts_page = page('Accounts')
 def account_control(title):
  return next(w for w in walk_widgets(accounts_page) if isinstance(w, (Gtk.Button, Gtk.Entry, Gtk.ComboBox)) and w.get_accessible().get_name()==title)
 selected = account_control('Account')
 access = account_control('Administrator access')
 remove = account_control('Remove login')
 username = account_control('Username')
 add = account_control('Standard account')
 assert not access.get_sensitive() and not remove.get_sensitive() and not add.get_sensitive()
 selected.set_active_id('sam')
 assert access.get_sensitive() and remove.get_sensitive() and access.get_label()=='Grant access…'
 confirmations=[]
 def answer():
  dialog=next(w for w in Gtk.Window.list_toplevels() if isinstance(w,Gtk.MessageDialog))
  try:
   field=next((w for w in walk_widgets(dialog) if isinstance(w,Gtk.Entry)), None)
   if field:
    ok=dialog.get_widget_for_response(Gtk.ResponseType.OK)
    confirmations.append(ok.get_sensitive())
    field.set_text('alex');confirmations.append(ok.get_sensitive())
    field.set_text('sam');confirmations.append(ok.get_sensitive())
  finally:
   dialog.response(Gtk.ResponseType.CANCEL if field else Gtk.ResponseType.OK)
  return False
 with patch.object(backend,'launch_maintenance',return_value=lambda: 'Complete') as launch:
  GLib.idle_add(answer);remove.clicked()
  assert confirmations==[False,False,True]
  launch.assert_not_called()
  demo_users['sam']=Account('sam',4321,True)
  GLib.idle_add(answer);access.clicked();settle(.3)
  launch.assert_called_once_with('account','grant','sam','4321')
  assert access.get_label()=='Revoke access…'
  demo_users['sam']=Account('sam',4321,False)
  GLib.idle_add(answer);access.clicked();settle(.3)
  launch.assert_called_with('account','revoke','sam','4321')
  username.set_text('jules');assert add.get_sensitive()
  add.clicked();settle(.3)
  launch.assert_called_with('account','create','jules','new')
  assert not username.get_text()
  account_control('Password').clicked();settle(.3)
  launch.assert_called_with('password')
  demo_users['alex']=Account('alex',os.getuid(),False)
  next(w for w in walk_widgets(accounts_page) if isinstance(w,Gtk.Button) and w.get_label()=='Refresh accounts').clicked()
  settle(.3)
  assert not access.get_sensitive() and not remove.get_sensitive() and not username.get_sensitive()
print('PASS account selection, confirmation, role restrictions and password handoff',flush=True)
import idle_settings
page('Keyboard')
with patch.object(idle_settings, 'missing', return_value=['swayidle']) as missing:
 assert 'Idle & Lock' not in app.navigation
 idle_page = page('Power')
 def fields(title):
  return next(g['controls'] for g in app.visible_groups() if g['title']==title)
 suspend, delay = fields('Apply automatic sleep')
 assert not suspend.get_active() and not delay.get_sensitive()
 suspend.set_active(True);delay.set_value(15)
 assert delay.get_sensitive()
 app.undo_page()
 assert not suspend.get_active() and not delay.get_sensitive()
 with patch.object(backend, 'launch_maintenance', return_value=lambda: 'Installed') as launch, patch.object(idle_settings, 'save') as save:
  suspend.set_active(True);delay.set_value(15)
  app.apply_page();settle(.3)
  launch.assert_called_once_with('setup-idle')
  save.assert_called_once_with(dict(suspend_minutes=15))
 suspend.set_active(False)
 install = next(w for w in walk_widgets(idle_page) if isinstance(w, Gtk.Button) and w.get_label() == 'Install…')
 assert app.page_apply.get_sensitive()
 missing.return_value = []
 with patch.object(backend, 'launch_maintenance', return_value=lambda: 'Installed') as launch:
  install.clicked();settle(.3)
  launch.assert_called_once_with('setup-lock')
  assert ('W-l', 'erdos-lock') in backend.custom_keyboard(), app.status.get_text()
  with patch.object(backend, 'run') as reload_command:
   try: idle_settings.add_shortcut()
   except ValueError: pass
   else: raise AssertionError('duplicate shortcut added')
   reload_command.assert_not_called()
 assert not suspend.get_active()
 style, color, automatic, minutes, sleep = fields('Apply idle settings')
 assert not automatic.get_active() and not sleep.get_active() and not minutes.get_sensitive()
 style.set_active_id('solid')
 assert color.get_sensitive()
 automatic.set_active(True)
 assert minutes.get_sensitive()
 app.undo_page()
 assert not color.get_sensitive() and not minutes.get_sensitive() and suspend.get_active()
 with patch.object(idle_settings, 'save') as save:
  style.set_active_id('blur');automatic.set_active(True);minutes.set_value(5);sleep.set_active(True)
  app.apply_page();settle(.3)
  save.assert_called_once_with(dict(style='blur', color='202326', automatic=True, minutes=5, sleep=True))
print('PASS Power sleep timer, optional Super+L setup, lock appearance and idle controls', flush=True)
names=[app.stack.child_get_property(child,'name') for child in app.stack.get_children()]
for name in names:
 box=page(name)
 if name=='Bluetooth':
  import bluetooth_settings as bt
  obj=app.bluetooth_page
  obj.objects={'/adapter':{bt.ADAPTER:{'Alias':'Laptop Bluetooth','Powered':True}},'/adapter/headphones':{bt.DEVICE:{'Adapter':'/adapter','Alias':'Headphones','Address':'00:11:22:33:44:55','Connected':True,'Paired':True,'Trusted':True}}};obj.agent_ready=True;obj.render()
  obj.objects['/adapter/keyboard'] = {bt.DEVICE: {'Adapter':'/adapter', 'Alias':'Keyboard'}}
  obj.render()
  obj.devices.set_active_id('/adapter/keyboard')
  obj.render()
  assert obj.devices.get_active_id() == '/adapter/keyboard', 'refresh must preserve the device chosen for an action'
 labels=[w.get_text() for w in walk_widgets(box) if isinstance(w,Gtk.Label)]
 failures=[text for text in labels if text.startswith('Could not load this section:')]
 assert not failures,(name,failures)
 apply_buttons=[w for w in walk_widgets(app.window) if isinstance(w,Gtk.Button) and w.get_label() in ('Apply','Save') and w.get_mapped()]
 assert not apply_buttons,(name,'show Apply only when there are unsaved edits')

print('PASS all',len(names),'tabs render with explicit device fixtures',flush=True)
gesture_page = page('Gestures')
swipe = next(w for w in walk_widgets(gesture_page) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name() == '4-finger swipe up')
assert swipe.get_active_id() == personal_swipe
distance = next(w for w in walk_widgets(gesture_page) if isinstance(w,Gtk.Scale))
distance.set_value(distance.get_value() + 10)
app.page_apply.clicked(); settle(.4)
assert backend.gestures().get('bindings','4_up') == personal_swipe
print('PASS personal swipe command stays selected across a distance change',flush=True)
personal = page('Personal')
next(w for w in walk_widgets(personal) if isinstance(w, Gtk.Button) and w.get_label() == 'Dock controls').clicked()
settle(.4)
assert (root/'dock-opened').exists()
startup = page('Startup Applications')
enabled = next(w for w in walk_widgets(startup) if isinstance(w, Gtk.Switch) and w.get_accessible().get_name() == 'Desktop widget')
enabled.set_active(False)
app.page_apply.clicked(); settle(.4)
backend.start_personal_apps(); settle(.4)
assert not (root/'widget-started').exists()
assert '# my widget' in widget.read_text()
enabled.set_active(True)
app.page_apply.clicked(); settle(.4)
backend.start_personal_apps(); settle(.4)
assert (root/'widget-started').exists()
box=page('Power')
assert any(w.get_text()=='93% of original capacity' for w in walk_widgets(box) if isinstance(w,Gtk.Label))
box=page('Power')
def test_input_dialogs():
    def check_buttons(dialog):
        assert dialog.get_widget_for_response(Gtk.ResponseType.CANCEL).get_label() == 'Cancel'
        button = dialog.get_widget_for_response(Gtk.ResponseType.OK)
        if dialog.get_property('text') == 'Edit shortcut':
            assert button.get_label() == 'Save' and dialog.get_default_widget() == button
            entry = next(w for w in walk_widgets(dialog) if isinstance(w, Gtk.Entry))
            assert entry.get_activates_default()
            entry.set_text('Super + E')
            return Gtk.ResponseType.OK
        assert button.get_label() == 'Connect'
        return Gtk.ResponseType.CANCEL

    commit = Mock()
    wifi = object.__new__(network_settings.Network)
    wifi.app, wifi.operation = app, Mock()
    with patch.object(Gtk.MessageDialog, 'run', check_buttons):
        app.edit_fields('Edit shortcut', [('Shortcut', 'Super + I')], commit)
        wifi.enterprise_wifi()
    commit.assert_called_once_with(['Super + E'])
    wifi.operation.assert_not_called()


test_input_dialogs()
print('PASS shortcut editing and enterprise Wi-Fi cancellation')
def refuse_close():
 def answer():
  dialog=next(w for w in Gtk.Window.list_toplevels() if isinstance(w,Gtk.MessageDialog) and w.get_property('text')=='Close Settings?')
  dialog.response(Gtk.ResponseType.CANCEL);return False
 GLib.idle_add(answer)
 assert app.close_requested(), 'unsaved edits must ask before closing'
lid_fields=[next(w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()==label) for label in ('On battery','Plugged in','Docked or using another screen')]
lid_fields[0].set_active_id('ignore');assert app.page_apply.get_sensitive();refuse_close()
app.page_undo.clicked();assert lid_fields[0].get_active_id()=='default'
for widget,value in zip(lid_fields,('ignore','suspend','default')): widget.set_active_id(value)
def lid_job(action,*values):
 assert action=='lid'
 def job():
  power_settings.save_lid(values);return 'Lid behavior saved. Restart required.'
 return job
with patch.object(backend,'launch_maintenance',side_effect=lid_job) as launch:
 app.page_apply.clicked();settle(.4)
 launch.assert_called_once_with('lid','ignore','suspend','default')
assert power_settings.lid_values()==('ignore','suspend','default')
assert not app.page_apply.get_sensitive()
assert 'Restart required' in app.status.get_text()
assert not any(isinstance(w,Gtk.Button) and w.get_label()=='Hibernate now' for w in walk_widgets(box))
print('PASS lid edits support close protection, Undo and verified-save refresh; Hibernate stays hidden',flush=True)
charge=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Limit charging to 80% — BAT0')
charge.set_active(True);refuse_close();app.page_undo.clicked();assert not charge.get_active()
charge.set_active(True)
def failed_job(*_):
 def job(): raise RuntimeError('Authentication cancelled')
 return job
with patch.object(backend,'launch_maintenance',side_effect=failed_job):
 app.page_apply.clicked();settle(.3)
assert charge.get_active() and app.page_apply.get_sensitive()
assert 'cancelled' in app.status.get_text()
def charge_job(action,*values):
 assert action=='charge-limit'
 def job(): return power_settings.set_charge_limit(*values)
 return job
with patch.object(backend,'launch_maintenance',side_effect=charge_job) as launch:
 app.page_apply.clicked();settle(.4)
 launch.assert_called_once_with('charge-limit','BAT0','on')
assert power_settings.charge_batteries()[0]['current']==80
assert not app.page_apply.get_sensitive()
assert any(isinstance(w,Gtk.Label) and w.get_text()=='Current hardware limit: 80%.' for w in walk_widgets(box))
print('PASS charge edits retain pending state on cancellation, then refresh saved preference and actual limit after success',flush=True)
box=page('Displays')
assert any(w.get_text()=='Test monitor' for w in walk_widgets(box) if isinstance(w,Gtk.Label))
positions=[w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='Position']
references=[w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='Relative to']
scales=[w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='Scale']
rotations=[w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='Rotation']
positions[1].set_active_id('left');references[1].set_active_id('eDP-1')
button=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Button) and w.get_label()=='Test display changes')
with patch.object(app,'test_resolution') as test:
 button.clicked();target=test.call_args.args[0]['HDMI-A-1']
 assert (target['x'],target['y'])==(-1920,0)
 scales[1].set_active_id('1.5');rotations[1].set_active_id('90')
 button.clicked();target=test.call_args.args[0]['HDMI-A-1']
 assert (target['x'],target['y'])==(-720,0)
 positions[0].set_active_id('right');references[0].set_active_id('HDMI-A-1')
 test.reset_mock();button.clicked();test.assert_not_called()
 assert 'loop' in app.status.get_text()
positions[0].set_active_id('custom');positions[1].set_active_id('custom')
automatic=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Automatically arrange new screens')
automatic.set_active(False);app.page_apply.clicked();settle(.4)
assert not backend.preferences()['automatic_displays']
print('PASS manual screen placement sends scaled/rotated geometry to the timed trial, rejects loops and saves disabled automatic arrangement',flush=True)

# Real edits use only the disposable user configuration.
box=page('Keyboard')
combos=[w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox)]
main=next(w for w in combos if w.get_accessible().get_name()=='Main layout')
main.set_active_id('fr')
apply=next(g for g in app.groups if main in g['controls'])
assert app.page_apply.get_sensitive();app.page_apply.clicked();settle(.5)
assert backend.keyboard_layout()[0]=='fr,gb'
main.set_active_id('us');app.page_undo.clicked();assert main.get_active_id()=='fr'
print('PASS named keyboard layouts apply and Undo restores the saved choice',flush=True)
# One Apply must preserve shortcuts while applying unrelated Keyboard edits.
repeat=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Scale) and w.get_accessible().get_name()=='Repeat speed')
assert len([w for w in walk_widgets(box) if isinstance(w,Gtk.TreeView)])==1,'shortcut lists must be unified'
shortcuts=next(w for w in walk_widgets(box) if isinstance(w,Gtk.TreeView))
rows=shortcuts.get_model();rows.set_value(rows.get_iter_first(),0,'W-C-A-F12')
rows.append(('W-C-A-F11','/bin/true',-1));repeat.set_value(31)
app.page_apply.clicked();settle(.6)
assert backend.keyboard()[0][0]=='W-C-A-F12',app.status.get_text()
assert backend.custom_keyboard()[-1]==('W-C-A-F11','/bin/true')
assert backend.keyboard_behavior()[0]==31
assert not app.page_apply.get_sensitive(),app.status.get_text()
rows.set_value(rows.get_iter_first(),0,'W-C-A-F10');app.page_apply.clicked();settle(.5)
assert backend.keyboard()[0][0]=='W-C-A-F10',app.status.get_text()
print('PASS one Apply saves built-in/custom shortcuts and typing controls, including subsequent edits',flush=True)
# Fail the second real Appearance save after the first succeeds.
box=page('Appearance')
dark=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Dark style')
color=next(w for w in walk_widgets(box) if isinstance(w,Gtk.ColorButton) and w.get_accessible().get_name()=='Desktop color')
dark.set_active(not dark.get_active());rgba=Gdk.RGBA();rgba.parse('#123456');color.set_rgba(rgba)
with patch.object(backend,'set_background',side_effect=RuntimeError('test background failure')):
 app.page_apply.clicked();settle(.6)
assert 'Some changes were applied' in app.status.get_text(),app.status.get_text()
assert app.page_apply.get_sensitive(),'failed changes must remain pending'
saved_dark=dark.get_active();app.page_undo.clicked()
assert dark.get_active()==saved_dark
assert color.get_rgba().to_string()!=rgba.to_string()
print('PASS partial failure identifies applied changes and keeps failed edits pending for retry/Undo',flush=True)
box=page('Startup Applications')
picker=next(w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='App to start')
buttons={w.get_label():w for w in walk_widgets(box) if isinstance(w,Gtk.Button)}
picker.set_active_id('audit-start.desktop');buttons['Add app'].clicked()
editor=next(w for w in walk_widgets(box) if isinstance(w,Gtk.TextView));buf=editor.get_buffer()
assert 'erdos-settings --launch-app audit-start.desktop &' in buf.get_text(buf.get_start_iter(),buf.get_end_iter(),False)
save=next(g for g in app.groups if editor in g['controls']);assert app.page_apply.get_sensitive();app.page_apply.clicked();settle(.4)
assert 'audit-start.desktop' in backend.startup_file()
assert '. /usr/share/erdos/session-start' in backend.startup_file()
print('PASS startup picker saves desktop entry and preserves existing session commands',flush=True)
subprocess.run([sys.executable,str(ROOT/'config/includes.chroot/usr/bin/erdos-settings'),'--launch-app','audit-start.desktop'],check=True)
for _ in range(100):
 if (root/'startup-launched').exists(): break
 time.sleep(.01)
assert (root/'startup-launched').exists(),'desktop-entry launch command did not run'
print('PASS saved startup launcher executes the selected desktop entry',flush=True)
# Real Applications pipe-menu output must preserve the desktop icon and launch ID.
menu=ET.fromstring(subprocess.check_output([sys.executable,str(ROOT/'config/includes.chroot/usr/bin/erdos-applications')],text=True))
item=next(node for node in menu.iter('item') if node.get('label')=='Test startup app')
assert item.get('icon')=='application-x-executable'
(root/'startup-launched').unlink()
subprocess.run(shlex.split(item.findtext('action/command')),check=True)
for _ in range(100):
 if (root/'startup-launched').exists(): break
 time.sleep(.01)
assert (root/'startup-launched').exists()
# Decode menu artwork from the installed theme or staged assets.
theme=Gtk.IconTheme.new();theme.set_custom_theme('Adwaita')
rendered=ET.fromstring(subprocess.check_output([sys.executable,str(ROOT/'config/includes.chroot/usr/bin/erdos-menu')],text=True))
labels=[node.get('label',node.tag) for node in rendered]
assert labels[labels.index('Text Editor')+1:labels.index('Text Editor')+4]==['Settings','separator','Applications']
assert any(re.fullmatch(r'\d{1,2}:\d{2} [AP]M  ·  \d{2}/\d{2}/\d{2}', label) for label in labels)
for nodes in (rendered.iter(),menu.iter()):
 for node in nodes:
  icon=node.get('icon')
  if not icon: continue
  path=Path(icon)
  if path.is_absolute():
   if icon.startswith('/usr/share/erdos/'): path=ROOT/'config/includes.chroot'/icon.lstrip('/')
   assert GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path),16,16,True) is not None,icon
  else:
   assert theme.load_icon(icon,16,0) is not None,icon
print('PASS Applications icons retain working launch commands and root-menu artwork decodes at 16px',flush=True)
# Alternate and minimum windows must keep navigation and controls accessible.
app.window.resize(760,600);settle(.4)
box=page('Touchpad');assert app.window.get_size()[0] <= 760
tap=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Tap to click')
saved_tap=tap.get_active()
tap.get_ancestor(Gtk.ListBoxRow).activate();settle(.4)
assert tap.get_active()!=saved_tap and app.page_apply.get_mapped()
page('Keyboard');assert not app.page_apply.get_mapped()
page('Touchpad');assert app.page_apply.get_mapped()
app.page_undo.clicked()
assert tap.get_active()==saved_tap and not app.page_apply.get_mapped()
print('PASS narrow window retains navigation and page actions',flush=True)

# Friendly display names must still send exact locale identifiers to setup.
box=page('Language & Region')
language=next(w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='Language')
region=next(w for w in walk_widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='Region')
assert language.get_child().get_text()=='English (international)'
language.set_active_id('fr_FR.UTF-8');region.set_active_id('en_US.UTF-8')
assert 'UTF' not in language.get_child().get_text()
refuse_close();app.page_undo.clicked()
assert language.get_child().get_text()=='English (international)'
language.set_active_id('fr_FR.UTF-8')
def language_job(action,*values):
 assert action=='language'
 def job():
  language_state[:]=values;return 'Language and region saved. Sign out and back in.'
 return job
with patch.object(backend,'launch_maintenance',side_effect=language_job) as launch:
 app.page_apply.clicked();settle(.4)
 launch.assert_called_once_with('language','fr_FR.UTF-8','en_US.UTF-8')
assert not app.page_apply.get_sensitive()
assert language.get_child().get_text()==language_settings.catalog()['fr_FR.UTF-8']
assert 'Sign out' in app.status.get_text()
with patch.object(backend,'launch_maintenance') as launch:
 language.get_child().set_text('not a language');app.page_apply.clicked();settle(.2)
 launch.assert_not_called()
 assert 'Choose a language and a region' in app.status.get_text()
app.page_undo.clicked()
print('PASS language text edits support close protection, Undo, confirmed-save refresh and invalid-input rejection',flush=True)

# Exercise the real modal app picker through the menu and shortcut entry points.
def choose_app(title, shortcut=None, custom=None):
 def fill():
  dialog=next(w for w in Gtk.Window.list_toplevels() if isinstance(w,Gtk.Dialog) and w.get_title()==title)
  widgets=list(walk_widgets(dialog))
  picker=next(w for w in widgets if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='App')
  picker.set_active_id('custom' if custom else 'audit-start.desktop')
  if shortcut is not None:
   next(w for w in widgets if isinstance(w,Gtk.Entry) and w.get_accessible().get_name()=='Shortcut').set_text(shortcut)
  if custom:
   next(w for w in widgets if isinstance(w,Gtk.Entry) and w.get_accessible().get_name()=='Command').set_text(custom)
  dialog.response(Gtk.ResponseType.OK)
  return False
 GLib.idle_add(fill)
box=page('Keyboard')
choose_app('Add shortcut','Super + Ctrl + Alt + F9')
next(w for w in walk_widgets(box) if isinstance(w,Gtk.Button) and w.get_label()=='Add shortcut').clicked()
app.page_apply.clicked();settle(.5)
assert ('W-C-A-F9','erdos-settings --launch-app audit-start.desktop') in backend.custom_keyboard(),app.status.get_text()
box=page('Menu')
choose_app('Add menu app')
next(w for w in walk_widgets(box) if isinstance(w,Gtk.Button) and w.get_label()=='Add app').clicked()
app.page_apply.clicked();settle(.5)
assert any(row[0]=='Test startup app' and row[1]=='erdos-settings --launch-app audit-start.desktop' and ET.fromstring(row[3]).get('icon')=='application-x-executable' for row in backend.menu_entries()[1])
choose_app('Add menu app',custom='/bin/true')
next(w for w in walk_widgets(box) if isinstance(w,Gtk.Button) and w.get_label()=='Add app').clicked()
app.page_apply.clicked();settle(.5)
assert any(row[1]=='/bin/true' for row in backend.menu_entries()[1])
print('PASS menu and shortcut app pickers save working desktop-entry launch commands; custom commands remain available',flush=True)
box=page('Workspaces')
dynamic=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Create workspaces automatically')
count=next(w for w in walk_widgets(box) if isinstance(w,Gtk.SpinButton))
session_file = home/'.config/erdos/session.ini'
session_file.parent.mkdir(exist_ok=True)
session_file.write_text('# my session\n[session]\nsuper_overview=false\n[widget]\nplacement=right\n')
dynamic.set_active(False);count.set_value(4);app.page_apply.clicked();settle(.4)
assert backend.preferences()['workspace_count']==4 and not backend.preferences()['dynamic_workspaces']
assert not backend.preferences()['super_overview']
assert '# my session' in session_file.read_text() and 'placement=right' in session_file.read_text()
box=page('Keyboard')
enabled=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Repeat held keys')
# A shortcut edited outside the open page must also survive applying typing settings.
rc = home / '.config/labwc/rc.xml'
edited = ET.parse(rc)
edited.find('keyboard/keybind').set('key', 'W-C-A-F7')
edited.write(rc, encoding='utf-8')
enabled.set_active(False);app.page_apply.clicked();settle(.4)
assert backend.keyboard_behavior()[0]==0
rows = next(w for w in walk_widgets(box) if isinstance(w, Gtk.TreeView)).get_model()
rows.append(('W-C-A-F6', 'husk', -1))
app.page_apply.clicked();settle(.6)
assert ET.parse(rc).find('keyboard/keybind').get('key') == 'W-C-A-F7', app.status.get_text()
assert 'changed outside' in app.status.get_text(), app.status.get_text()
assert ('W-C-A-F6', 'husk') not in backend.custom_keyboard()
app.page_undo.clicked()
print('PASS applying typing changes keeps the shortcut editor conflict check active', flush=True)
print('PASS Workspaces page saves preferences and Repeat held keys disables repeat without numeric knowledge',flush=True)
box=page('Appearance')
theme=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Use theme colors')
theme.set_active(False);app.page_apply.clicked();settle(.4)
menu_color,app_color,linked=backend.accents();assert menu_color and app_color==menu_color and linked
theme.set_active(True);app.page_apply.clicked();settle(.4)
assert backend.accents()[:2]==(None,None)
print('PASS theme colors restore defaults and custom color follows the menu in supported apps',flush=True)
box=page('Date & Time');settle(.3)
auto=next(w for w in walk_widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Automatic time')
assert auto.get_sensitive() and auto.get_active()
auto.set_active(False);app.page_apply.clicked();settle(.5)
assert time_state['NTP']=='no'
assert any(w.get_text()=='Automatic time is off.' for w in walk_widgets(box) if isinstance(w,Gtk.Label))
auto.set_active(True);app.page_apply.clicked();settle(.5)
assert time_state['NTP']=='yes'
print('PASS automatic time switch updates the requested state and refreshes status after Apply',flush=True)

app.window.destroy();settle(.1)

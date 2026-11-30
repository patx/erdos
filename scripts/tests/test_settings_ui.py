#!/usr/bin/env python3
"""GTK interaction contracts with disposable config and explicit hardware fixtures."""
import os,sys,shutil,time,json,subprocess,importlib.util,importlib.machinery
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
root=Path(os.environ['ERDOS_TEST_DIR'])/'settings-ui';root.mkdir(exist_ok=True)
home=root/'home';home.mkdir(exist_ok=True)
shutil.copytree(str(ROOT/'config/includes.chroot/etc/skel'),home,dirs_exist_ok=True)
os.environ.update(HOME=str(home),XDG_CONFIG_HOME=str(home/'.config'),XDG_DATA_HOME=str(home/'.local/share'),GSETTINGS_BACKEND='memory',NO_AT_BRIDGE='1')
sys.dont_write_bytecode=True
lib=str(ROOT/'config/includes.chroot/usr/lib/erdos');sys.path.insert(0,lib)
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,Gio,GLib
import settings as backend,network_settings,display_settings
Gtk.init([])
# Explicit device fixtures: UI behavior is tested without touching host devices.
network_settings.snapshot=lambda: dict(radio=True,wifi=[['wlan0','wifi','connected','Home Wi-Fi']],devices=[['wlan0','wifi','connected','Home Wi-Fi']],aps=[['*','aa:bb:cc:dd:ee:ff','Home Wi-Fi','85','WPA2'],['','aa:bb:cc:dd:ee:01','Guest','65','WPA2']],profiles=[['one','Home Wi-Fi','wifi','yes']],connections=[['one','Home Wi-Fi','wifi','yes']],internet='full')
outputs=[dict(name='eDP-1',primary=True,modes=['1366x768@60Hz','1280x720@60Hz'],mode='1366x768@60Hz',preferred='1366x768@60Hz',scale=1.0,x=0,y=0,transform='normal'),dict(name='HDMI-A-1',primary=False,modes=['1920x1080@60Hz'],mode='1920x1080@60Hz',preferred='1920x1080@60Hz',scale=1.0,x=1366,y=0,transform='normal')]
backend.audio_choices=lambda: ({'Audio/Sink':{'speakers':('Laptop speakers','10',None),'headphones':('Headphones','11',None)},'Audio/Source':{'mic':('Built-in microphone','12',None)}},{'Audio/Sink':'speakers','Audio/Source':'mic'})
backend.resolve_audio_node=lambda name: {'speakers':'10','headphones':'11','mic':'12'}[name]
backend.power_info=lambda: ([dict(name='Battery',status='Charging',capacity='76',health='93',cycles='182')],True)
backend.system_information=lambda: 'ErdOS 1.0.0-rc.1\nDebian 13\nSession: Wayland\nlabwc 0.9.7'
def run(*args,**kwargs):
 if args[:2]==('wlr-randr','--json'): return json.dumps([dict(name=o['name'],enabled=True,modes=[dict(width=int(m.split('x')[0]),height=int(m.split('x')[1].split('@')[0]),refresh=60000,current=m==o['mode'],preferred=m==o['preferred']) for m in o['modes']],scale=o['scale'],position=dict(x=o['x'],y=o['y']),transform='normal') for o in outputs])
 if args[:2]==('wpctl','get-volume'): return 'Volume: 0.50'
 if args[:2]==('timedatectl','list-timezones'): return 'America/New_York\nEurope/London\nEurope/Paris'
 if args and args[0]=='timedatectl': return 'America/New_York' if '--value' in args else 'NTP=yes\nNTPSynchronized=yes'
 if args[:2]==('bash','-n'):
  import subprocess
  return subprocess.run(args,input=kwargs.get('input'),text=True,check=True,capture_output=True).stdout
 return ''
backend.run=run
data=home/'.local/share/applications';data.mkdir(parents=True,exist_ok=True)
(data/'audit-start.desktop').write_text('[Desktop Entry]\nType=Application\nName=Test startup app\nExec=/usr/bin/touch "' + str(root/'startup-launched') + '"\nIcon=application-x-executable\n')
(home/'.config/erdos').mkdir(exist_ok=True)
shutil.copy(str(ROOT/'config/includes.chroot/etc/erdos/gestures.conf'), home/'.config/erdos/gestures.conf')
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
def page(name):
 app.stack.set_visible_child_name(name);settle(.3)
 child=app.stack.get_visible_child();return child.get_child().get_child()
settle(2)
assert not hasattr(app, 'bluetooth_page'), 'Bluetooth must not start before its page is opened'
assert len(app.page_builders)==len(app.stack.get_children())-1, 'unopened settings must remain uninitialized'
print('PASS unopened pages do not create controls or start Bluetooth queries',flush=True)
names=[app.stack.child_get_property(child,'name') for child in app.stack.get_children()]
for name in names:
 box=page(name)
 if name=='Bluetooth':
  import bluetooth_settings as bt
  obj=app.bluetooth_page
  obj.objects={'/adapter':{bt.ADAPTER:{'Alias':'Laptop Bluetooth','Powered':True}},'/adapter/headphones':{bt.DEVICE:{'Adapter':'/adapter','Alias':'Headphones','Address':'00:11:22:33:44:55','Connected':True,'Paired':True,'Trusted':True}}};obj.agent_ready=True;obj.render()
 labels=[w.get_text() for w in app.widgets(box) if isinstance(w,Gtk.Label)]
 failures=[text for text in labels if text.startswith('Could not load this section:')]
 assert not failures,(name,failures)
 apply_buttons=[w for w in app.widgets(app.window) if isinstance(w,Gtk.Button) and w.get_label() in ('Apply','Save') and w.get_mapped()]
 assert len(apply_buttons)==int(bool(app.visible_groups())),(name,'multiple page actions')

print('PASS all',len(names),'tabs render with explicit device fixtures',flush=True)
# Real edits use only the disposable user configuration.
box=page('Keyboard')
combos=[w for w in app.widgets(box) if isinstance(w,Gtk.ComboBox)]
main=next(w for w in combos if w.get_accessible().get_name()=='Main layout')
main.set_active_id('fr')
apply=next(g for g in app.groups if main in g['controls'])
assert app.page_apply.get_sensitive();app.page_apply.clicked();settle(.5)
assert backend.keyboard_layout()[0]=='fr,gb'
main.set_active_id('us');app.page_undo.clicked();assert main.get_active_id()=='fr'
print('PASS named keyboard layouts apply and Undo restores the saved choice',flush=True)
# One Apply must preserve shortcuts while applying unrelated Keyboard edits.
repeat=next(w for w in app.widgets(box) if isinstance(w,Gtk.SpinButton) and w.get_accessible().get_name()=='Repeat speed (keys per second)')
assert len([w for w in app.widgets(box) if isinstance(w,Gtk.TreeView)])==1,'shortcut lists must be unified'
shortcuts=next(w for w in app.widgets(box) if isinstance(w,Gtk.TreeView))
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
dark=next(w for w in app.widgets(box) if isinstance(w,Gtk.Switch) and w.get_accessible().get_name()=='Dark style')
color=next(w for w in app.widgets(box) if isinstance(w,Gtk.ColorButton) and w.get_accessible().get_name()=='Desktop color')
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
picker=next(w for w in app.widgets(box) if isinstance(w,Gtk.ComboBox) and w.get_accessible().get_name()=='App to start')
buttons={w.get_label():w for w in app.widgets(box) if isinstance(w,Gtk.Button)}
picker.set_active_id('audit-start.desktop');buttons['Add app'].clicked()
editor=next(w for w in app.widgets(box) if isinstance(w,Gtk.TextView));buf=editor.get_buffer()
assert 'erdos-settings --launch-app audit-start.desktop &' in buf.get_text(buf.get_start_iter(),buf.get_end_iter(),False)
save=next(g for g in app.groups if editor in g['controls']);assert app.page_apply.get_sensitive();app.page_apply.clicked();settle(.4)
assert 'audit-start.desktop' in backend.startup_file()
assert 'erdos-polkit-agent &' in backend.startup_file()
print('PASS startup picker saves desktop entry and preserves existing session commands',flush=True)
subprocess.run([sys.executable,str(ROOT/'config/includes.chroot/usr/bin/erdos-settings'),'--launch-app','audit-start.desktop'],check=True)
for _ in range(100):
 if (root/'startup-launched').exists(): break
 time.sleep(.01)
assert (root/'startup-launched').exists(),'desktop-entry launch command did not run'
print('PASS saved startup launcher executes the selected desktop entry',flush=True)
# Alternate and minimum windows must keep navigation and controls accessible.
app.window.resize(760,600);settle(.4)
page('Touchpad');assert app.window.get_size()[0] <= 760
page('Keyboard');assert app.page_apply.get_visible()
print('PASS narrow window retains navigation and page actions',flush=True)

app.window.destroy();settle(.1)

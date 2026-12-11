# Customize your ErdOS 2 desktop

Start in your home directory. The desktop reads these files at login or on
reload. ErdOS packages install system defaults and leave your home files in
place during upgrades. Paths below use the standard XDG directories. If you
set XDG_CONFIG_HOME, use that directory in place of ~/.config.

| To change | Edit |
| --- | --- |
| Tiling, window rules, shortcuts, input, or titlebar layout | ~/.config/labwc/rc.xml |
| Borders, colors, menu appearance, or titlebar styling | ~/.config/labwc/themerc-override |
| GTK 3 app theme, icons, cursor, or fonts | ~/.config/gtk-3.0/settings.ini |
| Menu entries and submenus | ~/.config/labwc/menu.xml |
| Swipe bindings and thresholds | ~/.config/erdos/gestures.conf |
| Overview activation and workspace policy | ~/.config/erdos/session.ini |
| Startup panels, docks, widgets, or idle lockers | ~/.config/autostart/*.desktop |
| Additional session commands | ~/.config/labwc/autostart |
| Your own controls in Settings | ~/.config/erdos/settings.d/*.desktop |
| Personal commands used by shortcuts or menus | ~/.local/bin/ |

## Tile the active window into a wide column

In rc.xml, add the following region inside the top-level regions element.
Create that element under labwc_config if needed.

    <region name="wide-left" x="0%" y="0%" width="67%" height="100%" />

Choose an unused shortcut in the existing keyboard section. For Super + Ctrl + J:

    <keybind key="W-C-j"><action name="SnapToRegion" region="wide-left" /></keybind>

Run `labwc --reconfigure`, focus a window and try the shortcut. The default
edge and corner shortcuts can coexist with your regions. Undo by removing
the binding and region and reloading again.

## Change window borders

In themerc-override, set the properties you want to change. For example:

    border.width: 3
    window.active.border.color: #4f93c6
    window.inactive.border.color: #474747

Reload with `labwc --reconfigure`. Try a window with compositor decorations,
such as Sakura. An app drawing its own window frame may also need a GTK theme
change. Remove your override lines to follow the theme again.

## Map a swipe

Look in /etc/erdos/gestures.conf for the available bindings and default values.
Set just the keys you want to override in ~/.config/erdos/gestures.conf:

    [bindings]
    4_up=overview-show

Reload with `labwc --reconfigure`. Remove that key to inherit its system
default. Workspace controls such as super_overview and dynamic_workspaces live
under [session] in session.ini.

To open your editor with a four-finger upward swipe, set
`4_up=exec erdos-launch editor` under `[bindings]` and reload. After `exec`,
use an executable name followed by its arguments. Quote arguments containing
spaces. For a pipeline or several steps, put them in an executable script in
`~/.local/bin/` and use its name here. Settings shows the assigned command.

## Start a panel, dock, widget or locker

Try the program in a terminal first. Once you want it at login, create a file
such as ~/.config/autostart/panel.desktop. For a separately installed Waybar:

    [Desktop Entry]
    Type=Application
    Name=My panel
    Exec=waybar
    OnlyShowIn=labwc;

At the next login ErdOS starts it. Settings → Startup Applications shows its
switch. Turning it off keeps your command and configuration. For shell
pipelines, put the commands in an executable script in ~/.local/bin and use
the script name as Exec. Configure the panel or locker through its own files.

The default labwc/autostart sources /usr/share/erdos/session-start. Keep that
line for the standard session setup or edit your personal script to replace it.

## Add controls to Settings

Create ~/.config/erdos/settings.d/panel.desktop. Each entry opens a tool in
the Personal section of Settings. To edit Waybar's layout in Twig, substitute
the actual absolute path to your config file:

    [Desktop Entry]
    Type=Application
    Name=Edit my panel
    Exec=twig /home/yourname/.config/waybar/config.jsonc

Exec follows desktop-entry syntax. Use an absolute path for file arguments.
For custom switches or sliders, point Exec at your own executable, then close
and reopen Settings. Removing one entry removes that control.

For a different built-in Settings page or layout, copy `/usr/bin/erdos-settings`
to `~/.local/bin/erdos-settings`, keep it executable and edit the copy. Close
Settings and press Super + I to try it. Rename your copy to use the packaged
layout again.

## Customize desktop commands

To change how the stock launcher opens an app, start with a personal copy of
its default-app module.

    mkdir -p ~/.local/lib/erdos
    cp -i /usr/lib/erdos/default_apps.py ~/.local/lib/erdos/

Edit `launch()` in your copy, then try `erdos-launch editor`. The packaged
launcher reads your module on its next invocation. The same directory works
for modules used by Settings, the Applications menu, the wallpaper service
and the display command. Other modules continue to come from the package.
Rename the personal module to inherit updates to it again. Personal copies
keep the version you edited and may need changes if an interface changes.

You can copy `erdos-launch`, `erdos-applications` or `erdos-displays` to
`~/.local/bin/` the same way. For example, edit a personal copy of
`erdos-applications` to regroup the Applications menu. If your existing
`~/.config/labwc/menu.xml` specifies `execute="/usr/bin/erdos-applications"`,
change it to `execute="erdos-applications"` and run `labwc --reconfigure`.
To replace a category icon, put a PNG with the same filename as the one in
`/usr/share/erdos/menu-icons/` under `~/.local/share/erdos/menu-icons/`.
If you set `XDG_DATA_HOME`, use its `erdos/menu-icons/` directory.

To change how the wallpaper is drawn, put your executable at
`~/.local/bin/erdos-background` and run
`systemctl --user restart erdos-background.service`. Rename your executable
and restart the service to use the system command again.

If your panel or another program draws the wallpaper, run
`systemctl --user mask --now erdos-background.service`. Your display layout
and startup apps still load at login. To restore the ErdOS wallpaper, run
`systemctl --user unmask erdos-background.service` and then
`systemctl --user start erdos-background.service`.

## Replace the compositor or login screen

The compiled window overview lives in the ErdOS labwc fork. For changes to
its rendering, use the source revisions in /usr/share/erdos/labwc-build.json
and /usr/share/erdos/provenance/. Test the built binary first. The default
console login runs labwc on PATH, so ~/.local/bin/labwc selects a personal
build for your account. Use a second console to rename it if it fails.

The login screen runs before your home session starts. Install a display
manager that supports Wayland sessions and choose `labwc` at login. The
compositor package supplies that session entry. Keep display manager settings
under `/etc` and check the service from a spare console before making it your
default login.

Inspect `dpkg -S /path/to/file` before editing a system file. Put personal
commands in ~/.local/bin and service overrides in systemd drop-ins. Use a
locally named configuration or dpkg-divert when an administrator deliberately
takes ownership of a package-supplied executable.

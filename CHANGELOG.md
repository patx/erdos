# ErdOS 2.1 (Frigate)

- Boot the amd64 USB with UEFI Secure Boot enabled using Debian’s signed shim, GRUB and kernels.
- The default menu has a divider below Settings. The Wi-Fi row shows the network name without a signal percentage.
- Manage local logins and administrator access in Settings. Existing Frigate systems receive Accounts through APT.
- The expanded guide covers installation, benchmarks, desktop customization and account management.

# ErdOS 2.0 (Frigate)

- Frigate introduces a new default wallpaper of a frigatebird over the ocean at sunset.
- Standard installations select firmware for detected hardware. Choose full firmware for portable installations.
- Open the desktop menu over Window Overview with Super+Space or a three-finger click. View Wi-Fi, volume and battery status from the menu.
- The new user guide covers installation, desktop controls, customizations and troubleshooting.
- The amd64 image uses Debian Forky and the ErdOS fork of labwc 0.20.3 with wlroots 0.20.2.
- Guided installs use ext4. Packaged firmware uses sparse files to save disk space on ext4, including after firmware updates.
- Save personal tiling regions, keybindings, window borders and menu entries under `~/.config/labwc/`. Set individual swipe bindings in `~/.config/erdos/gestures.conf`.
- Start a panel, dock, widget or locker from `~/.config/autostart/`. Add a personal Settings entry in `~/.config/erdos/settings.d/`. These files belong to your account across package updates.

[Desktop customization guide](config/includes.chroot/usr/share/erdos/customize.md)

# ErdOS 1.1 (Bison)

- Open Burrow 0.2.12 with **Super + E** to browse folders, removable drives and network shares. Administrator locations use the ErdOS authentication prompt.
- Press **Ctrl + H** in Burrow to show or hide hidden files and folders. Settings → Software checks for signed Burrow updates.
- The boot menus and console login display the ErdOS wordmark. Fastfetch uses the included ErdOS logo and configuration when installed.
- The default desktop wallpaper shows a bison on the prairie.

[Release notes and downloads](docs/releases/v1.1.0.md)

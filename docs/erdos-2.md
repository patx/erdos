# ErdOS 2 development

ErdOS 2 pairs Debian Forky with the ErdOS fork of labwc 0.20.3 and wlroots 0.20.2. Tap Super or swipe up with three fingers for the window overview. Swipe with four fingers to change workspaces. Firefox, Burrow, Sakura and Twig remain the default applications.

## Customize your desktop

Define tiling regions and shortcuts in `~/.config/labwc/rc.xml`, style window borders in `~/.config/labwc/themerc-override`, and override individual swipes in `~/.config/erdos/gestures.conf`. Panels, docks and widgets can start from `~/.config/autostart/`. Add a page launcher under `~/.config/erdos/settings.d/` to reach it from Settings.

These files belong to your account and survive package updates. For a personal version of Settings itself, copy its executable to `~/.local/bin/erdos-settings`. The guide is installed at `/usr/share/erdos/customize.md`. [Desktop customization guide](../config/includes.chroot/usr/share/erdos/customize.md)

## Test a local build

Guided partitioning uses ext4. To test compressed Btrfs, select it for a new root partition in manual partitioning.

The stock kernel uses newer Intel Wi-Fi firmware on AX200, AX201 and AX210 adapters. If you install an older kernel that needs an omitted revision, add `path-include=/usr/lib/firmware/*iwlwifi-*.ucode` to `/etc/dpkg/dpkg.cfg.d/99-local-iwlwifi` and run `sudo apt install --reinstall firmware-iwlwifi`. This local rule also applies to future firmware updates.

The amd64 test ISO is 1,106,214,912 bytes. A fresh guided ext4 installation used 1.87 GiB across the root and EFI filesystems. The desktop used 306.7 MiB of idle RAM in a 2 GiB UEFI virtual machine with a 2D-only virtio display. [Footprint measurements](footprint.json)

Run `./scripts/build-in-docker.sh` to build the desktop packages and test ISO from this branch. Boot it with Secure Boot disabled and sign in as `user` with the password `live`. [Build instructions](building.md)

Forky is Debian's testing distribution. Security fixes reach testing through package migration and can take longer than on Debian stable. Bison uses Debian 13 stable. [Debian Forky release information](https://www.debian.org/releases/forky/)

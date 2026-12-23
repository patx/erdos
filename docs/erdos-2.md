# ErdOS 2 (Frigate)

Frigate stays on Debian 14 through its transition from testing to stable. The next major ErdOS release is planned for Debian 15. Use APT to update labwc, Settings, Husk, Burrow and Twig on an installed system.

ErdOS 2 pairs Debian Forky with the ErdOS fork of labwc 0.20.3 and wlroots 0.20.2. Tap Super or swipe up with three fingers for the window overview. Swipe with four fingers to change workspaces. Firefox, Burrow, Husk and Twig are the default applications in new builds.

## Customize your desktop

Define tiling regions and shortcuts in `~/.config/labwc/rc.xml`, style window borders in `~/.config/labwc/themerc-override`, and override individual swipes in `~/.config/erdos/gestures.conf`. Panels, docks and widgets can start from `~/.config/autostart/`. Add a page launcher under `~/.config/erdos/settings.d/` to reach it from Settings.

These files belong to your account and survive package updates. To change one desktop module, place your version in `~/.local/lib/erdos/`. The packaged desktop commands use it the next time they run. For a personal layout of Settings itself, copy its executable to `~/.local/bin/erdos-settings`. Find examples on an installed desktop in `/usr/share/erdos/customize.md`. [Desktop customization guide](../config/includes.chroot/usr/share/erdos/customize.md)

## Test a local build

Guided partitioning uses ext4. To test compressed Btrfs, select it for a new root partition in manual partitioning.

**Install ErdOS** starts with the offline image and removes unneeded firmware packages from the target. Connect Wi-Fi and Bluetooth adapters and docks before installing. The installer checks PCI and USB devices, keeps extra wireless firmware for ambiguous devices and SDIO, and retains both CPU microcode packages. The live session keeps all bundled firmware. Upgrades do not repeat this selection.

Choose **Install ErdOS (full firmware)** for portable disks, cloned installations or hardware that may be disconnected or disabled during setup. The equivalent installer boot option is `erdos.firmware=full` before `---`. To restore all bundled families later with a working network connection, run

```sh
sudo apt update
sudo apt install firmware-amd-graphics firmware-intel-graphics firmware-sof-signed firmware-iwlwifi firmware-atheros firmware-brcm80211 firmware-mediatek firmware-realtek
```

The stock kernel uses newer Intel Wi-Fi firmware on AX200, AX201 and AX210 adapters. If you install an older kernel that needs an omitted revision, add `path-include=/usr/lib/firmware/*iwlwifi-*.ucode` to `/etc/dpkg/dpkg.cfg.d/99-local-iwlwifi` and run `sudo apt install --reinstall firmware-iwlwifi`. This local rule also applies to future firmware updates.

For MediaTek MT7990, MT7992 or MT7996 radio test equipment that requires a `_wm_tm` firmware image, add `path-include=/usr/lib/firmware/mediatek/mt7996/*_wm_tm*.bin` to `/etc/dpkg/dpkg.cfg.d/99-local-radio` and run `sudo apt install --reinstall firmware-mediatek`. The stock Wi-Fi driver uses the regular WM images.

APT discards packages it downloads for routine installs and upgrades. Use `apt download PACKAGE` to keep a copy in your current directory. To keep all archives fetched by `apt-get`, put `APT::Keep-Downloaded-Packages "true";` in `/etc/apt/apt.conf.d/99-local-cache`.

New installs store persistent system and user logs in 2 MiB journal files. Read current and rotated files with `journalctl`. To choose another file size, set `SystemMaxFileSize=` in the `[Journal]` section of `/etc/systemd/journald.conf.d/90-local.conf` and restart `systemd-journald`.

The saved installer database keeps all answers and canonical choices for `debconf-get-selections --installer`. It retains translated prompts, choices and help in English and the selected installer languages. This only affects the archived installer log.

Identical copyright notices share space on fresh installations. On ext4, the desktop package also uses hard links for identical files within each of `intel-microcode` and `firmware-sof-signed`. Every packaged path remains available. To customize a linked file, replace it with a separate file instead of writing to the shared inode in place.

An offline UEFI installation with Secure Boot enabled in a 2 GiB VM booted from its own disk with the ISO removed. The image is 1,093,238,784 bytes. The ext4 root and EFI partitions used 1.39 GiB together. Median idle memory use was 305.7 MiB across five samples after a two-minute wait. Compared with Bison, the ISO saved 68.7 MiB, the installation saved 370.5 MiB and idle memory use fell by 36.1 MiB. This VM had no physical GPU or wireless adapter. Hardware that needs more firmware will use more space. [Footprint measurements](footprint.json)

Run `./scripts/build-in-docker.sh` to build the desktop packages and ISO from source. On compatible UEFI PCs, leave Secure Boot enabled and sign in as `user` with the password `live`. [Build instructions](building.md)

Forky is Debian's testing distribution. Security fixes reach testing through package migration and can take longer than on Debian stable. [Debian Forky release information](https://www.debian.org/releases/forky/)

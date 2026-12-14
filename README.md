# ErdOS 2 (Frigate)

ErdOS is a minimal Debian desktop for 64-bit Intel and AMD PCs. Log in at the console to start labwc on Wayland. Tap **Super** for the window overview or press **Super + Space** for the desktop menu. Firefox, Burrow, Sakura and Twig are included.

[Download the Frigate ISO](https://downloads.erd.sh/v2.1/erdos-amd64.iso) · [SHA-256 checksum](https://downloads.erd.sh/v2.1/erdos-amd64.iso.sha256) · [Release notes](https://github.com/patx/erdos/releases/tag/v2.1) · [User guide](https://erd.sh/guide/2/)

Frigate follows Debian 14 (Forky), currently in testing. When Forky becomes stable, keep your APT sources as they are. The desktop, Settings, Burrow and Twig receive updates through APT. The next major ErdOS release is planned for Debian 15. [Release schedule](https://erd.sh/guide/2/upgrades#release-schedule) · [Technical notes](docs/erdos-2.md)

## Try or install

1. Verify the ISO, then attach it to a VM or write it to a USB drive of 4 GB or larger.
2. Choose **Try ErdOS**. The 2.1 USB supports [UEFI Secure Boot](https://erd.sh/guide/2/media#secure-boot) on compatible PCs. The live login is **user** with password **live**. Live-session changes last until shutdown.
3. To install, back up your files and choose **Install ErdOS** from the boot menu. The installer works offline and asks you to confirm disk changes. The account you create gets sudo access.

Allow at least **2 CPU cores, 2 GiB RAM and 10 GiB disk**. For everyday browsing and upgrades, allow 4 GiB RAM and 20 GiB disk. [Footprint measurements](docs/footprint.json)

## Everyday use

| Shortcut | Action |
| --- | --- |
| Super + Enter | Open the terminal |
| Super + B / E / T | Open the browser, file manager or editor |
| Ctrl + H in Burrow | Show or hide hidden files and folders |
| Super + I | Open Settings |
| Super + Left / Right | Tile the focused window |
| Super + Tab | Switch windows on this workspace |

Settings manages displays, input, Wi-Fi, audio and power. Use **Settings → Software updates** or run `sudo apt update` followed by `sudo apt upgrade`. Log out and back in after a desktop update.

[ErdOS 2 guide source](guide/index.rst) · [Build instructions](docs/building.md) · [Contributing](CONTRIBUTING.md) · [Licenses](THIRD_PARTY.md)

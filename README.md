# ErdOS 1.1 (Bison)

ErdOS is a minimal Debian desktop for 64-bit Intel and AMD PCs. Log in at the console to start labwc on Wayland. Tap **Super** for the window overview or press **Super + Space** for the desktop menu. Firefox, Burrow, Sakura and Twig are included.

[Download the Bison 1.1 ISO](https://downloads.erd.sh/v1.1.0/erdos-amd64.iso) · [SHA-256 checksum](https://downloads.erd.sh/v1.1.0/erdos-amd64.iso.sha256) · [Release notes](https://github.com/patx/erdos/releases/tag/v1.1.0)

`erdos-2` is a development branch. Its goals are to keep desktop changes made by you or your preferred agent working across updates, and to reduce installed disk use and idle RAM on the default ext4 installation. Development builds use Debian Forky (testing). Bison uses Debian 13 stable. [ErdOS 2 development notes](docs/erdos-2.md) · [Debian Forky release information](https://www.debian.org/releases/forky/)

## Try or install

1. Verify the ISO, then attach it to a VM or write it to a USB drive of 4 GB or larger.
2. Disable Secure Boot and choose **Try ErdOS**. The live login is **user** with password **live**. Live-session changes last until shutdown.
3. To install, back up your files and choose **Install ErdOS** from the boot menu. The installer works offline and asks you to confirm disk changes. The account you create gets sudo access.

Allow at least **2 CPU cores, 2 GiB RAM and 10 GiB disk**. For everyday browsing and upgrades, allow 4 GiB RAM and 20 GiB disk. The offline test installation used **1.75 GiB on disk** and **342 MiB of RAM** at the idle desktop. [Measurement details](https://erd.sh/guide#footprint)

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

[ErdOS 2 guide source](guide/index.rst) · [Bison user guide](https://erd.sh/guide) · [Build instructions](docs/building.md) · [Contributing](CONTRIBUTING.md) · [Licenses](THIRD_PARTY.md)

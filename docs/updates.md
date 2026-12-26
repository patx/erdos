# Updating ErdOS

Frigate stays on Debian 14 (Forky). Keep the existing APT sources when
Forky becomes stable. Packages can change independently of the ISO.

| Component | APT package | Published by |
| --- | --- | --- |
| Settings and desktop defaults | `erdos-desktop` | ErdOS archive |
| Wayland compositor and bundled wlroots | `erdos-labwc` | ErdOS labwc fork on Gitman |
| File manager | `burrow` | Burrow on Gitman |
| Terminal | `husk` | Husk on Gitman |
| Text editor | `twig` | Twig on Gitman |

The ErdOS archive also supplies `erdos-archive-keyring`. Debian and Mozilla
supply updates to their packages.

## Package-managed installations

Open Settings → Software updates or run the following commands.

```sh
sudo apt update
sudo apt upgrade
```

On Frigate 2.0 and 2.1, run both commands a second time. The first upgrade
adds the signed Husk repository through `erdos-archive-keyring`. The next
update reads that repository so the desktop upgrade can install Husk.
If the system terminal is Sakura, the upgrade switches it to Husk once.
Sakura stays installed. Other system terminals and personal app selections
stay unchanged.

Review the proposed changes. Log out and back in after desktop/compositor
updates; the running session is not forcibly restarted. About shows the base
image separately from the installed desktop package, source revision, labwc,
wlroots and Twig. It also detects a running compositor whose bytes differ from
the installed version. Debian package changes do not rewrite your personal
menu, customized shortcuts, startup applications or machine-specific driver configuration.
At login, desktop 2.2.1 updates workspace shortcuts only when the keyboard
section matches the stock Frigate 2.2 configuration.

Desktop 2.2.3 opens normal application windows maximized. Dialogs keep their
own size. Press **Super+Down** to restore a window. Existing profiles get
the new default at login only if their labwc configuration still matches
the Frigate 2.2.1 defaults. To opt out, remove the `type="normal"` maximize
rule from `~/.config/labwc/rc.xml`, keep the `<windowRules/>` section even
if empty, and run `labwc --reconfigure`.

The repository is `https://downloads.erd.sh/apt/`, suite
`forky-erdos` for ErdOS 2 or `trixie-erdos` for Bison. Keep the suite matching the installed Debian base. Its deb822 source uses `Signed-By` with the dedicated
`/usr/share/keyrings/erdos-archive-keyring.asc`. Its key is not trusted globally.
APT preferences allow only the desktop and keyring packages from Origin `ErdOS`;
other packages from that origin have priority -1. No `trusted=yes`, signature
bypass or new background service is used.

Archive key fingerprint:

```text
6AF1 B019 608C A9CC A7EA 32E3 6AC6 5596 E9E4 F83D
```

## Upgrading from Bison to ErdOS 2

ErdOS-specific support for Bison has ended. Its APT sources stay on Debian 13. Moving to ErdOS 2 is a one-time upgrade to Debian Forky (testing). It keeps the installed filesystem and your personal desktop files. Back up your data and fully update Bison before starting.

For development testing on a disposable copy of a package-managed Bison installation, edit these entries in `/etc/apt/sources.list.d/` using `sudoedit`. Keep your archive keys and other sources as configured.

| File | Change |
| --- | --- |
| `erdos.sources` | In both `Suites` fields, replace `trixie` with `forky`, including in `trixie-updates` and `trixie-security`. |
| `erdos-updates.sources` | Set `Suites` to `forky-erdos`. |
| `erdos-labwc.sources` | Set `URIs` to `https://gitman.io/patx/labwc-erdos/raw/docs/downloads/forky/`. |

```sh
sudo apt-get --error-on=any update
apt-cache policy erdos-desktop erdos-labwc erdos-archive-keyring
```

Check that all three candidates are version 2 or newer and come from the Forky repositories. From a text console, run the upgrade and review the proposed package changes before confirming.

```sh
sudo apt --no-install-recommends full-upgrade
```

If APT asks about a configuration file you edited, review the diff and keep your changes. Reboot when the upgrade finishes. Future updates use Settings → Software or the usual APT commands.

## Desktop dependencies

The desktop depends on Twig, Burrow, Husk and erdos-labwc. Each has a signed Gitman
APT repository. The compositor archive is served from
`https://gitman.io/patx/labwc-erdos/raw/docs/downloads/forky/` on ErdOS 2. Bison uses the parent directory. The keyring package
configures all four repositories. After upgrading the keyring, refresh APT
and upgrade again to receive packages from newly configured sources.

When upgrading from the bundled Twig, install the new archive configuration
first, then refresh APT so it can discover the standalone editor:

```sh
sudo apt update
sudo apt install --only-upgrade erdos-archive-keyring
sudo apt update
sudo apt install erdos-desktop
```

Subsequent updates use the usual Settings or APT upgrade command.

## Husk

Frigate 2.2 installs Husk as the system terminal. The archive keyring
installs `husk.sources` and an APT preference for package `husk` from
Origin `Husk`. Check `apt policy husk` for
`https://gitman.io/patx/husk/raw/docs/downloads/`. The first version is
0.1.0. Keep the source enabled for later terminal updates.

To publish a new version, build the amd64 Debian package on Forky in the
[Husk repository](https://gitman.io/patx/husk). Run `index-release.sh`
with the package path and the archive signing home in `GNUPGHOME`.
Publish the signed index and package together. Verify that APT can fetch
the package before updating `packaging/husk.sha256` for new media.

## Burrow

Burrow 0.2.14 adds **Open** and **Open With…** for multiple selected files in
Grid and List View. Frigate 2.2 includes Burrow 0.2.15. Get updates through
Settings → Software updates or APT from the signed Gitman repository.
The `erdos-archive-keyring` package configures the source and limits it to
`burrow`. To install the file manager on an existing system after updating the
keyring, run:

```sh
sudo apt update
sudo apt install burrow pkexec
```

The source preferences select the Gitman file manager. They exclude the unrelated Debian Kafka monitoring package that shares its name.

In Settings → Default apps, choose **Burrow File Manager** for files and
apply. Super + E and the desktop menu then open Burrow for your account.

Burrow maintainers build the amd64 package in its own repository, run
`index-release.sh` with the package and dedicated signing home, then commit
and push the package and signed index to Gitman. The [Burrow project](https://harrisonerd.com/burrow)
also offers the package as a direct download.

## Maintainer build and publication

Versions live in `packaging/versions.json`. Increment `package_version` before
publishing different package bytes, including Settings-only changes. Use a version newer than the one already published. ErdOS 2 packages labwc 0.20.3 with wlroots 0.20.2. Build-only compiler/signing tools are not installed into the desktop.

```sh
./scripts/build-components-in-docker.sh
```

This builds the /usr-prefix compositor and exports verified `.deb` files, an
exact source snapshot and component provenance into ignored `dist/packages/`. To repackage Settings/defaults
without recompiling unchanged compositor source:

```sh
./scripts/build-components-in-docker.sh --reuse
```

The reusable compositor is checked against its binary digest, prefix and pinned
source hashes. The resulting desktop package records the actual current source
revision (marked dirty when applicable) and full public-source digest.

Create the signed archive with a dedicated private signing home outside Git:

```sh
python3 scripts/make-apt-repository.py \
  --gnupg-home "$HOME/.local/share/erdos/apt-signing" \
  --signing-key 6AF1B019608CA9CCA7EA32E36AC65596E9E4F83D
```

`dist/apt/` contains the desktop and keyring packages, a native corresponding-source
package with build instructions and vendored sources, Packages/Sources indexes,
SHA-256 by-hash indexes, Release/Release.gpg and InRelease. APT authenticates the
signed metadata, which authenticates index hashes and package/source hashes.
Source repositories can be enabled by adding `deb-src` to the source's Types.

For an update to a subset of the components, pass `--retain-deb` with the path
to each unchanged binary in the published pool. Keep its matching native source
files alongside it. The archive will continue to serve those exact bytes.

To publish a compositor build, run `scripts/index-labwc.sh` with the new
compositor .deb, its matching native .dsc from the signed archive, and the
fork checkout’s `docs/downloads` directory. The script writes the Forky index under `forky/` so Bison keeps its own package stream. Set `GNUPGHOME` to the dedicated
signing home. Commit and push that directory to Gitman.

Upload immutable pool/by-hash objects first, ordinary indexes next, then signed
release metadata with **InRelease last**. Never replace an existing package or
source object with different bytes. Keep old server-side pool/by-hash objects
so clients holding earlier metadata can finish downloading. Mutable indexes and
release metadata must not be served with an immutable cache policy.
`scripts/upload-apt-repository.py` implements this ordering for the temporary,
scoped upload endpoint used by maintainers. Its JSON acknowledgement must include
`ok: true` and the exact stored `sha256`, including for existing objects. This
prevents a stale endpoint deployment from acknowledging a different manifest.
It carries no embedded credentials.

Publish fresh signed metadata when the archive contents change. The four
repositories omit the optional `Valid-Until` field, so an idle repository
needs no scheduled re-signing. APT authenticates the metadata and package
hashes. An old signed index can remain acceptable if newer updates are withheld.

The dedicated key created for initial setup is filesystem-protected in the
0700 signing directory, initially without a passphrase for the unattended setup.
Back up its secret key and revocation certificate securely/offline, restrict
access, and add a passphrase with `gpg --homedir ... --edit-key ...` / `passwd`
when choosing the long-term signing arrangement. Neither belongs in Git,
Cloudflare, an ISO, a source archive, build containers or public artifacts.
The initial key expires in November 2028. Rotate before expiry by shipping a
keyring trusting both keys while metadata is still signed by the old valid key;
switch signing only after clients can receive the updated keyring. Do not change
a fingerprint in the bootstrap instructions without independent review.

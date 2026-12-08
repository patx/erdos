# Updating ErdOS 1.1 (Bison)

Bison uses the signed ErdOS archive for `erdos-desktop` and
`erdos-archive-keyring`. Debian and Mozilla supply updates to their packages.

## Package-managed installations

Use Settings → Software, or:

```sh
sudo apt update
sudo apt upgrade
```

Review the proposed changes. Log out and back in after desktop/compositor
updates; the running session is not forcibly restarted. About shows the base
image separately from the installed desktop package, source revision, labwc,
wlroots and Twig. It also detects a running compositor whose bytes differ from
the installed version. Debian package changes do not rewrite your personal
menu, shortcuts, startup applications or machine-specific driver configuration.

The repository is `https://downloads.erd.sh/apt/`, suite
`trixie-erdos`. Its deb822 source uses `Signed-By` with the dedicated
`/usr/share/keyrings/erdos-archive-keyring.asc`. Its key is not trusted globally.
APT preferences allow only the desktop and keyring packages from Origin `ErdOS`;
other packages from that origin have priority -1. No `trusted=yes`, signature
bypass or new background service is used.

Archive key fingerprint:

```text
6AF1 B019 608C A9CC A7EA 32E3 6AC6 5596 E9E4 F83D
```

## Twig and desktop dependencies

The desktop depends on Twig, Burrow and erdos-labwc. Each has a signed Gitman
APT repository. The compositor archive is served from
`https://gitman.io/patx/labwc-erdos/raw/docs/downloads/`. The keyring package
configures all three repositories. After upgrading the keyring, refresh APT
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

## Burrow

ErdOS includes Burrow 0.2.12. Settings → Software and the usual APT upgrade
command update the file manager from its signed Gitman repository. The
`erdos-archive-keyring` package configures the source and limits it to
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
and push the package and signed index to Gitman. Refresh the signed index
before its 30-day expiry. The [Burrow project](https://harrisonerd.com/burrow)
also offers the package as a direct download.

## Maintainer build and publication

Versions live in `packaging/versions.json`. Increment `package_version` before
publishing different package bytes, including Settings-only changes. Use a version newer than the one already published. The compositor version remains 0.9.7
and bundled wlroots remains 0.19.2 until deliberately updated in the maintenance
fork. Build-only compiler/signing tools are not installed into the desktop.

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
fork checkout’s `docs/downloads` directory. Set `GNUPGHOME` to the dedicated
signing home. Commit and push that directory to Gitman. Run the same command
with the published inputs to renew the 30-day signature.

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

Signed metadata expires after **30 days**. Refresh it before expiry even when
no packages change:

```sh
python3 scripts/make-apt-repository.py --refresh \
  --gnupg-home "$HOME/.local/share/erdos/apt-signing" \
  --signing-key 6AF1B019608CA9CCA7EA32E36AC65596E9E4F83D
```

This keeps package/source/index bytes unchanged and re-signs only release
metadata. Republish it in the same order. Never disable APT's expiry or signature
checks to hide an expired key, metadata or incorrect system clock.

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

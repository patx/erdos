# Prepare a GitHub release and Pages site

Repository: <https://github.com/patx/erdos>. Website:
<https://erd.sh/>. These instructions prepare artifacts locally;
the release-packaging script does not commit, tag, push, upload or publish.
The current release is [ErdOS 2.2 (Frigate)](https://github.com/patx/erdos/releases/tag/v2.2).
Ship component changes through [signed package updates](updates.md) until Debian 15.
The published ISO stays unchanged when Debian 14 becomes stable.
Both source remotes use `main`: GitHub at the URL above and Gitman at
<https://gitman.io/git/patx/erdos>.

## ErdOS 2 footprint targets

Compare each candidate with the last release on the same VM configuration.
The Bison ISO is 1,165,230,080 bytes. Its fresh offline installation used
1,877,258,240 bytes on disk and a median of 358,395,904 bytes of idle RAM.
Aim to reduce all three independently. Use the actual ISO file length and
sample the installed desktop with its default services, wallpaper, apps and
drivers. Record the candidate's bytes and the difference for each measure
before publishing. [Benchmark procedure](testing.md)

## Source repository

Commit source, documentation, licenses, branding and the pinned third-party sources.
Keep `work/`, `dist/`, `downloads/`, `validation/`, `release-tools/`, disk images,
logs and local credentials out of Git. Inspect `git status --short` and
`git status --ignored --short` before staging. Do not add ignored artifacts with
`git add -f`. The generated source ZIP uses an allowlist and excludes local test
fixtures and generated binaries.

The default branch is `main` on both remotes. Keep source changes synchronized
with GitHub (`origin`) and Gitman (`gitman`); pushing source does not create or
upload a release asset.

## Build, test and package

Build ErdOS 2 on Debian Forky amd64 as described in [building.md](https://erd.sh/building.md), then boot the ISO and
test an offline installation in a disposable VM. Keep the logs locally. The checkout tracks current development; choose a new
version and tag when preparing a release. Keep published version directories immutable.

The build retains only the latest local image at `dist/erdos-amd64.iso` and its
checksum. Temporary build/test state and older local ISO copies are cleaned
automatically. Release packaging below deliberately creates companion artifacts
for publication; a later successful build discards stale standard companions.
For a media refresh, pass a distinct public version with `--version`.
The installed base version in `/etc/erdos-release` stays independent of
the download label. For the 2.2 refresh, run the following after testing.

```sh
python3 scripts/prepare-release.py --version 2.2 --iso dist/erdos-amd64.iso
```

This verifies the ISO’s embedded installer policy and core-package retention,
extracts its package/version manifest, creates a source-only project ZIP, writes
checksums, and refreshes `docs/release.json` from the actual ISO. It requires
`xorriso`, `unsquashfs`, `mtools` and `sbsigntool` in addition to Python 3. It leaves
`published` false and clears the tag for the newly prepared image. Restore the
actual published tag and status only after its assets are available. Packaging
a future build must not be mistaken for publishing it.
The source ZIP requires compiling the compositor to build a new ISO. Signed [component updates](https://erd.sh/updates.md) deliver prebuilt custom components;
clients need no compiler.
Generated executables are not silently bundled into a source archive.

Review and upload these assets to the versioned **Cloudflare R2** download directory:

- `dist/erdos-amd64.iso`
- `dist/erdos-amd64.iso.sha256`
- `dist/erdos-amd64.packages`
- `dist/erdos-build-project.zip` and its `.sha256` sidecar
- `dist/SHA256SUMS`

## Cloudflare R2 downloads

The Standard-storage bucket is `erdos-releases`, served through
<https://downloads.erd.sh/> with a minimum TLS version of 1.2. Store the release objects
under `v2.2/`; the ISO URL is
<https://downloads.erd.sh/v2.2/erdos-amd64.iso>.
Cloudflare Pages serves the website at <https://erd.sh/>.
The zone rule named **Allow public ErdOS release downloads** skips Security Level and Browser
Integrity Check only for GET/HEAD requests to the exact release download
paths for published releases, plus the legacy updater files and the scoped
public APT archive.
Add each future version’s file paths to that rule before publishing its
links; keep other hosts, paths and methods outside the exception.

Use an S3-compatible multipart uploader for large files; Cloudflare documents
[rclone setup](https://developers.cloudflare.com/r2/examples/rclone/) and
[multipart uploads](https://developers.cloudflare.com/r2/objects/upload-objects/).
Scope its credentials to this bucket and keep them outside the repository.
Multipart transfer lets failed parts retry without restarting the whole ISO.
Upload all six prepared files into the same version directory. Keep released
version directories immutable; use a new version prefix for a replacement.

Download the completed ISO back and verify its SHA-256 against the local tested
image. Check the public ISO, checksum and source-archive URLs before changing
site links. No upload gateway or additional service is needed for downloads:
the custom domain serves objects directly from R2. Temporary upload access used
by maintainers must be removed after transfer and verification.

Create or update a **draft release** on GitHub with the direct R2 ISO and
checksum links. The five small companion files may also be attached there; the
large ISO does not need to be a GitHub asset. Verify the final release notes and
publish after the exact hosted image passes validation. Mark development candidates as prereleases and stable versions as releases.
No GitHub Actions build is required to host an already tested local image.

Include the source revision, build/test environment, ISO checksum, known
limitations, public live credentials, and disk-installation behavior in the
release notes. Retain matching source and license notices for distributed GPL
packages; Debian package manifests alone are not corresponding-source archives.
Source versions can be identified using Debian package metadata and downloaded
from the matching Debian archives with source repositories enabled.

After the R2 files are verified and the GitHub release is published, set the chosen tag and
`published: true` in `docs/release.json`. Its existing filenames and digest must
still match those assets. Set `download_base_url` to the matching version directory. Update the direct ISO and release-note links in `website/index.html` and `guide/live.rst`
along with their release text and metadata. Future builds use current Debian packages, so reusing a date does not
imply an identical ISO or checksum.

Checksums verify bytes, not publisher identity. If you add artifact signing,
document the public verification key and process separately.

To verify an ISO against the current source without writing release assets or
changing website metadata:

```sh
python3 scripts/prepare-release.py --verify-only --iso dist/erdos-amd64.iso
```

`build.sh` uses this same check before copying a new image to `dist/`.

## Publish the website

Cloudflare Pages serves <https://erd.sh/> and the [current guide](https://erd.sh/guide).
Keep the temporary redirects in `website/_redirects` pointing at the newest
version. Earlier manuals keep their versioned paths, including `/guide/1`.
The `erdos` project uses Direct Upload with `main` as its production branch.
The ErdOS 2 guide lives at `/guide/2/`. Build it with Python 3.13 or newer
in a separate environment. Sphinx and its theme are website dependencies only.
From the checked-out release commit, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r guide/requirements.txt
stage=$(mktemp -d)
./scripts/build-website.sh "$stage/public"
npx wrangler pages deploy "$stage/public" --project-name erdos --branch main
```

Check the homepage, guide and ISO link on the public domain. Git pushes update
the source mirrors. Both <https://patx.gitman.io/erdos/> and
<https://patx.github.io/erdos/> serve the redirect pages in `docs/`.
The Pages build overlays those files with the full HTML from `website/`.
Keep the published guide’s section IDs stable for bookmarked links.

## Checks before publication

Run `python3 scripts/check-project.py` and the Debian helper compilation check.
Review desktop and mobile rendering and keyboard navigation. The CI workflow is
read-only and source-only; it does not publish Pages, create a release or build an
ISO. Enable GitHub private vulnerability reporting if you want to use the private
reporting link in `SECURITY.md`.

## Social preview

The landing page uses `docs/assets/og-image.png` for Open Graph and Twitter cards.
Regenerate it with `python3 scripts/render-social-card.py` on a development host
with Playwright and Chrome or Chromium installed. The preview uses the ErdOS
logo, homepage tagline, starfield and bundled Space Grotesk font. It stays
the same across releases unless the branding changes.
After rendering, update both image URLs in `website/index.html` with the first
12 characters of the PNG's SHA-256 digest.

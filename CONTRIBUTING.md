# Contributing to ErdOS

ErdOS aims for a small installed Debian/labwc system with useful defaults.
Prefer existing libraries, event-driven helpers, and Debian packages. Explain
any extra installed dependencies and their size before adding a service or UI.

For ErdOS 2, start each change by asking “What is the simplest way this can
work?” Use Frigate’s default applications and packages as the starting point.
Keep coding agents an explicit user install and trim packages where the desktop
can deliver the same features without them.

Let users and their tools edit ordinary configuration files directly. When
Settings changes one preference, preserve unrelated personal edits and let
untouched preferences inherit future defaults. Treat existing customizations as
part of upgrade testing: start with a customized installation, upgrade, log
back in, and check that the user's choices still work. Track idle RAM and installed
disk use against Frigate using the [same measurement](docs/testing.md#reproduce-the-footprint-measurement).

## Before opening a change

Search existing issues and describe the user-visible problem. For bugs, include
ISO checksum, live or installed session, BIOS/UEFI mode, hardware/VM model, and
steps to reproduce. Remove passwords, Wi-Fi credentials and identifying data
from logs. Private VM fixtures and full build logs do not belong in the source
repository.

Keep changes focused. Installer changes must preserve interactive disk selection,
partitioning, and erase/write approval. Never put a target disk, account password,
or automatic erase confirmation into the production preseed.

## Build/test storage

Use the managed wrappers and disposable workspaces described in
[the build guide](docs/building.md#automatic-cleanup-and-logs).
Do not retain ad hoc VM disks, chroot copies or persistent build containers.
Only the latest verified ISO is kept after an ordinary build.

## Local checks

```sh
python3 scripts/check-project.py
```

On Debian Forky amd64, also install the compiler prerequisites from
[building.md](docs/building.md) and run:

```sh
./scripts/build-helpers.sh
./build.sh --prepare
```

CI also compiles the pinned compositor and native overview. Run the
[relevant tests](docs/testing.md) for your change. For installer or desktop
changes, exercise the affected behavior in a disposable VM.

## Compositor changes

Develop compositor changes in the [labwc maintenance fork](https://gitman.io/patx/labwc-erdos)
and import a reviewed commit, rather than letting the vendored copy diverge.
The [upstream maintenance guide](docs/upstream-labwc.md) documents focused commits,
GitHub fetching, source pins, imports and upgrade validation. Ordinary builds
remain offline with respect to compositor sources and need no submodule clone.

## Website

The homepage and guide are plain HTML in `website/`. Stylesheets, images,
release data and contributor documentation live in `docs/`. The HTML in
`docs/` redirects visitors from the GitHub and Gitman project sites.

Stage the production files and preview them with Cloudflare Pages routing.

```sh
preview=$(mktemp -d)
./scripts/build-website.sh "$preview/public"
npx wrangler pages dev "$preview/public"
```

Check desktop and narrow mobile widths, keyboard navigation, links and downloads.
Release facts are in `docs/release.json`; do not invent a published release or
link to assets that have not been uploaded.

## License

Contribute original work under the project’s MIT license. Preserve the upstream
licenses of Twig and Debian-derived templates; see [THIRD_PARTY.md](THIRD_PARTY.md).

## Preview the ErdOS 2 user guide

Edit the reStructuredText pages in [guide/](guide/index.rst). Add new pages
to the appropriate table of contents in `index.rst`. From the repository
root, use Python 3.13 or newer and a fresh output directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r guide/requirements.txt
python -m sphinx -W --keep-going -b html guide validation/manual
python -m http.server 8000 --bind 127.0.0.1 --directory validation/manual
```

Open <http://127.0.0.1:8000/> and test navigation and search. For the full
site, see [the website build instructions](docs/releasing.md). The guide
build does not install anything in the desktop image.

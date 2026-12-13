# Running tests

From the repository root, run the source and Settings checks:

```sh
python3 scripts/check-project.py
./scripts/run-test.sh python3 scripts/tests/test_desktop_settings.py
./scripts/run-test.sh python3 scripts/tests/test_language_settings.py
xvfb-run -a ./scripts/run-test.sh python3 scripts/tests/test_settings_ui.py
```

The GTK interaction suite uses a temporary user profile and device fixtures.
The CI workflow lists the Debian test prerequisites. See
[build instructions](building.md) for the disposable Debian and VM test wrappers.

## Desktop menu keyboard checks

With two windows open and one focused, press **Super+Space** twice.
The first press should open the desktop menu and the second should close
it without changing focus. Repeat with the right Super key and hold Space
past the key repeat delay. The menu should change state only once per press.

Open the menu with a right-click and close it with **Super+Space**.
Tap **Super** to enter Window Overview and select a different preview
with the arrow keys. Toggle the menu twice with **Super+Space**.
The same preview should remain selected. Reopen the menu and tap **Super**
to return to the desktop.

## Reproduce the footprint measurement

Boot a fresh offline installation in a VM with the configuration listed in
[footprint.json](footprint.json). Log in to the desktop and leave it idle.
Run the sampler from a separate virtual console and return to the desktop
while it collects the samples.

```sh
python3 measure-footprint.py > footprint.json
```

The sampler is in [scripts/measure-footprint.py](../scripts/measure-footprint.py).

## Test a published APT migration

Run the migration check in a disposable Debian container. Allow about 4 GiB
for the installation fixture and its extracted filesystem.

```sh
./scripts/run-in-debian.sh bash -c '
  export DEBIAN_FRONTEND=noninteractive
  apt-get update && apt-get install -y --no-install-recommends python3 ca-certificates xorriso squashfs-tools
  python3 /project/scripts/tests/check_apt_migration.py
'
```

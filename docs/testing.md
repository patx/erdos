# Runtime efficiency audit — 2026-11-30 (unreleased)

[Accepted measurements](validation/lean-runtime.json) compare the pending polished
Settings app before and after lazy page creation, and exercise runtime policies
inside a disposable Debian container. No ISO was rebuilt or public benchmark
replaced.

- Settings open on Appearance: median RSS **131,236 → 120,880 KiB** over three
  processes per version, with five samples each. Median PSS fell **10,187 KiB**.
  This is the open app, not idle desktop RAM. GTK checks cover deferred pages,
  all eighteen tabs, preserving edits, combined Apply/Undo and startup launching.
- The default empty PipeWire filter process added no audio nodes and occupied
  **5,088 KiB RSS**. Real systemd conditions skip it without configuration and
  permit a custom filter file under `XDG_CONFIG_HOME`.
- A real `pactl info` connection started `pipewire-pulse` through systemd's socket
  activator and reached **PulseAudio on PipeWire 1.4.2**. The compatibility process
  occupied **8,128 KiB RSS** after activation. It can stay running after first use.
  Global enable/disable tests show socket availability without a login-start link.
- Identical private APT refreshes stored **13,828,063 bytes** of English translation
  metadata versus zero with translations disabled. Other index targets were
  disabled identically for this comparison. This saving is after online refresh;
  the ISO already has minimal offline lists.

RSS values include shared pages: do not sum these figures into a claimed desktop
saving. No core app, hardware driver, network-share backend or audio capability
was removed. The largest apparent candidates were required dependency chains
(portal/GStreamer, Mesa/LLVM/Z3 and GVfs/Samba), not orphan packages. Real playback,
Bluetooth audio and boot behavior still need testing in a rebuilt image. Test
containers and temporary payloads were cleaned up; host audio/settings were not
changed.

# Settings usability validation — 2026-11-30 (unreleased)

The pending GTK 3 polish was compared with actual GNOME Settings references:
[official grouped-row layout](https://release.gnome.org/48/wellbeing-screenshot.webp)
and [Appearance screenshot](https://discourse.gnome.org/t/notifications-dont-work-dunst/16989).
The implementation retains GTK 3, existing theme colors/fonts/icons and existing
authentication paths. It adds no default runtime package or resident process.

In a disposable Debian/Xvfb environment, all eighteen tabs rendered using explicit
network, display, audio, Bluetooth and battery fixtures. Rendered pages were
reviewed, including light/dark and a 760×600 window. These are UI checks, not
physical hardware/service certifications. The reusable GTK interaction test covers:

- one visible Apply/Save per editable page and a unified shortcut list;
- named keyboard layouts, page-wide Undo and subsequent edits;
- a single Apply saving built-in/custom shortcuts plus typing settings without
  losing unrelated XML changes;
- partial-save failures retaining unsaved edits and identifying completed changes;
- the startup app picker preserving required desktop setup commands;
- narrow-window navigation and page actions.

Existing persistence and language failure-safety checks also pass. Media-key names
have explicit parsing/formatting checks. CI installs GTK/Xvfb only in its test
container; these test dependencies are not part of the ISO. No host settings were
changed. The current ISO has not been rebuilt for this source change.

# Language & Region validation — 2026-11-30 (unreleased)

The pending Settings change adds system language/regional formats and explicit
translation restoration, using existing Python/GTK, locales and APT tools.
In a disposable Debian 13 container, real locale generation saved French language
with British regional formats in login configuration, while retaining an earlier
English locale. Actual APT reinstallation restored a removed French translation
from the installed `apt` package. Switching back to English did not immediately
delete that translation. Under Xvfb, real GTK controls dispatched independent
language/format selections and the separate translation action correctly.
The maintained failure-safety test verifies that invalid input or generation
failure leaves existing language defaults, enabled locales and retention policy
unchanged. The six existing desktop Settings tests and source validation pass.

These checks do not certify translated labels in ErdOS itself, Firefox language
packs, extra fonts, or a complete new login session in another language. The
current ISO was not rebuilt, and default language/package choices are unchanged.
Temporary container/build fixtures were cleaned up; no host locale was changed.

# Overview memory audit — 2026-11-30

Audited the pinned labwc fork `270ab9c8` from ErdOS source `2619a01`, without
changing production code or dependencies. Temporary instrumentation traced
thumbnail/backdrop creation and actual allocator destruction, using four native
GTK windows (one animated), empty overview, thirty open/close cycles, and closing
all windows while overview remained visible. The current bare-Super toggle was
used for opening and dismissal.

All **201 traced thumbnail/backdrop allocations were destroyed** after final
close; every sampled closed cycle had zero live overview buffers. With four
windows, compositor RSS was **33,720 KiB before opening**, **35,096 KiB while
open**, and **33,720 KiB after closing**, including after thirty cycles. These
are process RSS samples, not a replacement for the full desktop RAM benchmark.
The software-rendered overview capture was reviewed.

The source also releases scene textures and removes the preview refresh timer on
teardown. Its desktop-frame pointer is borrowed, not an extra locked full-screen
copy. The 1/8-width, 1/8-height blur cache is invalidated by the next normal output
buffer commit; it was released after dismissal in the test.

[Accepted memory samples](validation/overview-memory.json) record the precise
source and test limits. This run used the always-built **Pixman headless renderer**
because no GPU device was available; production uses GLES2. GPU-driver allocation
caches and physical-GPU memory retention are **not certified** by this run. Failed
fixture probes were corrected and excluded from accepted results. Test tracing,
compiler dependencies and build files were temporary and cleaned up. No leak
fix, compositor import, ISO rebuild or new RAM-saving claim is justified by the
observed results.

# Local RC1 validation — 2026-11-27 (unpublished)

This is an **unpublished hardware-test candidate**, not the stable release.
The local image identifies itself as `1.0.0-rc.1`; custom packages are
`1.0.0~rc.1.1`. It includes Wi-Fi fix `7233d32`, with no compositor upgrade,
additions to the default package list or power-policy changes. Its SHA-256 is:
`7b326830dcacd718b45af5b79b9d5434e2d4fc03f44c441fc8d334d1afe21e5b`.
The ISO is 1,164,083,200 bytes. Published Beta 2 assets, metadata and benchmarks
remain unchanged; the landing page is unchanged.

Completed checks:

- Final ISO verification matches runtime configuration and compositor provenance;
  required-package, permissions/sudo and APT-cache checks pass.
- Six Settings persistence/maintenance tests and the package-adoption safety test
  pass. All twelve build/test lifecycle cases are covered across unprivileged
  and privileged runs, including tmpfs unmounting and permission-denied cleanup.
- Decorative images with empty alt text pass the corrected source validator;
  images with no alt attribute are still rejected.
- Actual signed APT upgrade from the verified published Beta 2 filesystem to the
  exact RC1 component packages preserves personal settings and test hardware/
  network fixes, and installs the exact new Wi-Fi code. APT rejects modified
  signed metadata and an unrelated archive key. These fixtures use an isolated
  disposable signing key; no production private key or public archive is changed.
- UEFI live boot through the ISO bootloader, normal console login, sudo, desktop
  and menu work. The live boot menu requires choosing Try ErdOS; it does not
  automatically select an installation action.
- Fresh offline UEFI installation boots without the ISO and grants the first
  normal account sudo access.

Additional completed checks:

- All sixteen Settings sections load. Real compositor-backed window-control
  changes preserve shortcuts; startup saves do not execute commands; menu edits
  persist and restore correctly.
- Super+T follows a newly selected editor. Firefox's actual CSS
  `prefers-color-scheme` result follows both dark and light system preferences.
- A real output-mode trial restores after its fifteen-second confirmation timeout;
  disabling every output is rejected.
- Default app shortcuts, the native live-window overview and desktop menu were
  exercised and their captures reviewed.
- Three `mac80211_hwsim` radios provide a real NetworkManager client and two WPA2
  access points sharing one SSID. Discovery and duplicate filtering pass. In the
  active desktop session, the pre-fix saved-password handler fails with the
  deliberately wrong saved PSK; the new handler connects using the supplied
  password. Available-network retry reuses the profile, credentials are cleared
  from the entry/temporary files, and reconnect after a radio cycle works without
  entering the password again. Serial-session authorization is not substituted
  for the real active desktop policy.
- Wayland virtual-keyboard input verifies private full-desktop Print Screen
  capture, focused capture, tiling/maximize and Super+Down restoration. QEMU's
  separate SysRq injection did not produce the expected Print event, so it is
  not counted as screenshot-key proof.
- A later signed component revision installs while preserving personal keyboard
  configuration and a test hardware-fix file.
- A fresh offline legacy-BIOS install boots from a **10 GiB disk**, with
  **2 vCPUs, 2 GiB RAM and 1024×768**. Settings and Firefox start; the display
  capture was reviewed. This supports the documented practical minimum target,
  not an absolute boot limit or a heavy-browser workload claim.

### Virtual power checks and limits

The instrumented UEFI VM returned to its serial shell after S3, but its graphical
output was black and the following reboot did not complete in the test window.
The instrumented BIOS VM reached kernel `Power down` but QEMU did not exit within
30 seconds; kernel warning/clocksource output followed. These checks are **not
marked passed**. Both used a shared 9p test folder and a hotplug root port.

A control run on the same BIOS installed disk, without those extra devices,
completed a normal requested reboot, renewed desktop login and a normal requested
poweroff. S3 was not repeated in that control configuration. A similar virtio-GPU
resume symptom is recorded in [QEMU issue 1860](https://gitlab.com/qemu-project/qemu/-/issues/1860),
but that does not establish the cause of this run. No ErdOS power policy, driver
or compositor workaround was added based on this VM result.

[The candidate report](validation/rc1-vm.json) records the exact image identity,
passed stages, individual Wi-Fi/keyboard receipts and power-test limitations.
Test packages, captures, virtual disks, signing keys and containers were temporary;
none of the test tools was added to the ISO. Only the latest local ISO is retained.

Physical GPU, real Wi-Fi (including WPA3/enterprise), Bluetooth, audio, gestures,
brightness/media keys, lid-close/wake and external-monitor hotplug still require
laptop testing. Windows/macOS alongside installations and Secure Boot are not
certified. No physical printer is certified; printing support remains optional.
No new idle RAM or disk-footprint benchmark is claimed for this RC1 candidate.

# Beta 2 verification — 2026-11-24

The rebuilt image identifies itself as `1.0.0-beta.2`; its three custom packages
are `1.0.0~beta.2.1`. ISO SHA-256:
`4a85131cd9797aef2f05f34643f405f9b74a2b4c328f328afba7e194d6ad78cb`.

The final image verifier passes embedded configuration, offline installer
policy, package retention, root ownership/sudo setuid, APT-cache budget, Twig and
compositor provenance. Source/staging checks and Settings persistence tests pass.
The lifecycle suite passes eleven unprivileged cases; the privileged tmpfs case
remains separately documented below. The full managed build also exports its
exact package archives and matching source snapshot, then removes its container.

A new 24 GiB disk completed an offline Debian Installer UEFI installation in a
2-vCPU, 2 GiB KVM guest. Installer answers were supplied only in its private VM
fixture; public disk choices/write confirmations remain manual. The disk booted
without ISO media. The installed normal account authenticated sudo; tty1 login
started labwc, Super+I opened Settings, and the screenshot was visually reviewed
for the close-only default, new wallpaper and sixteen-section sidebar.
The installed desktop also saved and reloaded right-side minimize/maximize/close
controls, then restored close-only on the left. The live desktop was visually
checked in both configurations. With a virtual
network adapter attached after installation, strict `apt-get --error-on=any
update` passed against Debian, Mozilla and ErdOS sources.

Compared with the public Beta 1 package manifest, only the three own package
records are added: `erdos-desktop`, `erdos-labwc`, `erdos-archive-keyring`.
No third-party runtime packages are added or removed. `libzstd1` updates from
`1.5.7+dfsg-1` to `1.5.7+dfsg-1+deb13u1`. The compositor source still matches
maintenance fork `270ab9c`; labwc 0.9.7 and wlroots 0.19.2 are unchanged.
The signed archive's source snapshot is checked against the component source
digest. All public APT objects and the entire public ISO were read back and
matched their local hashes.

An earlier disposable integration test exercised a real APT migration and
subsequent component upgrade, preservation of personal configuration and
hardware fixes, rejection of tampered InRelease metadata and rejection of an
unrelated archive key. No host packages were changed.

The final public HTTPS repository was also tested against the verified Beta 1
filesystem: cancelling the actual APT confirmation retained all legacy files;
rerunning resumed and installed exactly the three own packages, archived old
shadows, removed pending state, and preserved test user, driver and network
configuration. A repeated migration was a successful no-op. An unrelated key
was rejected by the actual APT verifier. All fixtures were removed. Legacy absolute menu/command paths were also executed
through the new compatibility links; user configuration files remain untouched.
Metadata refresh was tested on a disposable archive
copy: new signatures verify and every package, source and index byte is unchanged.


A fresh offline Beta 2 installation was measured on November 24, 2026:
**1.749 GiB installed and 351.9 MiB idle RAM**. The unchanged published ISO and
reference sampler were used; all five RAM samples matched. Default retained APT
indexes were included, with no package updates or cache clearing. Full results
and earlier baselines are below.
VM checks do not certify physical GPU, touchpad, Wi-Fi/Bluetooth or suspend
behavior. No machine-specific power or driver changes are included.

# Development Settings additions — 2026-11-24

The checkout adds cursor theme/size, key repeat/Caps Lock mapping, touchpad input
suppression, output enable/disable, Software maintenance and About. Package lists,
autostart and services are unchanged; no locker or idle daemon is installed.
The public Beta 1 ISO and existing footprint measurements are unchanged.

Focused tests exercise saved user files with existing settings preserved and
rollback after a failed compositor reload; keyboard-layout/shortcut preservation;
touchpad configuration; display enable/disable through the real trial helper,
cancellation, confirmation and next-login restoration; last-display protection;
and the maintenance command allowlist, interactive flags and exit statuses.
External desktop/APT command boundaries use isolated test fixtures. No host
packages were upgraded or removed, and these checks do not certify physical
monitor/touchpad behavior.

A disposable Debian 13 GTK/Xvfb smoke run opened Appearance, Keyboard, Touchpad,
Displays, Software and About without section-construction errors. Screenshots
were visually inspected for cursor controls, monitor switches, Software and
About. Fixture outputs stood in for physical displays. All container packages,
workspaces and captures were removed after inspection. Source/staging checks
pass. No ISO rebuild or hardware test was performed for these additions.

# Beta 1 release verification — 2026-11-24

Beta 1 promotes the previously tested `dev-lean` image unchanged, SHA-256
`128fb9324f41a6934a9ab4751c970144ebba67bfe97dc8ad2fb043fe0b1f4efa`.
The embedded label remains `dev-lean`. The final-image verifier was rerun against
the current runtime configuration and passed installer, package, permissions,
APT-cache, Twig and compositor-source checks. Earlier fresh-install tests and
measurements below apply to these identical bytes. No rebuild was performed.

# Automatic workspace cleanup — 2026-11-24

Host tooling now owns build/test workspaces, bounded logs and disposable Docker
containers. The lifecycle suite exercises real child processes and files:
success/failure, SIGTERM, SIGKILL recovery, concurrent-run exclusion, permission
failure recovery, symlink boundaries, bounded output, verified-copy publication,
and preserving/restoring the previous ISO/checksum when publication fails.
All ten unprivileged lifecycle cases pass. The additional real tmpfs-mount case
passes in a disposable privileged Debian container, confirming unmount occurs
before removal.
Synthetic worker payloads test file publication, not ISO bootability.

Disposable Debian 13 container probes passed success, exit-code failure and
SIGTERM cancellation with private root-created files. Each removed its container
and host workspace. Existing containers/images/caches were not pruned. Staging
and source checks pass; this host-only change does not rebuild the retained ISO
or change installed disk/RAM measurements. A full ISO build and VM boot were not
repeated for this tooling change. See [managed build/test usage](https://patx.gitman.io/erdos/building.md).

# labwc fork maintenance validation

The Gitman maintenance fork preserves the upstream 0.9.7 commit and original
history, with seven focused feature commits plus a maintenance note. Its tagged
commit exports byte-for-byte to the existing vendored source after the documented
hosting/ignore-file exclusions. `vendor/labwc/UPSTREAM` remains ErdOS-owned and
unchanged. labwc 0.9.7 and wlroots 0.19.2 are not upgraded; the runtime source
hash remains `245829a403fab0f5f8c91943280c6b20e157567c325f14eac156a29eebc5eb46`.
No compositor or ISO rebuild was performed for this source-maintenance setup.

The real export helper is exercised in an isolated copy: read-only check leaves
source and metadata untouched; importing the current committed tag round-trips
all bytes; an unexported local C edit is rejected without overwrite; an incorrect
upstream version is rejected before mutation. The live vendored tree still
matches its pin. Source syntax, links, offline pin integrity and installer checks
pass. Remote refs confirm Gitman's `main`, clean `upstream-base` and peeled tag
match the recorded commits. See [upstream maintenance](https://patx.gitman.io/erdos/upstream-labwc.md).

# Lean development ISO — 2026-11-24

Rebuilt the current checkout (`60df297` plus the `dev-lean` image label) from
scratch using the existing Debian 13 build environment, outside the shared
workspace filesystem. The final image verifier passes embedded configuration,
offline installer policy, package retention, compositor provenance, APT-cache
budget and root ownership/sudo setuid checks.

ISO SHA-256: `128fb9324f41a6934a9ab4751c970144ebba67bfe97dc8ad2fb043fe0b1f4efa`.
This exact image is now Beta 1; historical Alpha 5 downloads remain unchanged. Its six release artifacts are prepared separately from public
website release metadata.

A fresh offline UEFI installation completed on a new 24 GiB virtual disk with
manual disk prompts answered only in the private VM fixture. The installed disk
boots without installer media; console login starts labwc and its default
wallpaper. The normal account successfully authorized sudo. No applications
were opened before measurement. After a 120-second settle, five samples at
10-second intervals give **1.748 GiB installed and 353.2 MiB idle RAM**. The same
VM, sampler and console overhead were used for Alpha 5. Raw samples and exact
ISO identities are in [footprint.json](https://patx.gitman.io/erdos/footprint.json).

Installed root used 1,876,951,040 bytes and EFI used
311,296 bytes. Swap was unused, with no cached APT
package indexes. NetworkManager and timesyncd were active; Bluetooth was inactive
without an adapter. PCManFM was absent from the idle process inventory. After
sampling, Super + E opened PCManFM; closing its window exited the process.
Installed-system checks confirm GVfs backends/FUSE, SSH/SFTP, Avahi and every
selected firmware/microcode package remain installed.

Exactly four packages were removed: nm-connection-editor, pulsemixer, libnma0
and libnma-common. None were added. The only version change is Firefox
160.0.1~build1 to 161.0~build1. Its retained files are 470,721 bytes smaller,
contributing about 0.45 MiB of the total 2.6 MiB disk saving; idle RAM is 16.6 MiB
lower. These are net build comparisons, not a claim that every difference comes
from a single change. Hardware/graphics configurations and later application
use can change memory consumption. Actual network-share connections, removable
hardware and physical GPU/touchpad operation were not retested by this offline VM.

# Current checkout: window-only overview and menu status

The current source removes the overview dock, its renderer/status timer and
Settings editor. Published Alpha 5 artifacts and the footprint results below
remain unchanged. A new local `dev-lean` ISO now includes these changes.

The pinned compositor compiles on Debian 13. A non-root headless Wayland session
exercises the actual compositor and GTK app together. Checks cover thirteen
Settings sections, `--time`/`--power` deep links reusing the existing window,
menu-editor preservation of the native rows, keyboard activation of both menu
actions, and opening/selecting/closing the dock-free overview. Menu placement
is after Settings and before Logout/Reboot/Power off.

Synthetic sysfs batteries are bound only inside a private test mount namespace.
Charging and discharging labels, percentage changes, absence, reappearance and
exclusion of peripheral batteries are exercised across repeated menu openings.
Rendered menus were reviewed with and without a system battery. Values refresh
on opening, with no status timer or subprocess. These checks do not certify a
physical laptop battery, touchpad or GPU. Source syntax, documentation links and
installer-policy checks pass. The menu/dock work added no package dependencies.

A subsequent source cleanup removes nm-connection-editor and pulsemixer from the
package list and PCManFM daemon mode from the default autostart. Build-time and
final-image guards reject the removed utilities. Source checks and `build.sh
--prepare` pass; staged configuration retains GVfs backends/FUSE, SSH/SFTP,
Avahi and all firmware/microcode selections. The new build and fresh-install
results are recorded above; Alpha 5 remains the comparison baseline.

# Alpha 5 ISO validation

The Alpha 5 amd64 ISO was rebuilt from source revision `a5779b4` in a Debian 13
KVM guest. The image verifier matched the embedded desktop and installer files
against source, checked the compositor provenance, and confirmed retention of
the required packages. All six release files, including the checksum
manifest, were prepared from that image and matched the files read back from
the Cloudflare download host.

A BIOS VM showed the blue boot logo and reached the offline installer's
language selection. A UEFI VM logged in to the Wayland live session, displayed
Dark Glacier as the default wallpaper, and opened the live overview dock and
Appearance settings. A later benchmark run on November 24, 2026 downloaded the
published ISO, verified SHA-256 against `release.json`, completed a fresh offline
UEFI install and booted the installed disk with no ISO attached. Console login
started labwc with Dark Glacier; the fresh account also successfully authorized
sudo. Physical hardware testing remains separate from these VM checks.

# Overview and Settings checks

Alpha 5 includes the configurable overview dock. Before the ISO build, source
syntax, documentation links and compositor compilation passed. The dock and
Settings work added no package dependencies.

A non-root, 1080p headless Wayland session tests the real Settings UI together
with the compiled compositor. It covers defaults, Apply/Revert, selected-row
sensitivity, the native installed-app chooser and cancel behavior, actual reordered
custom-launcher clicks with quoted percent/backslash/Unicode arguments, hiding the
dock and removing its hit targets, passive clock-only layouts and empty docks.
All fourteen sections are visited; labeled input accessibility, progress feedback,
small-window scrolling and native Adwaita dark/light rendering are checked.
An isolated settings-backend check covers malformed commands, launcher limits,
configuration round trips, backups and rejection of concurrent external edits.
These headless checks cover the UI and compositor, not physical input or GPU
behavior. The Alpha 5 image checks and fresh-install benchmark are recorded
separately.

# Alpha 4 validation

## Settings polish and desktop updater

The ISO selected unchanged for Alpha 4 retains Alpha 3’s package set, kernel, compositor and
verified offline installer. Its Settings UI/backend and development label are
updated, including the existing desktop portal’s light/dark preference; published
Alpha 3 assets remain unchanged. The package manifest is byte-for-byte identical
to Alpha 3. No dependencies or power-policy changes were introduced.

The GTK/labwc regression checks cover shortcut conflict rejection, real workspace
Apply/Revert, startup syntax safety, unsaved-edit close protection, stale refresh
suppression and display/refresh feedback. Screenshots are reviewed with existing
Adwaita themes. Hardware services are checked separately in a full live session;
an isolated container without those services is not proof of hardware operation.

The rebuilt development ISO passes a UEFI live boot and all 669 internal SHA-256
checks. All thirteen Settings sections load against the live session’s actual
services without section-load errors. Apply/Revert, unsaved-close protection,
shortcut validation and startup-file safety pass in that session too. A fresh
Firefox profile follows real portal preference changes: dark, light, then dark,
verified through website `prefers-color-scheme`. Existing browser/site overrides
can still take precedence.

The image verifier now checks root ownership of privileged system files and
sudo’s setuid bit. A deliberately broken cached extraction is rejected; the
final image passes, and passwordless live-session sudo works in the VM.

Physical audio-device volume/mute switching, Wi-Fi/Bluetooth hardware and display
hotplug still require laptop checks. Virtual null audio nodes did not retain
volume changes even outside Settings, so they are not accepted as proof of real
audio-volume operation. No fresh disk install or new footprint measurement was
performed for this Settings-only development image; the install and footprint
results below belong to the Alpha 3 baseline.

The user reports that the Settings image works on physical hardware. This does
not certify every hardware feature listed below. The selected ISO SHA-256 is
`3d979dd9d0c79233d657d5a65d9d140899d083c50db40077c1edc7affe7031e7`.
Its internal image version remains `dev-settings`; Alpha 4 is its public release
label. No ISO bytes are changed during release preparation.

Alpha 4 is published under `v1.0.0-alpha.4/`. The complete hosted ISO and all
five companion files were downloaded and verified against local SHA-256 hashes.
The GitHub prerelease and its source revision (`90d00e4`) were checked publicly.
The temporary upload Worker was removed after successful verification.

The hosted desktop updater is tested independently with an isolated filesystem:
successful installation and repeat execution, ordinary-user checks after an
update, rejection of locally modified files, path/symlink rejection, rollback
that protects later local fixes, and automatic recovery after a real write
failure. Driver, firmware, APT, power-policy and user-configuration sentinel
files remain unchanged throughout. Public bootstrap, Python helper, manifest and
bundle bytes match the tested local artifacts, and the live manifest hash
validates the downloaded bundle. An installed Wayland VM also downloads and
applies the hosted update as an ordinary user with sudo authorization. Its
pre-release image label is normalized to the supported Alpha 3 baseline before
that update test. Curl is absent from the minimal image; the documented Python
fallback downloads successfully without installing packages.

## Alpha 3 baseline validation

Alpha 3 uses labwc/Wayland. Alpha 2 remains available as the older Openbox/X11
release. The current local image identity is recorded in [release.json](https://patx.gitman.io/erdos/release.json);
Alpha 4 preparation reuses the tested Settings image without rebuilding.

## Live overview source checks

The live overview was exercised in an isolated Wayland session on Intel
graphics. Tap Super to open and close it. Arrow keys show a white glow around
the selected live preview, and clicking a preview focuses its window. The dock
Wi-Fi button opens the Network tab and reuses the Settings window. Test
three-finger swipes again on physical hardware when validating a new image.

The remaining historical checks below describe Alpha 3/4, unless explicitly
marked Alpha 5. They do not certify every feature on the current ISO.

## Completed source and compositor checks

- Source syntax, local links, installer safety and public-file boundary pass.
- Pinned labwc 0.9.7 and static wlroots 0.19.2 build on Debian 13, stripped and
  size-optimized. Vulkan/examples/translations are disabled. The compiled
  compositor is approximately 6.5 MiB; this is not a complete-system measurement.
- A non-root, headless Wayland session starts without compositor configuration
  errors and displays native GTK windows with thumbnail previews.
- Super + O and Super alone open a persistent thumbnail grid; Escape dismisses.
  Root and Workspaces menus are captured and visually reviewed.
- Native snapping/maximizing then restoring returns the original client size.
- The standard workspace protocol confirms an initial two workspaces, creation
  of a spare when switching to the empty workspace and trimming on returning.
  Keyboard send/select actions retain occupied workspaces and create a spare.
- Input/gesture handling is native to the compositor. The old raw-device reader,
  access rule, Openbox, Skippy and X11-specific desktop helpers are removed.

## Image verification

The final-image verifier checks embedded configuration, offline installer policy,
required package retention, pinned Twig, compositor source/binary hashes and an
8 MiB ceiling on live-filesystem APT metadata/cache (downloaded DEBs are rejected).
The cache guard was verified against an oversized incremental build cache;
the clean final image passes it.
The image hook checks that all dynamic compositor libraries resolve and rejects
replaced desktop packages and full desktop environments. Build/checksum and VM
results for the current ISO are recorded below.

- All 669 internal SHA-256 entries pass on the Wayland candidate and release image.
- Alpha 3 changes only `/etc/erdos-release` in the measured candidate’s filesystem;
  its boot and offline-installer media are retained. The release-labeled image
  passes the configuration verifier and a full UEFI live boot.
- Full UEFI live-media boot reaches a clean console prompt; logging in starts labwc.
- Live shortcuts launch Sakura, regular Firefox, PCManFM and Twig. Super alone
  opens thumbnails showing all four; Escape dismisses.
- Print Screen writes a private PNG in `~/Pictures/Screenshots` using grim.
- A real Wayland output-mode change automatically restores after the 15-second
  confirmation timeout, including its original refresh rate.
- A fresh offline install completes with manual disk selection and final erase
  confirmation. The final image boots from its installed UEFI disk without
  installer media; console login starts the Wayland session.

## Limits

Headless tests are not physical touchpad/GPU tests. The MacBook and ASUS L203MA
still need checks of three/four-finger swipes, touchpad menu/middle-click, Wi-Fi,
Bluetooth, brightness, suspend/resume and monitor hotplug on the new image.
Shared-workspace behavior and output controls also need multi-monitor hardware
coverage. Alongside-OS partitioning and Secure Boot are not certified.

## Current footprint and earlier baselines

| Build | Installed disk | Idle RAM | Measured |
| --- | --- | --- | --- |
| **ErdOS 1 Beta 2** | **1.749 GiB** | **351.9 MiB** | **2026-11-24** |
| ErdOS 1 Beta 1 (lean development image) | 1.748 GiB | 353.2 MiB | 2026-11-24 |
| ErdOS 1 Alpha 5 | 1.751 GiB | 369.8 MiB | 2026-11-24 |
| Wayland candidate (Alpha 3) | 1.750 GiB | 355.4 MiB | 2026-11-21 |
| Previous X11 dev | 1.814 GiB | 361.8 MiB | 2026-11-21 |

Each is a fresh offline installation using UEFI, 2 vCPUs, 2 GiB RAM, a 24 GiB
install disk, an untouched 12 GiB spare and a 1280×800 virtio software-rendered
display. QEMU 10.0.13 uses KVM and the host CPU. No network/Bluetooth adapters,
package updates or application windows are present. The desktop stays active on
tty1 with its default background and the overview closed. Two console shells,
the serial getty and Python sampler are included. Alpha 5's serial getty was
started temporarily to match the previous setup; no persistent service policy
was changed.

RAM is MemTotal minus MemAvailable, not summed process RSS. All five Beta 2
samples were 369,037,312 bytes after a 120-second settle, 10 seconds apart.
Disk is root plus EFI used filesystem blocks: 1,878,056,960 + 311,296 bytes,
excluding swap, filesystem free space and the spare disk. Beta 2 retains APT
package indexes after installation; these are included, not cleared for the
benchmark. No swap use was reported. The kernel is `6.12.118+deb13-amd64`.
Compared with Beta 1, disk usage is 1,105,920 bytes higher and median RAM is
1,290,240 bytes lower. These small differences include run-to-run variation;
they do not isolate the effect of a particular component.

[Raw results](https://patx.gitman.io/erdos/footprint.json) retain every sample, exact ISO checksum, filesystem
usage, service state and process inventory, including the older baselines.
The Beta 2 digest matches [release.json](https://patx.gitman.io/erdos/release.json); the measured ISO was not
rebuilt or modified. Physical GPU/driver/RAM configurations can change results.
The X11 image was retained for the original comparison; old local ISOs and VM
disks have since been removed under the latest-ISO-only storage policy. Raw
measurements and exact image hashes remain in the tracked results.

## Reproduce the footprint measurement

Install the ISO offline into a disposable VM configured as above. Remove the
installer media, boot the installed disk and log in normally on tty1. Leave the
default desktop running without opening applications or the overview. Do not
run `apt update`, install packages or clear caches to improve the result.

Copy [measure-footprint.py](../scripts/measure-footprint.py) from this checkout
into the guest. Run it as the normal user from a separate virtual console,
then return the foreground display to the desktop while it samples:

```sh
python3 measure-footprint.py > footprint.json
```

It takes about 160 seconds, reads system state using Python's standard library
and existing system tools, and writes JSON. It requires no packages, root access
or background service. The reference run used the serial console for collection
and an additional idle tty2 shell; extra consoles and the sampler contribute to
RAM. Record the ISO checksum and VM details with each result. Copying the script
and output into the installed filesystem adds a few blocks, unlike the serial
stdin/output used in the reference run.

There is no screen locker bundled. Debian power policy remains unchanged;
no charging or idle-sleep daemon was added.

## Repeat the public APT migration check

After publishing a candidate repository, the integration check downloads and
verifies the historical Beta 1 ISO in a disposable chroot. It covers cancellation,
resume, exact package additions, preserved personal/hardware settings, legacy
absolute command paths and unrelated-key rejection. It needs roughly 4 GiB of
temporary space, which the wrapper removes. Never run it against the host root.

```sh
./scripts/run-in-debian.sh bash -c '
  export DEBIAN_FRONTEND=noninteractive
  apt-get update && apt-get install -y --no-install-recommends python3 ca-certificates xorriso squashfs-tools
  python3 /project/scripts/tests/check_apt_migration.py
'
```

This optional public-network check is separate from the small offline CI suite.

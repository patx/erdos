#!/bin/bash
# Internal worker: public build.sh provides the cleanup lifecycle.
set -euo pipefail
project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
mode=${1:?Missing build mode}
build_dir=${ERDOS_WORK_DIR:?Use build.sh, not this internal worker directly}
cp -a "$project_dir/config" "$build_dir/config"
find "$build_dir/config" -type d -name __pycache__ -prune -exec rm -rf -- {} +
bash "$project_dir/scripts/stage-bootloaders.sh" "$build_dir/config"
printf 'Temporary build directory: %s\n' "$build_dir"
if [[ $mode == --prepare ]]; then
  echo 'Customization staging check passed; temporary files will be removed.'
  exit 0
fi
packages="$build_dir/config/packages.chroot"
mkdir -p "$packages"
if [[ $mode == --archive ]]; then
    cache=${ERDOS_COMPONENT_CACHE:-$project_dir/dist/packages}
    (
        cd "$packages"
        while read -r digest archive; do
            if [[ -f "$cache/$archive" ]]; then
                cp "$cache/$archive" .
                continue
            fi
            case "$archive" in
                erdos-labwc_*) base='https://gitman.io/patx/labwc-erdos/raw/docs/downloads/forky' ;;
                *) base='https://downloads.erd.sh/apt/pool/main/e/erdos-components' ;;
            esac
            wget -nv --timeout=30 --tries=3 "$base/$archive"
        done < "$project_dir/packaging/release-components.sha256"
        sha256sum --check "$project_dir/packaging/release-components.sha256"
    )
else
    bash "$project_dir/scripts/build-helpers.sh" "$build_dir/compositor"
    python3 "$project_dir/scripts/build-debs.py" --labwc-dir "$build_dir/compositor" --output "$packages"
fi
# Avoid a second unmanaged copy of files already supplied by our .debs.
for archive in "$build_dir/config/packages.chroot/"*.deb; do
    dpkg-deb --fsys-tarfile "$archive" | tar -t | while read -r path; do
        case "$path" in */) continue ;; esac
        rm -f -- "$build_dir/config/includes.chroot/${path#./}"
    done
done
# Install the pinned upstream application packages alongside the desktop.
(
    cd "$build_dir/config/packages.chroot"
    for app in burrow twig husk; do
        pin="$project_dir/packaging/$app.sha256"
        read -r digest archive < "$pin"
        base="https://patx.gitman.io/$app/downloads"
        if [[ $app == husk ]]; then base=https://gitman.io/patx/husk/raw/docs/downloads; fi
        wget -nv --timeout=30 --tries=3 "$base/$archive"
        sha256sum --check "$pin"
    done
)
cd "$build_dir"
# live-build 20250814 requests FUSE 2 and checks the build-tools chroot when
# omitting packages already installed in the live desktop. Its target is
# chroot/chroot. Keep the stock list of packages d-i needs on the disc.
installer=/usr/lib/live/build/installer_debian-installer
build_command=(lb build)
override="$build_dir/installer_debian-installer"
sed -e 's/DI_REQ_PACKAGES="${DI_REQ_PACKAGES} libfuse2"/:/' \
    -e 's/Chroot_package_list chroot |/Chroot_package_list chroot\/chroot |/' "$installer" > "$override"
if ! cmp -s "$installer" "$override"; then
    chmod 755 "$override"
    build_command=(unshare --mount --propagation private sh -ec
        'mount --bind "$1" "$2"; exec lb build' sh "$override" "$installer")
fi
lb config \
  --ignore-system-defaults \
  --mode debian \
  --distribution forky \
  --architecture amd64 \
  --linux-flavours amd64 \
  --binary-image iso-hybrid \
  --bootloaders 'syslinux grub-efi' \
  --uefi-secure-boot enable \
  --debian-installer live \
  --parent-debian-installer-distribution daily \
  --debian-installer-gui false \
  --archive-areas 'main non-free-firmware' \
  --firmware-chroot false \
  --firmware-binary false \
  --apt-recommends false \
  --apt-indices false \
  --apt-source-archives false \
  --debootstrap-options "--variant=minbase --include=ca-certificates" \
  --security true \
  --updates true \
  --memtest none \
  --loadlin false \
  --win32-loader false \
  --iso-volume ERDOS \
  --iso-application "ErdOS Live" \
  --iso-publisher "ErdOS project" \
  --bootappend-live 'boot=live components username=user hostname=erdos noautologin locales=en_US.UTF-8 keyboard-layouts=us timezone=America/New_York' \
  2>&1 | tee configure.log
bash "$project_dir/scripts/fetch-installer-components.sh" "$build_dir" 2>&1 | tee installer-download.log
"${build_command[@]}" 2>&1 | tee build.log
[[ -s live-image-amd64.hybrid.iso ]]
# Validate the actual final ISO: live-build can remove or relocate its temporary
# binary/ tree. A utility present live must also survive disk installation.
python3 "$project_dir/scripts/prepare-release.py" --verify-only --iso "$build_dir/live-image-amd64.hybrid.iso"
# Keep the same package bytes for the APT archive and the image.
if [[ $mode != --archive ]]; then
    mkdir -p "$project_dir/dist/packages"
    cp "$build_dir/config/packages.chroot/"erdos-*.deb "$build_dir/config/packages.chroot/components.json" "$build_dir/config/packages.chroot/erdos-components-source.tar.gz" "$project_dir/dist/packages/"
fi
# The outer lifecycle publishes only after this worker and verification succeed.
mv live-image-amd64.hybrid.iso erdos-amd64.iso
sha256sum erdos-amd64.iso > erdos-amd64.iso.sha256

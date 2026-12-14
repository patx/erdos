#!/bin/bash
set -euo pipefail
project_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
mode=${1:-build}
case "$mode" in
  build|--archive|--prepare) ;;
  -h|--help) echo 'Usage: sudo ./build.sh [--archive] | ./build.sh --prepare'; exit 0 ;;
  *) echo "Unknown option: $mode" >&2; exit 2 ;;
esac
[[ $# -le 1 ]] || { echo 'Too many arguments' >&2; exit 2; }
if [[ $mode != --prepare ]]; then
  [[ $EUID == 0 ]] || { echo 'Run with sudo on Debian Forky amd64.' >&2; exit 1; }
  . /etc/os-release
  [[ $ID == debian && ${VERSION_CODENAME:-} == forky ]] || { echo 'A Debian Forky build host is required.' >&2; exit 1; }
  [[ $(dpkg --print-architecture) == amd64 ]] || { echo 'An amd64 build host is required.' >&2; exit 1; }
  required=(umount lb debootstrap xorriso mksquashfs unsquashfs mcopy sbverify file python3 dpkg-deb)
  if [[ $mode != --archive ]]; then required+=(cc pkg-config dpkg-shlibdeps); fi
  for command in "${required[@]}"; do
    command -v "$command" >/dev/null || { echo "Missing dependency: $command (see README.md)" >&2; exit 1; }
  done
  if [[ -e $project_dir/.git ]]; then
    command -v git >/dev/null || { echo 'Git is required to verify a Git checkout (see README.md).' >&2; exit 1; }
  fi
fi
python3 "$project_dir/scripts/check-project.py"
if [[ $mode == --prepare ]]; then
  exec python3 "$project_dir/scripts/run-workspace.py" --kind prepare -- bash "$project_dir/scripts/build-image.sh" "$mode"
fi
exec python3 "$project_dir/scripts/run-workspace.py" --kind build --publish-iso -- bash "$project_dir/scripts/build-image.sh" "$mode"

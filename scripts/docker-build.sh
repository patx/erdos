#!/bin/bash
# Internal disposable-container entry point.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
# A pinned package build only needs the tools that assemble and verify the ISO.
compiler_dependencies=()
if [[ ${1:-} != --archive ]]; then
    read -r -a compiler_dependencies < /project/scripts/build-dependencies.txt
fi
apt-get install -y --no-install-recommends ca-certificates python3 live-build debootstrap xorriso squashfs-tools wget cpio file apt-utils mtools sbsigntool "${compiler_dependencies[@]}"
python3 - <<'PY'
import shutil,sys
from pathlib import Path
sys.path.insert(0,'/project/scripts')
from project_files import public_files
source=Path('/project');target=Path('/tmp/erdos-project');target.mkdir()
for path in public_files(source):
    destination=target/path.relative_to(source)
    destination.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(path,destination)
PY
cd /tmp/erdos-project
export ERDOS_COMPONENT_CACHE=/project/dist/packages
./build.sh "$@"
cp dist/erdos-amd64.iso dist/erdos-amd64.iso.sha256 /artifacts/

# Keep the exact package archives used by this image for signed APT publication.
if [[ ${1:-} != --archive ]]; then cp -a dist/packages /artifacts/packages; fi

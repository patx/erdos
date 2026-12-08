#!/bin/sh
# Root live-build work stays in a disposable Debian container's native filesystem.
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
case "$#:$*" in
    0:) export_packages=--publish-packages ;;
    1:--archive) export_packages= ;;
    *) echo "Usage: $0 [--archive]" >&2; exit 2 ;;
esac
exec python3 "$project_dir/scripts/run-workspace.py" --kind build --docker --privileged --publish-iso ${export_packages:+$export_packages} -- bash /project/scripts/docker-build.sh "$@"

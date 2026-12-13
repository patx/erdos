#!/bin/sh
# Assemble the Cloudflare Pages document root in a fresh directory.
set -eu
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
# Keep Sphinx's private build cache outside the public tree.
cache=$(mktemp -d)
trap 'rm -rf -- "$cache"' EXIT
python3 -m sphinx -q -W --keep-going -b html -d "$cache/doctrees" "$root/guide" "$cache/html"
mkdir -- "$1"
cp -R "$root/docs/." "$1/"
cp -R "$root/website/." "$1/"
mkdir -p "$1/guide"
cp -R "$cache/html" "$1/guide/2"

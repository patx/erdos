#!/bin/sh
# Assemble the Cloudflare Pages document root in a fresh directory.
set -eu
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
mkdir -- "$1"
cp -R "$root/docs/." "$1/"
cp -R "$root/website/." "$1/"

#!/bin/bash
# Publish the compositor binary with the exact source used for the ErdOS build.
set -euo pipefail
deb=$(realpath "${1:?usage: index-labwc.sh PACKAGE.deb SOURCE.dsc DOWNLOADS_DIR}")
dsc=$(realpath "${2:?missing source package}")
downloads=$(realpath -m "${3:?missing destination}")
signer=6AF1B019608CA9CCA7EA32E36AC65596E9E4F83D
: "${GNUPGHOME:?set GNUPGHOME to the dedicated archive signing home}"
version=$(dpkg-deb -f "$deb" Version)
[[ $(dpkg-deb -f "$deb" Package) == erdos-labwc && $(dpkg-deb -f "$deb" Architecture) == amd64 ]]
[[ $(dpkg-deb -f "$deb" Source) == erdos-components && $(basename "$dsc") == "erdos-components_${version}.dsc" ]]
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
cp "$deb" "$dsc" "${dsc%.dsc}.tar.xz" .
awk '/^Checksums-Sha256:/{p=1;next} p && /^ /{print $1 "  " $3; next} {p=0}' "$dsc" | sha256sum -c -
apt-ftparchive packages "$(basename "$deb")" > Packages
apt-ftparchive sources "$(basename "$dsc")" > Sources
gzip -nc Packages > Packages.gz
gzip -nc Sources > Sources.gz
indexes=(Packages Packages.gz Sources Sources.gz)
{
    echo 'Origin: ErdOS-labwc'
    echo 'Label: ErdOS-labwc'
    echo 'Architectures: amd64'
    echo 'Acquire-By-Hash: yes'
    echo "Date: $(LC_ALL=C date -Ru)"
    echo "Valid-Until: $(LC_ALL=C date -Ru -d '+30 days')"
    echo 'SHA256:'
    for file in "${indexes[@]}"; do
        printf ' %s %s %s\n' "$(sha256sum "$file" | cut -d' ' -f1)" "$(stat -c %s "$file")" "$file"
    done
} > Release
gpg --batch --local-user "$signer" --digest-algo SHA256 --clearsign -o InRelease Release
gpg --batch --local-user "$signer" --digest-algo SHA256 --armor --detach-sign -o Release.gpg Release
mkdir -p "$downloads/by-hash/SHA256"
for file in *.deb *.dsc *.tar.xz; do
    if [[ -e $downloads/$file ]]; then cmp "$file" "$downloads/$file"; else install -m644 "$file" "$downloads/$file"; fi
done
for file in "${indexes[@]}"; do
    install -m644 "$file" "$downloads/by-hash/SHA256/$(sha256sum "$file" | cut -d' ' -f1)"
done
install -m644 "${indexes[@]}" Release Release.gpg InRelease "$downloads/"

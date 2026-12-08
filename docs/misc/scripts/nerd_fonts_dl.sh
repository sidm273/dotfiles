#!/usr/bin/env bash
set -o errexit
set -o nounset
set -o pipefail
# Description: Downloads nerd-fonts along with licenses.
font_archive_name="JetBrainsMono.tar.xz"
font_url="https://github.com/ryanoasis/nerd-fonts/releases/latest/download/${font_archive_name}"
curl --fail --remote-name --location "$font_url"
tar --extract --xz --verbose --file "$font_archive_name"
# Remove non-ligature variants
rm --force -- *NL*.ttf
# Organize proportional and monospace variants
mkdir --parents propo mono
mv -- *Propo*.ttf propo/
mv -- *NerdFontMono-*.ttf mono/
# remove any stray fonts.
# Ignore unmatched globs when removing fonts
rm --force -- *.ttf
# Remove downloaded archive
rm --force -- "$font_archive_name"

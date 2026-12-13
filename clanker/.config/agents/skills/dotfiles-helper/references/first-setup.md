# Setup

The bootstrap examples use Bash because fish may not be installed yet on a new
machine.

## First time setup

### Manual download

This script is a rough template of how to setup from a source archive. Help the
user with their specific setup and walk them through how a symlink farm manager
works.

```bash
# Assuming you have downloaded the `dotfiles.tar.gz` to your `~/Downloads` directory.
# Download and extract the source code.
tar --extract --gzip --verbose --file ~/Downloads/dotfiles.tar.gz
# go to the directory you extracted. or move the extracted
# to the ~/dotfiles and cd into it.
cd ~/dotfiles
sh ~/dotfiles/docs/misc/scripts/lnko_dl.sh
# run this to see usage.
lnko --help
```

### Automated download

- A PAT setup is needed. Refer
  [Github Personal Access Token Setup](./github_pat_setup.md)

```bash
# DEMO script only. Needs to be modified for specific use case.
# strict mode
set -euo pipefail
# Set github_username
gh_uname="<your_github_username>"
cd $HOME
# The following will ask for PAT
gh auth login --git-protocol https --hostname github.com
# For clone
gh repo clone "$gh_uname/dotfiles"
```

## Download release

```sh
# For downloading releases
gh release --repo "$gh_uname/dotfiles" list
# To get the latest release tag name.
tag_name=$(gh release list --repo "$gh_uname/dotfiles" \
    --json tagName,isLatest \
    --jq '.[] | select(.isLatest) | .tagName')
mkdir binaries
gh release --repo "$gh_uname/dotfiles" download "$tag_name" --dir ./binaries
# Logout after usage.
gh auth logout --user "$gh_uname"
```

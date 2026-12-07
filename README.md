# dotfiles

A `$HOME` away from home.

## Instructions (For other humans)

- Welcome to my `$HOME`. This contains my personal set of _dotfiles_.
- All the content that is created by me is Licensed under MIT License.
- All the vendored content is usually cited and also contains the respective
  license.
- I use cuss words in code comments and docs without restraint. So, if you are a
  wimp, stop reading.

## Detailed instructions

All the instructions for humans and clankers are made available in
`clanker/.config/clanker/skills/dotfiles-helper/SKILL.md`. If set appropriately,
it should be autoloaded.

## Setup Notes

### Corporate remote setup

If your are in an organization with internal Gitlab/Bitbucket/Github, then after
configuring your SSH keys in the portal, to add the corporate remote do the
following.

- It will also disable accidental pushing to origin. (In addition to making PAT
  RO)

```bash
# strict mode
set -euo pipefail
# Set your corporate remote url here.
ecorp_remote="ecorp.forge.com"
username="turdle"
git remote --verbose add --tags zid_ecorp "git@$ecorp_remote:$username/dotfiles.git"
git remote set-url --push origin no-pushing
git push zid_ecorp
```

### Why Lnko?

lnko is a minimal stow alternative written in Lua and tiny. Eventually, I will
either replace it with a minimal shell/python script or get windows support
working. <https://github.com/Owloops/lnko/issues/6>

## Inbox

### Neovim download flow

TODO: Update steps.

```sh
# download the binary
wget https://github.com/neovim/neovim-releases/releases/tag/v0.12.7
# update checksum
# check the checksum
# copy nvim to artifarts and ~/.local/bin
# update plugins
nvim --headless "+Lazy! sync" +qa
# copy plugins for deployment
cp $XDG_DATA_HOME/nvim/lazy artifarts/nvim/
# bump the version in nvim/.config/nvim/lua/debug/version.lua
```

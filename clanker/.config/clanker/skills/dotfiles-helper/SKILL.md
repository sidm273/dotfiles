---
name: dotfiles-helper
description: >
    Repository-specific help for the user's ~/dotfiles: lnko/stow/symlink based
    dotfile linking, this repository's just recipes, its first-time setup, and
    its XDG compliant layout. Trigger only when the task explicitly concerns ~/dotfiles
    or the current repository is confirmed to be ~/dotfiles. Do not use for
    general repository structure, other dotfiles repositories, or generic
    Linux and sysadmin questions.
license: MIT
metadata:
  author: Sid L
  scope: "~/dotfiles only"
  tags: dotfiles, linux, sysadmin
compatibility: Requires just, either stow/lnko/symlink farm manager in user's `PATH`.
---

# dotfiles-helper

## Conventions

- All paths assume the `dotfiles` repository as the current working directory.
- The word **just** refers to the `just` task runner.
- This repository strongly follows
  [XDG Base Directory Specification](https://wiki.archlinux.org/title/XDG_Base_Directory)
- Respect user, directory, sub-directory level `.gitignore`.

## Prerequisites

- `just`, `lnko`/`stow` must be available in the user's `PATH`.
- If `lnko` is not available, `docs/misc/scripts/lnko_dl.sh` can be used for
  setup. On windows, recommend
  [winstow](https://github.com/MathiasCodes/winstow).
- Use `--dry-run` option initially and explain the output to the user. Once, the
  command is marked correct and matches user's expectations, you can run the
  actual command.
- Refer for [first time setup](./references/first-setup.md).

## Key locations

This repo is structured to be used with a symlink farm manager.

- Agent skills: `clanker/.config/clanker/skills/`.
- `docs/misc/scripts`: One off scripts.
- Personal project repositories exist in `gh_repos` if it exists as a symlink.

## Basic lnko usage

```bash
lnko --help
# Remove orphan symlinks
lnko clean
```

## Agent skills

- Inform the user if the agent's default directory for preloading skills is not
  symlinked to this directory.
- `lnko link clanker` links the Clanker configuration and skills.

## Scripts

All the key scripts are `just` recipes. If any command needs to be run more than
once help user creating and documenting it as a just recipe using the relevant
skills.

## Post Setup

- `docs/misc/justfile` contain additional post-setup recipes needed on newer
  machines, eg: build cache, merge resources etc. Each package has its own
  header to indicate the package to be linked before running the configuration
  commands and might require re-linking.

## References

- [stow](https://www.gnu.org/software/stow/).
- [lnko](https://github.com/luanvil/lnko)
- [winstow](https://github.com/MathiasCodes/winstow)

#!/usr/bin/env --split-string=uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#   "plumbum>=1.10.0",
#   "rich>=15.0.0",
# ]
# ///
################
# Created/Changed using: Claude Opus
# HUMAN VERIFICATION: LGTM
################

import hashlib
import pathlib
import tomllib

from plumbum import FG, local
from plumbum.cmd import chmod, gh, tar
from plumbum.commands.base import BoundCommand
from plumbum.machines import LocalCommand
from plumbum.path.utils import delete
from rich import print
from rich.traceback import install

install(show_locals=False)


def _gh_cmd_creator(pkgs: dict[str, dict[str, str]]):
    """Creates the gh commands in correct format.

    Parameters
    ----------
    pkgs: dict[str, dict[str, str]]
        A dictionary where the key is the package name and the value is a dictionary
        containing the version, pattern, output, and sha256 of the package.
        Usually loaded from a toml file.
    """
    gh_download: list[BoundCommand] = []
    for pkg_name, pkg_info in pkgs.items():
        gh_download.append(
            gh[
                "release",
                "--repo",
                pkg_name,
                "download",
                pkg_info["version"],
                "--clobber",
                "--pattern",
                str(pkg_info["pattern"]),
                "--output",
                pkg_info["output"],
            ]
        )
    return gh_download


def cmd_executor(cmds: list[LocalCommand]):
    """Executes the given commands in the foreground. Currently, no async since not worth it.

    Parameters
    ----------
    cmds: list[LocalCommand]
        A list of plumbum LocalCommand objects to be executed
    """
    for cmd in cmds:
        # print(cmd)
        # using in FG to see stdout.
        cmd & FG


def checksum_verifier(
    pkgs: dict[str, dict[str, str]], checksum_algo: str = "sha256"
):
    """Verifies the checksum of the downloaded files.

    If the checksum matches files are made executable.
    If the checksum does not match, the file is deleted.

    Parameters
    ----------
    pkgs: dict[str, dict[str, str]]
        A dictionary where the key is the package name and the value is a dictionary
        containing the version, pattern, output, and checksum of the package.
        Usually loaded from a toml file.
    """
    for pkg_name, pkg_info in pkgs.items():
        with pathlib.Path(pkg_info["output"]).open("rb") as f:
            digest = hashlib.file_digest(f, checksum_algo)
            if digest.hexdigest() == pkg_info["sha256"]:
                print(
                    f"[bold green]{checksum_algo.upper()} matches for "
                    f"{pkg_info['output']} from repository {pkg_name}. "
                    f"Making executable.[/bold green]"
                )
                if pkg_info["output"].endswith(".tar.gz"):
                    tar[
                        "--extract",
                        "--gzip",
                        "--verbose",
                        f"--file={pkg_info['output']}",
                        f"{pkg_info['output'].removesuffix('.tar.gz')}",
                    ]()
                print("Extracted the archive")
                delete(pkg_info["output"])
                chmod["u+x", pkg_info["output"].removesuffix(".tar.gz")]()

            else:
                print(
                    f"[bold red]{checksum_algo.upper()} mismatch for "
                    f"{pkg_info['output']}. "
                    f"Deleting file.[/bold red]"
                )
                delete(pkg_info["output"])


def main():
    print(f"CWD:{local.cwd}")
    with pathlib.Path("pacman.toml").open("rb") as f:
        pkgs = tomllib.load(f)

        gh_download: list[LocalCommand] = _gh_cmd_creator(pkgs)
        cmd_executor(gh_download)
        checksum_verifier(pkgs)


if __name__ == "__main__":
    main()

# @AGENT TODO: Also add a subcommand for this `mv zola /usr/local/bin/`

#!/usr/bin/env --split-string=uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#   "cyclopts",
#   "rich>=15.0.0",
#   "ghapi",
# ]
# ///
################
# Created/Changed using: Crush:GPT 6.1 Sol
# HUMAN VERIFICATION: LGTM
################

import asyncio
import hashlib
import pathlib
import subprocess
import tomllib
from fnmatch import fnmatch
from urllib.request import urlretrieve

from cyclopts import App
from ghapi.core import GhApi
from rich import print
from rich.traceback import install

install(show_locals=False)

app = App()


async def download_packages(pkgs: dict[str, dict[str, str]]) -> None:
    limit = asyncio.Semaphore(5)

    async def download(pkg_name: str, info: dict[str, str]) -> None:
        async with limit:
            owner, repo = pkg_name.split("/")
            api = GhApi(owner=owner, repo=repo)
            repos = api.repos  # ty: ignore[missing-attribute]

            release = await repos.get_release_by_tag(info["version"])
            assets = await repos.list_release_assets(release.id, per_page=100)
            asset = next(a for a in assets if fnmatch(a.name, info["pattern"]))

            await asyncio.to_thread(
                urlretrieve, asset.browser_download_url, info["output"]
            )

    await asyncio.gather(
        *(download(name, info) for name, info in pkgs.items())
    )


def checksum_verifier(
    pkgs: dict[str, dict[str, str]], checksum_algo: str = "sha256"
) -> None:
    """
    Verifies the checksum of the downloaded files.

    If the checksum matches, the downloaded file is left unchanged. If
    the checksum does not match, the file is deleted.

    Parameters
    ----------
    pkgs : dict[str, dict[str, str]]
        A dictionary where the key is the package name and the value is
        a dictionary containing the version, pattern, output, and
        checksum of the package. Usually loaded from a toml file.
    """
    for pkg_name, pkg_info in pkgs.items():
        with pathlib.Path(pkg_info["output"]).open("rb") as f:
            digest = hashlib.file_digest(f, checksum_algo)
            if digest.hexdigest() == pkg_info["sha256"]:
                print(
                    f"[bold green]{checksum_algo.upper()} matches for "
                    f"{pkg_info['output']} from repository {pkg_name}.[/bold green]"
                )

            else:
                print(
                    f"[bold red]{checksum_algo.upper()} mismatch for "
                    f"{pkg_info['output']}. "
                    f"Deleting file.[/bold red]"
                )
                pathlib.Path(pkg_info["output"]).unlink()


@app.default
def main(config: pathlib.Path = pathlib.Path("pacman.toml")) -> None:
    """
    Download release assets and verify their checksums using a TOML
    config.
    """
    print(f"CWD:{pathlib.Path.cwd()}")
    with config.open("rb") as f:
        pkgs = tomllib.load(f)

    asyncio.run(download_packages(pkgs))
    checksum_verifier(pkgs)


qa = App(name="qa")


@qa.command
def lint() -> None:
    """Check formatting, lint rules, and types for this script."""
    subprocess.run(["uvx", "ruff", "format", "--check", __file__], check=True)
    subprocess.run(["uvx", "ruff", "check", __file__], check=True)
    typecheck()


@qa.command
def format() -> None:
    """Format this script with Ruff."""
    subprocess.run(["uvx", "ruff", "format", __file__], check=True)


@qa.command
def docstr_format() -> None:
    """Format docstrings script with ``format-docstring``."""
    result = subprocess.run(
        ["uvx", "format-docstring", "--docstring-style", "numpy", __file__],
        check=False,
    )
    if result.returncode not in (0, 1):
        result.check_returncode()


@qa.command
def typecheck() -> None:
    """Check this script's types using its inline dependencies."""
    subprocess.run(
        [
            "uvx",
            "ty",
            "check",
            "--config",
            'project-manager.script="uv"',
            __file__,
        ],
        check=True,
    )


@qa.command
def complexity_lint() -> None:
    """
    Check this script's cognitive complexity and suggest refactors.
    """
    subprocess.run(
        ["uvx", "complexipy", "--suggest-refactors", __file__], check=True
    )


@qa.command()
def doctest() -> None:
    """Run this script's doctests and exit nonzero on failure."""
    import doctest

    raise SystemExit(bool(doctest.testmod().failed))


app.command(qa)


if __name__ == "__main__":
    app()

# @AGENT TODO: Also add a subcommand for this `mv zola /usr/local/bin/`

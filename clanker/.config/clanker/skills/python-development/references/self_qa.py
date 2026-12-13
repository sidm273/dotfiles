#!/usr/bin/env --split-string=uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#   "cyclopts",
# ]
# ///
"""
Simple example script for self QA.

Include this in standalone python scripts **verbatim** to self contain QA
checks if requested. When included, the only change you can make is to register
these commands under the main app's ``qa`` subcommand, instead of combining
them in a single function.
"""

import subprocess

from cyclopts import App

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
    """Check this script's cognitive complexity and suggest refactors."""
    subprocess.run(
        ["uvx", "complexipy", "--suggest-refactors", __file__], check=True
    )


@qa.command()
def doctest() -> None:
    """Run this script's doctests and exit nonzero on failure."""
    import doctest

    raise SystemExit(bool(doctest.testmod().failed))


if __name__ == "__main__":
    qa()

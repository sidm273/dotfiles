#!/usr/bin/env --split-string=uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#   "cyclopts",
# ]
# ///
"""Simple example script for self QA.

Include this in standalone python scripts to self contain commands for code quality,
format, lint etc.
"""

import subprocess

from cyclopts import App

qa = App(name="qa")


@qa.command
def lint():
    subprocess.run(["uvx", "ruff", "format", "--check", __file__], check=True)
    subprocess.run(["uvx", "ruff", "check", __file__], check=True)
    typecheck()


@qa.command
def format():
    subprocess.run(["uvx", "ruff", "format", __file__], check=True)


@qa.command
def typecheck():
    subprocess.run(["uvx", "ty", "check", __file__], check=True)


@qa.command
def complexity_lint():
    subprocess.run(
        ["uvx", "complexipy", "--suggest-refactors", __file__], check=True
    )


@qa.command()
def doctest():
    import doctest

    doctest.testmod()


if __name__ == "__main__":
    qa()

#!/usr/bin/env --split-string=uv run --script
################
# Created/Changed using: Codex (GPT-6)
# TODO: HUMAN VERIFICATION PENDING :FIXME
################
# /// script
# requires-python = ">=3.14"
# dependencies = ["cyclopts", "plumbum", "pydantic>=2", "pyperclip", "rich"]
# ///
r"""
Transfer UTF-8 files with SHA-256 verification and LF line endings.

For a directory, start the sender first. Press Enter on the sender after
each paste, then on the receiver after each copy. Use n to stop.

Examples
--------
- uv run file_clip_recursive.py to-clip notes.txt
- uv run file_clip_recursive.py to-clip src/
- uv run file_clip_recursive.py from-clip incoming/ -r
- uv run file_clip_recursive.py qa lint

>>> checksum = sha256(b"hi\n").hexdigest()
>>> _parse_clipboard(
...     f"FILE=a\r\nSHA256={checksum}\r\n===CONTENTS===\r\nhi\r\n"
... )
('a', 'hi\n')

Notes
-----
- Author: Sid
- License: MIT
"""

from hashlib import sha256
from pathlib import Path
from typing import Annotated

import pyperclip as clip
from cyclopts import App, Parameter
from pydantic import DirectoryPath, FilePath, NewPath, validate_call
from rich.console import Console
from rich.prompt import Confirm

app = App(help=__doc__)
console = Console(markup=False, highlight=False)


def _copy_file(path: Path, base_dir: Path, debug: bool) -> bool:
    """Copy a regular UTF-8 file. Skip links and binary files."""
    if not path.is_file(follow_symlinks=False):
        return False
    try:
        contents = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        console.print(f"Skipping non-UTF-8 file {path}")
        return False
    if "\0" in contents:
        console.print(f"Skipping binary file {path}")
        return False
    relative_path = path.relative_to(base_dir).as_posix()
    checksum = sha256(contents.encode()).hexdigest()
    clip_text = (
        f"FILE={relative_path}\nSHA256={checksum}\n===CONTENTS===\n{contents}"
    )
    clip.copy(clip_text)
    console.print(repr(clip_text) if debug else f"Copied {relative_path}")
    return True


def _copy_tree(base_dir: Path, debug: bool) -> bool:
    """Pause after each copy and report whether any file was copied."""
    copied = False
    for path in sorted(base_dir.rglob("*")):
        if not _copy_file(path, base_dir, debug):
            continue
        copied = True
        if not Confirm.ask("Continue after pasting?", default=True):
            break
    return copied


@app.command
@validate_call
def to_clip(file_path: FilePath | DirectoryPath, debug: bool = False) -> None:
    """Copy a file or walk a directory one text file at a time."""
    if file_path.is_dir(follow_symlinks=False):
        copied = _copy_tree(file_path, debug)
    else:
        copied = _copy_file(file_path, file_path.parent, debug)
    if not copied:
        message = "No text files copied. Clipboard unchanged."
        raise ValueError(message)


def _parse_clipboard(clip_text: str) -> tuple[str, str]:
    """Verify the checksum after normalizing line endings."""
    clip_text = clip_text.replace("\r\n", "\n").replace("\r", "\n")
    header, checksum, separator, contents = clip_text.split("\n", 3)
    if not header.startswith("FILE=") or separator != "===CONTENTS===":
        message = "Invalid clipboard header"
        raise ValueError(message)
    if checksum != "SHA256=" + sha256(contents.encode()).hexdigest():
        message = "SHA256 mismatch"
        raise ValueError(message)
    return header.removeprefix("FILE="), contents


def _paste_file(
    clip_text: str, directory: Path, verify: bool, debug: bool
) -> None:
    """Restore one file under the selected directory."""
    relative_path, contents = (
        _parse_clipboard(clip_text)
        if verify
        else ("pasted_file.txt", clip_text)
    )
    base_dir = directory.resolve()
    dest_path = base_dir / relative_path
    if (
        directory.is_symlink()
        or not dest_path.is_relative_to(base_dir)
        or dest_path.resolve() != dest_path
    ):
        message = (
            f"Refusing symlink or path outside destination: {relative_path}"
        )
        raise ValueError(message)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text(contents, encoding="utf-8", newline="")
    console.print(repr(clip_text) if debug else f"Pasted {dest_path}")


@app.command
@validate_call
def from_clip(
    dir_path: DirectoryPath | NewPath = Path(),
    verify: Annotated[bool, Parameter(alias="--check")] = True,
    debug: bool = False,
    *,
    recursive: Annotated[bool, Parameter(alias="-r")] = False,
) -> None:
    """Paste once or use -r to repeat. Use --no-verify for raw text."""
    clip_text = clip.paste()
    _paste_file(clip_text, dir_path, verify, debug)
    while recursive and verify and Confirm.ask("Paste next?", default=True):
        new_clip_text = clip.paste()
        if new_clip_text != clip_text:
            _paste_file(new_clip_text, dir_path, verify, debug)
            clip_text = new_clip_text


# Adapted from python-development/references/self_qa.py.
qa = App(name="qa")
app.command(qa)


def _uvx(*args: str, ok: tuple[int, ...] = (0,)) -> None:
    """Run a QA tool on this script and forward failures."""
    from plumbum import FG, ProcessExecutionError, local

    try:
        local["uvx"][*args, __file__] & FG(ok)
    except ProcessExecutionError as error:
        raise SystemExit(error.retcode) from error


@qa.command
def lint() -> None:
    """Check formatting, lint rules and types."""
    _uvx("ruff", "format", "--check")
    _uvx("ruff", "check")
    typecheck()


@qa.command(name="format")
def format_code() -> None:
    """Format this script with Ruff."""
    _uvx("ruff", "format")


@qa.command
def docstr_format() -> None:
    """Format NumPy-style docstrings."""
    _uvx("format-docstring", "--docstring-style", "numpy", ok=(0, 1))


@qa.command
def typecheck() -> None:
    """Check types using the script's inline dependencies."""
    _uvx("ty", "check", "--config", 'project-manager.script="uv"')


@qa.command
def complexity_lint() -> None:
    """Enforce the repository's complexity limit."""
    _uvx("complexipy", "--max-complexity-allowed", "5", "--suggest-refactors")


@qa.command(name="doctest")
def run_doctests() -> None:
    """Run docstring examples."""
    import doctest

    raise SystemExit(bool(doctest.testmod().failed))


if __name__ == "__main__":
    try:
        app()
    except (OSError, ValueError, clip.PyperclipException) as error:
        raise SystemExit(str(error)) from error
    except (EOFError, KeyboardInterrupt):
        raise SystemExit(130) from None

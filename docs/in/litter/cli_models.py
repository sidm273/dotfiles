#!/usr/bin/env --split-string=uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#   "pydantic>=2",
#   "pydantic-settings",
#   "cyclopts",
#   "boltons",
#   "rich",
#   "plumbum",
# ]
# ///
################
# Created/Changed using: Crush (glm-5.3-flash)
# HUMAN VERIFICATION: LGTM
################
"""Typed CLI tool models, serialized with pydantic.

Build validated argument lists for release download, list, and view. Execution,
checksum verification, and executable permissions belong to the caller.

Examples
--------
>>> command = GhReleaseDownload(tag="v1", pattern=["*.deb"], directory="build")
>>> command.to_argv()
['gh', 'release', 'download', 'v1', '--dir', 'build', '--pattern', '*.deb']

Execute with subprocess when ready::

    import subprocess

    subprocess.run(command.to_argv(), check=True)

References
----------
https://docs.pydantic.dev/latest/concepts/pydantic_settings/#cli-serialization
"""

import subprocess
from pathlib import Path
from typing import ClassVar, Literal

from cyclopts import App
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FilePath,
    PositiveInt,
)
from pydantic_settings import CliApp, CliPositionalArg

app = App()


class CliModel(BaseModel):
    """Share flag formatting; leave command execution to the caller.

    Notes
    -----
    Set command words with a ``ClassVar`` so they stay out of model fields.
    Name flags with ``Field(alias=...)``; serialization aliases are ignored by
    ``CliApp.serialize``. Underscores become hyphens, booleans are bare flags,
    and lists repeat their flag. Values equal to declared defaults are omitted,
    even when explicitly supplied. Use ``None`` for optional list defaults.
    Document fields with attribute docstrings; they double as descriptions.
    """

    model_config = ConfigDict(
        use_attribute_docstrings=True,
        populate_by_name=True,
    )
    command: ClassVar[tuple[str, ...]]

    def to_argv(self) -> list[str]:
        """Serialize positional arguments first, followed by flags.

        Returns
        -------
        list[str]
            Arguments for shell-less subprocess execution.
        """
        return [
            *self.command,
            *CliApp.serialize(
                self, list_style="argparse", positionals_first=True
            ),
        ]


class GhReleaseDownload(CliModel):
    """Arguments for gh release download.

    Examples
    --------
    >>> GhReleaseDownload(tag="v1", directory="build", clobber=True).to_argv()
    ['gh', 'release', 'download', 'v1', '--dir', 'build', '--clobber']
    >>> GhReleaseDownload(output="-", pattern=["*.deb", "*.rpm"]).to_argv()
    ['gh', 'release', 'download', '--output', '-', '--pattern', '*.deb', '--pattern', '*.rpm']

    Notes
    -----
    ``tag=None`` selects the latest release; then ``gh`` requires a pattern or
    archive. ``output="-"`` selects stdout. Option conflicts are left to
    ``gh`` itself.
    """

    command: ClassVar[tuple[str, ...]] = ("gh", "release", "download")

    tag: CliPositionalArg[str | None] = None
    """Optional release tag."""
    repo: str | None = None
    """Repository in [HOST/]OWNER/REPO format."""
    directory: str | None = Field(default=None, alias="dir")
    """Download directory."""
    output: str | None = None
    """File to write a single asset to."""
    pattern: list[str] | None = None
    """Asset glob patterns."""
    archive: Literal["zip", "tar.gz"] | None = None
    """Source code archive format."""
    clobber: bool = False
    """Overwrite existing files of the same name."""
    skip_existing: bool = False
    """Skip downloading when files of the same name exist."""


class GhReleaseList(CliModel):
    """Arguments for gh release list.

    Examples
    --------
    >>> GhReleaseList(limit=10, order="asc").to_argv()
    ['gh', 'release', 'list', '--limit', '10', '--order', 'asc']
    >>> GhReleaseList(
    ...     exclude_drafts=True, json_fields="tagName,isLatest"
    ... ).to_argv()
    ['gh', 'release', 'list', '--exclude-drafts', '--json', 'tagName,isLatest']

    Notes
    -----
    ``limit`` must be positive. ``json_fields`` takes a comma-separated string.
    """

    command: ClassVar[tuple[str, ...]] = ("gh", "release", "list")

    repo: str | None = None
    """Repository in [HOST/]OWNER/REPO format."""
    limit: PositiveInt = Field(default=30)
    """Maximum number of items to fetch."""
    order: Literal["asc", "desc"] = "desc"
    """Order of releases returned."""
    exclude_drafts: bool = False
    """Exclude draft releases."""
    exclude_pre_releases: bool = False
    """Exclude pre-releases."""
    json_fields: str | None = Field(default=None, alias="json")
    """Comma-separated JSON fields."""
    jq: str | None = None
    """jq expression to filter JSON output."""
    template: str | None = None
    """Go template to format JSON output."""


class GhReleaseView(CliModel):
    """Arguments for gh release view.

    Examples
    --------
    >>> GhReleaseView(tag="v1", web=True).to_argv()
    ['gh', 'release', 'view', 'v1', '--web']
    >>> GhReleaseView(json_fields="tagName,assets", jq=".name").to_argv()
    ['gh', 'release', 'view', '--json', 'tagName,assets', '--jq', '.name']

    Notes
    -----
    ``tag=None`` selects the latest release. ``json_fields`` takes a
    comma-separated string.
    """

    command: ClassVar[tuple[str, ...]] = ("gh", "release", "view")

    tag: CliPositionalArg[str | None] = None
    """Optional release tag."""
    repo: str | None = None
    """Repository in [HOST/]OWNER/REPO format."""
    json_fields: str | None = Field(default=None, alias="json")
    """Comma-separated JSON fields."""
    jq: str | None = None
    """jq expression to filter JSON output."""
    template: str | None = None
    """Go template to format JSON output."""
    web: bool = False
    """Open the release in the browser."""


class UvRunScript(CliModel):
    """Arguments for uv run --script.

    Examples
    --------
    >>> UvRunScript(script=Path("build_marimo.py")).to_argv()
    ['uv', 'run', '--script', 'build_marimo.py']

    Notes
    -----
    ``--script`` is fixed for PEP 723 scripts; their own arguments are not
    modeled.
    """

    command: ClassVar[tuple[str, ...]] = ("uv", "run", "--script")

    script: CliPositionalArg[FilePath]
    """Script to run; may carry PEP 723 metadata."""


class MarimoExportHtmlWasm(CliModel):
    """Arguments for exporting marimo notebooks as html-wasm via uvx.

    Examples
    --------
    >>> MarimoExportHtmlWasm(
    ...     notebook=Path("build_marimo.py"),
    ...     output=Path("_site"),
    ...     mode="edit",
    ... ).to_argv()
    ['uvx', 'marimo', 'export', 'html-wasm', '--sandbox', 'build_marimo.py', '--output', '_site', '--mode', 'edit']
    >>> MarimoExportHtmlWasm(
    ...     notebook=Path("build_marimo.py"),
    ...     output=Path("_site"),
    ...     mode="run",
    ...     show_code=True,
    ...     execute=True,
    ...     single_file=True,
    ... ).to_argv()
    ['uvx', 'marimo', 'export', 'html-wasm', '--sandbox', 'build_marimo.py', '--output', '_site', '--mode', 'run', '--show-code', '--execute', '--single-file']
    """

    command: ClassVar[tuple[str, ...]] = (
        "uvx",
        "marimo",
        "export",
        "html-wasm",
        "--sandbox",
    )

    notebook: CliPositionalArg[FilePath]
    """Notebook to export."""
    output: Path
    """Output directory or HTML file."""
    mode: Literal["edit", "run"]
    """Exported notebook editing mode."""
    show_code: bool = False
    """Show the notebook code."""
    execute: bool = False
    """Execute before export and embed outputs."""
    single_file: bool = False
    """Export one HTML file with CDN assets."""


@app.command
def lint():
    subprocess.run(["uvx", "ruff", "format", "--check", __file__], check=True)
    subprocess.run(["uvx", "ruff", "check", __file__], check=True)
    typecheck()


@app.command
def format():
    subprocess.run(["uvx", "ruff", "format", __file__], check=True)


@app.command
def typecheck():
    subprocess.run(["uvx", "ty", "check", __file__], check=True)


@app.command
def doctest():
    import doctest

    doctest.testmod()


if __name__ == "__main__":
    app()

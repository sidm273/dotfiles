#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["cyclopts>=3", "pypdf>=5"]
# ///
################
# Created/Changed using: Claude (Sonnet 5) via Claude Code
# Basic HUMAN VERIFICATION done.
################
"""Batch-trim margin chrome (browser / Gmail print headers and footers) from PDFs.

The trim is done by shrinking each page's CropBox and MediaBox inward by a fixed
number of points per edge. Nothing is re-rendered and the text layer is copied
through untouched, so the output stays selectable and searchable -- only the
visible/printable window gets narrower.

Run standalone with uv (deps are declared inline, PEP 723):

    uv run crop_pdf_margins.py --top 60 --bottom 60
    uv run crop_pdf_margins.py one.pdf two.pdf
    uv run crop_pdf_margins.py --apply         # replace originals, keeping a
                                               # copy under ./_originals/

With no file arguments it processes every ``*.pdf`` in the current directory
(trimming a clean PDF just shaves white margin, so that is harmless).
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter
from pypdf import PdfReader, PdfWriter
from pypdf.generic import FloatObject, RectangleObject

DEFAULT_GLOB = "*.pdf"

app = App(
    name="crop-pdf-margins",
    help="Trim header/footer print chrome off PDFs by shrinking the page box.",
)


def _clamp(value: float, low: float, high: float) -> float:
    """Return ``value`` confined to the inclusive ``[low, high]`` range."""
    return max(low, min(value, high))


def crop_file(
    src: Path,
    dest: Path,
    *,
    top: float,
    bottom: float,
    left: float,
    right: float,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Write a margin-trimmed copy of ``src`` to ``dest``.

    Each edge is moved inward by the matching argument (in points, 72 pt = 1 in),
    never past the opposite edge. Both CropBox and MediaBox are set to the trimmed
    rectangle so every viewer honours it. Returns ``(original_wh, new_wh)`` taken
    from the first page, for reporting.
    """
    reader = PdfReader(src)
    writer = PdfWriter()
    original_wh = (0.0, 0.0)
    new_wh = (0.0, 0.0)

    for index, page in enumerate(reader.pages):
        box = page.mediabox
        m_left, m_bottom = float(box.left), float(box.bottom)
        m_right, m_top = float(box.right), float(box.top)

        new_left = _clamp(m_left + left, m_left, m_right)
        new_right = _clamp(m_right - right, new_left, m_right)
        new_bottom = _clamp(m_bottom + bottom, m_bottom, m_top)
        new_top = _clamp(m_top - top, new_bottom, m_top)

        rect = RectangleObject(
            (
                FloatObject(new_left),
                FloatObject(new_bottom),
                FloatObject(new_right),
                FloatObject(new_top),
            )
        )
        page.cropbox = rect
        page.mediabox = rect
        writer.add_page(page)

        if index == 0:
            original_wh = (m_right - m_left, m_top - m_bottom)
            new_wh = (new_right - new_left, new_top - new_bottom)

    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as handle:
        writer.write(handle)
    return original_wh, new_wh


def _resolve_targets(files: list[Path] | None) -> list[Path]:
    """Return the PDF paths to process: the given ones, or ``./2026-*.pdf``."""
    candidates = files or sorted(Path.cwd().glob(DEFAULT_GLOB))
    targets = [
        p for p in candidates if p.suffix.lower() == ".pdf" and p.is_file()
    ]
    if not targets:
        raise SystemExit(
            "no PDF files matched "
            + (
                ", ".join(str(f) for f in files)
                if files
                else f"./{DEFAULT_GLOB}"
            )
        )
    return targets


@app.default
def main(
    files: Annotated[
        list[Path] | None,
        Parameter(help=f"PDFs to crop (default: ./{DEFAULT_GLOB})"),
    ] = None,
    *,
    top: Annotated[
        float, Parameter(help="points to trim off the top edge")
    ] = 45.0,
    bottom: Annotated[
        float, Parameter(help="points to trim off the bottom edge")
    ] = 45.0,
    left: Annotated[
        float, Parameter(help="points to trim off the left edge")
    ] = 0.0,
    right: Annotated[
        float, Parameter(help="points to trim off the right edge")
    ] = 0.0,
    outdir: Annotated[
        Path, Parameter(help="directory for the trimmed copies")
    ] = Path("_cropped"),
    apply: Annotated[
        bool,
        Parameter(
            help="replace the originals in place, keeping a copy under ./_originals/"
        ),
    ] = False,
) -> None:
    """Trim ``top``/``bottom``/``left``/``right`` points off every page of each PDF.

    Without ``--apply`` the results are written to ``outdir`` for review. With
    ``--apply`` each original is copied to ``./_originals/`` (unless already
    there) and then overwritten with its trimmed version.
    """
    targets = _resolve_targets(files)
    print(
        f"trimming  top={top} bottom={bottom} left={left} right={right} (pts)"
    )

    produced: list[tuple[Path, Path]] = []
    for src in targets:
        dest = outdir / src.name
        (ow, oh), (nw, nh) = crop_file(
            src, dest, top=top, bottom=bottom, left=left, right=right
        )
        print(f"  {src.name}: {ow:g}x{oh:g} -> {nw:g}x{nh:g}")
        produced.append((src, dest))

    if not apply:
        print(f"\ndone -> {outdir}/   (review, then re-run with --apply)")
        return

    backup = Path("_originals")
    backup.mkdir(exist_ok=True)
    for src, dest in produced:
        stored = backup / src.name
        if not stored.exists():
            stored.write_bytes(src.read_bytes())
        src.write_bytes(dest.read_bytes())
        dest.unlink()
    if outdir.is_dir() and not any(outdir.iterdir()):
        outdir.rmdir()
    print(
        f"\napplied. originals kept in {backup}/  (restore: cp {backup}/*.pdf .)"
    )


if __name__ == "__main__":
    app()

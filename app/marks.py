"""Typographic marks for the Swiss Report treatment.

Three devices that give a page its identity without carrying
information the interface has not already stated: a modular grid mark
(the International Style's own motif), a tracked meta rule under the
masthead, and the file serial that ties a screenshot to its seed.

Marks are deterministic for given parameters, so a test can assert exact
structure and a screenshot stays stable. Text passed to them is
HTML-escaped.
"""

from html import escape as _escape

from theme import ACCENT, INK

DEFAULT_MARK_SIZE = 116
DEFAULT_CELLS = 4
DEFAULT_RED_INDEX = 5


def grid_mark(size: int = DEFAULT_MARK_SIZE, cells: int = DEFAULT_CELLS,
              red_index: int = DEFAULT_RED_INDEX,
              ink: str = INK, red: str = ACCENT) -> str:
    """A modular grid of squares with one cell struck in signal red.

    The unit square repeated on a strict grid, with a single red field,
    is the signature device of the International Typographic Style. The
    red cell is chosen by the caller, so a scenario seed can select its
    own mark and a screenshot remains traceable.
    """
    if size < 32:
        raise ValueError("grid mark must be at least 32px")
    if cells < 2:
        raise ValueError("a grid needs at least 2 cells per side")
    if not 0 <= red_index < cells * cells:
        raise ValueError("red_index must name a cell inside the grid")
    step = size / cells
    body = []
    for index in range(cells * cells):
        row, col = divmod(index, cells)
        x = col * step
        y = row * step
        fill = red if index == red_index else "none"
        body.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" '
            f'width="{step:.1f}" height="{step:.1f}" '
            f'fill="{fill}" stroke="{ink}" stroke-width="1"/>'
        )
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        f'aria-hidden="true" focusable="false">'
        + "".join(body)
        + "</svg>"
    )


def mark_for_seed(seed: int | None,
                  size: int = DEFAULT_MARK_SIZE) -> str:
    """The grid mark with its red cell chosen by the scenario seed.

    Each seed gets its own mark, so a screenshot carries a quiet
    signature of the scenario that produced it.
    """
    cells = DEFAULT_CELLS
    red_index = (
        DEFAULT_RED_INDEX if seed is None else seed % (cells * cells)
    )
    return grid_mark(size=size, cells=cells, red_index=red_index)


def meta_rule(items: tuple[str, ...], class_name: str = "moneta-meta") -> str:
    """A tracked meta line of small-caps labels split by red bullets.

    Sits under the masthead rule as the page's caption line. Every item
    is escaped; the bullets are decorative spans so a screen reader reads
    the labels only.
    """
    if not items:
        raise ValueError("a meta rule needs at least one item")
    sep = f'</span><span class="{class_name}-sep">·</span>'
    sep += f'<span class="{class_name}-item">'
    body = sep.join(_escape(item) for item in items)
    return (
        f'<div class="{class_name}"><span class="{class_name}-item">'
        + body
        + "</span></div>"
    )


def serial_number(seed: int) -> str:
    """Deterministic file serial for a scenario seed.

    Printed in the masthead so every screenshot of the app is traceable
    to the scenario that produced it.
    """
    if seed < 0:
        raise ValueError("seed must be non-negative")
    return f"File No. MONETA/P2/{seed:05d}"

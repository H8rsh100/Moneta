"""Tests for the typographic marks.

Marks are deterministic for given parameters, so a screenshot stays
stable between runs and a test can assert exact structure.
"""

import re

import pytest

from marks import grid_mark, meta_rule, serial_number
from theme import ACCENT


def test_mark_is_self_contained_svg():
    svg = grid_mark(size=132, cells=4)
    assert svg.startswith("<svg")
    assert svg.endswith("</svg>")
    assert 'aria-hidden="true"' in svg


def test_mark_draws_one_rect_per_cell():
    svg = grid_mark(size=116, cells=4)
    rects = re.findall(r"<rect", svg)
    assert len(rects) == 16
    assert svg.count(f'fill="{ACCENT}"') == 1  # exactly one red field


def test_mark_is_deterministic():
    assert grid_mark(size=96, cells=3) == grid_mark(size=96, cells=3)


def test_mark_red_cell_follows_the_index():
    first = grid_mark(size=96, cells=3, red_index=0)
    last = grid_mark(size=96, cells=3, red_index=8)
    assert first.index(f'fill="{ACCENT}"') < first.index('fill="none"')
    assert last.rindex(f'fill="{ACCENT}"') > last.rindex('fill="none"')


def test_mark_rejects_absurd_dimensions():
    with pytest.raises(ValueError):
        grid_mark(size=8)
    with pytest.raises(ValueError):
        grid_mark(cells=1)
    with pytest.raises(ValueError):
        grid_mark(cells=2, red_index=4)


def test_meta_rule_is_a_tracked_line_of_items():
    html = meta_rule(("Process 2", "Synthetic data only"))
    assert html.startswith('<div class="moneta-meta">')
    assert html.count('class="moneta-meta-item"') == 2
    assert "moneta-meta-sep" in html
    assert "Process 2" in html


def test_meta_rule_escapes_content():
    html = meta_rule(("<script>alert('x')</script>",))
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_meta_rule_rejects_an_empty_line():
    with pytest.raises(ValueError):
        meta_rule(())


def test_serial_number_carries_project_identity():
    assert serial_number(0) == "File No. MONETA/P2/00000"
    assert serial_number(42) == "File No. MONETA/P2/00042"


def test_serial_number_rejects_a_negative_seed():
    with pytest.raises(ValueError):
        serial_number(-1)

"""Tests for shared rendering components."""

from components import state_chip
from theme import STATE_ATTRIBUTED, STATE_DISPUTED, STATE_PRO_RATA


def test_chip_renders_known_label_with_state_colours():
    html = state_chip("reasonably attributed")
    assert STATE_ATTRIBUTED.fg in html
    assert STATE_ATTRIBUTED.bg in html
    assert STATE_ATTRIBUTED.label in html
    assert "moneta-chip" in html


def test_chip_renders_pro_rata_label():
    html = state_chip("commingled - pro-rata")
    assert STATE_PRO_RATA.fg in html
    assert STATE_PRO_RATA.bg in html


def test_chip_accepts_typographic_dash_variant():
    html = state_chip("Commingled — Pro-Rata")
    assert STATE_PRO_RATA.bg in html
    assert STATE_PRO_RATA.label in html


def test_unknown_label_keeps_its_text_with_disputed_treatment():
    """A future engine label must render visibly, not bare."""
    html = state_chip("some future label")
    assert "some future label" in html
    assert STATE_DISPUTED.bg in html
    assert STATE_DISPUTED.fg in html


def test_chip_escapes_html_in_labels():
    html = state_chip("<script>alert('x')</script>")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html

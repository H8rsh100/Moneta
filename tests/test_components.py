"""Tests for shared rendering components."""

import dataclasses

from components import claimant_card, state_chip
from moneta.attribution import Attribution
from theme import (
    STATE_ATTRIBUTED,
    STATE_DISPUTED,
    STATE_PRO_RATA,
)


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


def _sample_share() -> Attribution:
    return Attribution(
        claimant="VICTIM-01",
        disputed_paise=5_000_000,
        hold_paise=5_000_000,
        share_paise=4_069_508,
        label="commingled - pro-rata",
        reason="Funds from different victims are commingled, so the balance "
               "is distributed pro rata across verified claims.",
        notes=("Pro-rata share exceeds the amount held against this "
               "complaint.",),
    )


def test_card_shares_never_appear_bare():
    """The share must sit beside its label, reason and claim figures."""
    html = claimant_card(_sample_share())
    assert "₹40,695.08" in html
    assert STATE_PRO_RATA.label in html  # chip carries the SOP label
    assert "Claimed ₹50,000.00" in html
    assert "commingled" in html.lower() or "pro rata" in html.lower()
    assert "VICTIM-01" in html


def test_card_renders_reason_and_notes():
    html = claimant_card(_sample_share())
    assert "distributed pro rata" in html
    assert "exceeds the amount held" in html
    assert STATE_DISPUTED.bg in html  # notes use the caveat treatment


def test_card_escapes_content():
    share = dataclasses.replace(
        _sample_share(), claimant="<img onerror=alert(1)>"
    )
    html = claimant_card(share)
    assert "<img" not in html
    assert "&lt;img" in html

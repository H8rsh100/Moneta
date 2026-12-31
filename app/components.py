"""Shared rendering helpers for the application views."""

from html import escape

from moneta.money import format_inr
from theme import (
    FONT_SIZE_SMALL,
    RADIUS_PILL,
    WEIGHT_MEDIUM,
    is_known_label,
    state_for_label,
)


def inr(paise: int) -> str:
    """Display formatting: engine output uses 'Rs'; the UI renders the
    rupee glyph."""
    return format_inr(paise).replace("Rs ", "₹", 1)


def state_chip(label: str) -> str:
    """Render an engine label as a coloured state chip.

    Known labels use their palette wording; unknown labels keep their own
    text but take the disputed treatment, so a future label is always
    visible and never bare. Text is HTML-escaped.
    """
    tokens = state_for_label(label)
    display = tokens.label if is_known_label(label) else label
    return (
        '<span class="moneta-chip" style="'
        "display:inline-block;"
        f"padding:2px 10px;"
        f"border-radius:{RADIUS_PILL};"
        f"background:{tokens.bg};"
        f"color:{tokens.fg};"
        f"border:1px solid {tokens.accent};"
        f"font-size:{FONT_SIZE_SMALL};"
        f"font-weight:{WEIGHT_MEDIUM};"
        "white-space:nowrap;">"
        f"{escape(display)}"
        "</span>"
    )

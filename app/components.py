"""Shared rendering helpers for the application views."""

from moneta.money import format_inr


def inr(paise: int) -> str:
    """Display formatting: engine output uses 'Rs'; the UI renders the
    rupee glyph."""
    return format_inr(paise).replace("Rs ", "₹", 1)

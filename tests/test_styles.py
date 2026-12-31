"""Tests for the injected stylesheet.

The stylesheet carries the interface's accessibility commitments; these
tests hold it to them rather than leaving them to review.
"""

import styles

css = styles.css()


def test_focus_ring_is_declared_for_keyboard_navigation():
    assert ":focus-visible" in css
    assert "outline: 3px solid" in css


def test_reduced_motion_preference_is_honoured():
    assert "prefers-reduced-motion: reduce" in css
    assert "animation-duration: 0.01ms" in css


def test_forced_colors_mode_restores_component_borders():
    assert "forced-colors: active" in css
    assert "CanvasText" in css


def test_stylesheet_is_wrapped_in_a_style_element():
    assert css.lstrip().startswith("<style>")
    assert css.rstrip().endswith("</style>")


def test_no_unescaped_braces_leak_from_f_strings():
    """A stray single-brace would break CSS parsing silently."""
    body = css[len("<style>") : -len("</style>")]
    # Balanced braces only: every { must have a matching }.
    assert body.count("{") == body.count("}")

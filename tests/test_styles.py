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


def test_web_fonts_are_imported_first():
    """@import must precede every real rule or browsers drop it."""
    body = css[len("<style>") :].lstrip()
    import_at = body.index("@import")
    root_at = body.index(":root")
    assert import_at < root_at
    assert "Archivo" in body
    assert "IBM+Plex+Mono" in body


def test_headings_use_the_grotesque_family():
    """Headings are set in the same grotesque as the body, heavier."""
    assert ".stApp h1, .stApp h2, .stApp h3" in css
    assert '"Archivo"' in css


def test_corners_are_square_and_shadows_absent():
    """The International Style refuses rounded corners and soft shadows."""
    assert "--radius: 0px" in css
    assert "box-shadow" not in css


def test_figures_use_tabular_numerals():
    """Money columns must align on the digit."""
    assert "font-feature-settings" in css
    assert '"tnum"' in css


def test_tables_render_as_ruled_ledger():
    """Data tables take the ledger treatment: mono header, ruled rows."""
    assert '[data-testid="stDataFrame"] thead tr th' in css
    assert "border-bottom: 2px solid" in css
    assert "nth-child(even)" in css  # zebra banding for wide rows


def test_no_unescaped_braces_leak_from_f_strings():
    """A stray single-brace would break CSS parsing silently."""
    body = css[len("<style>") : -len("</style>")]
    # Balanced braces only: every { must have a matching }.
    assert body.count("{") == body.count("}")

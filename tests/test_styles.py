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
    # Headers and cells wrap, so a five-column table fits without
    # pushing the reader into a horizontal scroll.
    start = css.index('[data-testid="stDataFrame"] thead tr th')
    assert "white-space: normal" in css[start : css.index("}", start)]


def test_headline_figures_hang_from_their_own_rule():
    """Each figure is ruled from the top and set on the six-unit grid."""
    assert ".moneta-figures" in css
    assert "grid-template-columns: repeat(6, minmax(0, 1fr))" in css
    assert ".moneta-figure-value" in css
    assert "font-feature-settings" in css  # money aligns on the digit


def test_figure_strip_reflows_on_narrow_viewports():
    """Below 900px the strip falls back to two single-unit columns."""
    assert "@media (max-width: 900px)" in css
    assert "grid-column: span 1 !important" in css


def test_navigation_wraps_rather_than_scrolling():
    """Every section label stays on screen instead of scrolling away."""
    assert '[role="tablist"]' in css
    assert "flex-wrap: wrap" in css
    assert "overflow: visible" in css


def test_section_numerals_follow_the_active_tab():
    """The ghost numeral is read from the marker of the visible panel."""
    assert 'content: "01"' in css
    assert ':has(' in css
    assert '[role="tabpanel"]:not([hidden])' in css
    for number in ("02", "03", "04", "05"):
        assert f'.moneta-section[data-section="{number}"]' in css
        assert f'content: "{number}"' in css


def test_contents_block_carries_a_leader_rule():
    """The index leads the eye from each section to its figure."""
    assert ".moneta-index" in css
    assert ".moneta-index-leader" in css
    assert "border-bottom: 1px dotted" in css
    assert ".moneta-index-figure" in css


def test_copy_button_is_a_hairline_control_with_a_copied_state():
    """The copied state is signalled in signal red, not colour alone:
    the label itself swaps to Copied."""
    assert ".moneta-copy" in css
    assert "cursor: pointer" in css
    assert '.moneta-copy[data-state="copied"]' in css
    assert "text-transform: uppercase" in css


def test_controller_frame_is_kept_in_the_dom_but_never_shown():
    """The frame runs the page's copy handling; it is not content."""
    assert 'iframe[title="st.iframe"]' in css
    assert "display: none" in css


def test_report_body_keeps_its_measure_on_a_small_laptop():
    """Side margins pull in from the framework default above 900px."""
    assert '[data-testid="stMainBlockContainer"]' in css
    start = css.index("@media (min-width: 901px)")
    block = css[start : css.index("}", css.index("}", start) + 1)]
    assert "padding-left: 48px" in block


def test_ghost_numeral_has_a_stacking_context_to_paint_in():
    """The app shell is positioned and opaque; stMain must own the layer.

    Without its own stacking context the shell paints after the
    numeral's negative z-index and erases it, and raising the numeral
    above the content would put it on top of the text it sits behind.
    """
    start = css.index('[data-testid="stMain"] {')
    rule = css[start : css.index("}", start)]
    assert "position: relative" in rule
    assert "z-index: 0" in rule


def test_container_carries_no_background_that_would_hide_the_numeral():
    """The ghost numeral is a negative-z pseudo-element of stMain.

    Any in-flow background painted after it would erase the section
    numeral without a trace.
    """
    start = css.index('[data-testid="stMainBlockContainer"]')
    rule = css[start : css.index("}", start)]
    assert "background" not in rule


def test_no_unescaped_braces_leak_from_f_strings():
    """A stray single-brace would break CSS parsing silently."""
    body = css[len("<style>") : -len("</style>")]
    # Balanced braces only: every { must have a matching }.
    assert body.count("{") == body.count("}")

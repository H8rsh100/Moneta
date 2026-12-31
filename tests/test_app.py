"""Headless smoke tests for the Phase 1 application shell.

Uses Streamlit's own AppTest framework — no browser required.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"


def _app() -> AppTest:
    return AppTest.from_file(str(APP), default_timeout=30)


def test_app_renders_all_tabs_without_exception():
    at = _app()
    at.run()
    assert not at.exception
    assert len(at.tabs) == 5
    labels = [t.label for t in at.tabs]
    assert "Attribution" in labels
    assert "Recompute (late complaint)" in labels
    assert "IO sign-off" in labels


def test_attribution_tab_shows_labelled_table_and_footer():
    at = _app()
    at.run()
    assert not at.exception
    # At minimum: ground-truth table, trail table, accounts table,
    # attribution table.
    assert len(at.dataframe) >= 4
    # The assumption footer must appear on the result surface — as the
    # named footer component, not plain caption text.
    surfaces = [m.value for m in at.markdown] + [c.value for c in at.caption]
    assert any("Mixing assumption" in s for s in surfaces)


def test_app_shows_standing_guardrail_banner():
    """The decision-support disclaimer must be visible on every tab."""
    at = _app()
    at.run()
    assert not at.exception
    surfaces = [m.value for m in at.markdown]
    banner = next(s for s in surfaces if "Decision support only" in s)
    assert "moneta-banner" in banner
    assert "investigating officer decides" in banner


def test_overview_shows_the_sop_state_legend():
    """A reader must meet the attribution vocabulary before any figure."""
    at = _app()
    at.run()
    assert not at.exception
    surfaces = [m.value for m in at.markdown]
    legend = next(s for s in surfaces if "SOP states" in s)
    assert "Reasonably attributed" in legend
    assert "Commingled — pro-rata" in legend
    assert "Disputed" in legend


def test_trail_tab_renders_the_graph():
    at = _app()
    at.run()
    assert not at.exception
    assert len(at.get("plotly_chart")) >= 1


def test_recompute_tab_renders_the_comparison_chart():
    at = _app()
    at.run()
    assert not at.exception
    # Trail graph + attribution composition + recompute comparison.
    assert len(at.get("plotly_chart")) >= 3


def test_signoff_rejects_missing_justification():
    at = _app()
    at.run()
    button = next(b for b in at.button if b.label == "Record decision")
    button.click()
    at.run()
    assert not at.exception
    assert len(at.error) >= 1
    assert "justification" in at.error[0].value


def test_signoff_records_with_justification():
    at = _app()
    at.run()
    text_area = at.text_area[0]
    text_area.set_value("Verified against the transaction trail and holds.")
    button = next(b for b in at.button if b.label == "Record decision")
    button.click()
    at.run()
    assert not at.exception
    log = at.session_state["signoff_logs"][42]
    assert len(log.entries) == 1
    assert log.entries[0].decision == "agree"
    assert log.entries[0].justification.startswith("Verified against")

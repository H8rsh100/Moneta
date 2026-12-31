"""Tests for the layered trail graph builder."""

from graph_view import CASHOUT_EDGE, LAYER_TITLES, build_trail_figure
from moneta.generator import generate


def _figure():
    return build_trail_figure(generate(seed=42))


def test_figure_builds_with_node_trace_per_kind():
    fig = _figure()
    names = [trace.name for trace in fig.data if trace.mode and "markers" in trace.mode]
    assert set(names) == {"Victim", "Mule", "Pool", "Cash-out"}


def test_every_account_appears_as_a_node():
    scenario = generate(seed=42)
    fig = build_trail_figure(scenario)
    node_traces = [t for t in fig.data if t.mode and "markers" in t.mode]
    placed = sum(len(t.x) for t in node_traces)
    assert placed == len(scenario.accounts)


def test_every_transaction_appears_as_an_edge():
    scenario = generate(seed=42)
    fig = build_trail_figure(scenario)
    edge_traces = [t for t in fig.data if t.mode == "lines"]
    segments = sum(t.x.count(None) for t in edge_traces)
    assert segments == len(scenario.transactions)


def test_edge_hover_carries_transaction_detail():
    fig = _figure()
    edge_traces = [t for t in fig.data if t.mode == "lines"]
    hovered = " ".join(text for t in edge_traces for text in t.text if text)
    assert "TX-0001" in hovered
    assert "₹" in hovered


def test_node_hover_carries_account_context():
    fig = _figure()
    node_traces = [t for t in fig.data if t.mode and "markers" in t.mode]
    hovered = " ".join(h for t in node_traces for h in (t.hovertext or []))
    assert "VICTIM-01" in hovered
    assert "Layer 0" in hovered
    assert "State Bank" in hovered or "Bank" in hovered


def test_layer_headers_are_annotated():
    fig = _figure()
    texts = [a["text"] for a in fig.layout.annotations]
    assert len(texts) == len(LAYER_TITLES)
    assert "Layer 2 — Pool account" in texts


def test_victim_routes_use_distinct_palette_colours():
    """Each victim's money path must be visually separable."""
    fig = _figure()
    solid_edge_colours = {
        t.line.color
        for t in fig.data
        if t.mode == "lines" and t.line.dash != "dash"
    }
    assert len(solid_edge_colours) >= 2
    assert CASHOUT_EDGE in {
        t.line.color for t in fig.data if t.mode == "lines"
    }


def test_pool_outflow_is_dashed_and_neutral():
    fig = _figure()
    dashed = [
        t for t in fig.data if t.mode == "lines" and t.line.dash == "dash"
    ]
    assert dashed
    assert all(t.line.color == CASHOUT_EDGE for t in dashed)

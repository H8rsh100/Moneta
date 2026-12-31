"""Before/after share comparison chart for recomputed allocations."""

from plotly import graph_objects as go

from components import inr
from moneta.recompute import RecomputeResult
from theme import (
    ACCENT,
    BORDER,
    DELTA_DOWN,
    DELTA_FLAT,
    DELTA_UP,
    FONT_STACK,
    INK,
    PAPER,
    SURFACE,
)

BEFORE_SLATE = "#94A3B8"  # prior allocation: neutral, recedes visually
_DELTA_UP_TEXT = "▲"
_DELTA_DOWN_TEXT = "▼"
_DELTA_FLAT_TEXT = "="


def _delta_tokens(delta_paise: int):
    if delta_paise > 0:
        return DELTA_UP, _DELTA_UP_TEXT
    if delta_paise < 0:
        return DELTA_DOWN, _DELTA_DOWN_TEXT
    return DELTA_FLAT, _DELTA_FLAT_TEXT


def build_share_comparison(result: RecomputeResult) -> go.Figure:
    """Grouped bars: each claimant's share before and after recomputation.

    Exact figures live in hover and in the delta annotations — the axis
    carries no bare western-grouped numbers that could be misread as the
    SOP's own output.
    """
    after = {a.claimant: a.share_paise for a in result.after.attributions}
    before = {a.claimant: a.share_paise for a in result.before.attributions}
    claimants = [a.claimant for a in result.after.attributions]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Before",
            x=claimants,
            y=[before.get(c, 0) / 100 for c in claimants],
            marker_color=BEFORE_SLATE,
            customdata=[inr(before.get(c, 0)) for c in claimants],
            hovertemplate="%{x}<br>Before: %{customdata}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="After",
            x=claimants,
            y=[after[c] / 100 for c in claimants],
            marker_color=ACCENT,
            customdata=[inr(after[c]) for c in claimants],
            hovertemplate="%{x}<br>After: %{customdata}<extra></extra>",
        )
    )

    # Delta annotations above each group, coloured by direction.
    annotations = []
    for claimant in claimants:
        delta = after.get(claimant, 0) - before.get(claimant, 0)
        tokens, arrow = _delta_tokens(delta)
        top = max(before.get(claimant, 0), after.get(claimant, 0)) / 100
        label = (
            f"{arrow} {inr(abs(delta))}" if delta else f"{arrow} no change"
        )
        annotations.append(
            dict(
                x=claimant,
                y=top,
                text=f"<b>{label}</b>" if delta else label,
                showarrow=False,
                yanchor="bottom",
                font={"size": 12, "color": tokens.accent},
            )
        )

    fig.update_layout(
        font={"family": FONT_STACK, "color": INK},
        barmode="group",
        bargap=0.35,
        paper_bgcolor=PAPER,
        plot_bgcolor=PAPER,
        margin={"l": 16, "r": 16, "t": 40, "b": 16},
        height=380,
        legend={"orientation": "h", "y": 1.06, "x": 0},
        annotations=annotations,
        xaxis={
            "showgrid": False,
            "showline": True,
            "linecolor": BORDER,
            "fixedrange": True,
        },
        yaxis={
            "title": {"text": "Suggested share (₹)"},
            "showticklabels": False,
            "gridcolor": "#EEF2F7",
            "zeroline": False,
            "fixedrange": True,
        },
        hoverlabel={
            "bgcolor": SURFACE,
            "bordercolor": BORDER,
            "font": {"color": INK},
        },
    )
    return fig

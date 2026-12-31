"""Allocation composition chart for the attribution view.

Shows each claimant's suggested share as one horizontal bar, coloured by
SOP state, so the shape of the allocation is legible before any figure is
read. Exact amounts live in hover text and in the claimant cards; the
axis carries no bare numbers.
"""

from plotly import graph_objects as go

from components import inr
from moneta.attribution import AttributionReport
from theme import (
    BORDER,
    FONT_STACK,
    INK,
    PAPER,
    SURFACE,
    state_for_label,
)

BAR_ORDER = {"attributed": 0, "pro-rata": 1, "disputed": 2}


def build_allocation_chart(report: AttributionReport) -> go.Figure:
    """One horizontal bar per claimant, grouped and coloured by state."""
    rows = sorted(
        report.attributions,
        key=lambda a: (
            BAR_ORDER.get(state_for_label(a.label).key, 3),
            -a.share_paise,
        ),
    )
    claimants = [a.claimant for a in rows]
    amounts = [a.share_paise / 100 for a in rows]
    colours = [state_for_label(a.label).accent for a in rows]
    labels = [state_for_label(a.label).label for a in rows]
    hover = [
        f"<b>{a.claimant}</b><br>{inr(a.share_paise)}<br>{a.label}"
        for a in rows
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Suggested share",
            x=amounts,
            y=claimants,
            orientation="h",
            marker_color=colours,
            customdata=hover,
            hovertemplate="%{customdata}<extra></extra>",
        )
    )

    fig.update_layout(
        font={"family": FONT_STACK, "color": INK},
        paper_bgcolor=PAPER,
        plot_bgcolor=PAPER,
        margin={"l": 104, "r": 16, "t": 16, "b": 16},
        height=max(220, 60 * len(claimants) + 80),
        showlegend=False,
        bargap=0.4,
        xaxis={
            "showticklabels": False,
            "showgrid": False,
            "zeroline": False,
            "fixedrange": True,
        },
        yaxis={
            "showgrid": False,
            "zeroline": False,
            "fixedrange": True,
            "autorange": "reversed",
        },
        hoverlabel={
            "bgcolor": SURFACE,
            "bordercolor": BORDER,
            "font": {"color": INK},
        },
        annotations=[
            dict(
                x=0,
                y=1.02,
                xref="paper",
                yref="paper",
                xanchor="left",
                showarrow=False,
                text=(
                    "Bar colour: " + " · ".join(dict.fromkeys(labels))
                ),
                font={"size": 12, "color": INK},
            )
        ],
    )
    return fig

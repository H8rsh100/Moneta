"""Layered transaction-trail graph.

Renders the synthetic scenario as a left-to-right DAG: victims (layer 0)
through mules (layer 1) into the pool (layer 2) and out to cash-out
accounts (layer 3). Each victim's money route carries one colour from the
design palette, so a single victim's path can be followed across layers.
"""

from plotly import graph_objects as go

from components import inr
from moneta.generator import Account, Scenario
from theme import (
    BORDER,
    FONT_STACK,
    INK,
    INK_MUTED,
    NODE_COLOURS,
    ROUTE_PALETTE,
    SURFACE,
)

LAYER_TITLES = {
    0: "Layer 0 — Victims",
    1: "Layer 1 — Mule accounts",
    2: "Layer 2 — Pool account",
    3: "Layer 3 — Cash-out",
}

CASHOUT_EDGE = "#64748B"  # outflow of the pool: neutral slate, no victim
NODE_SIZE = {"victim": 24, "mule": 24, "pool": 38, "cashout": 24}


def _positions(scenario: Scenario) -> dict[str, tuple[float, float]]:
    """Place accounts in layered columns, centred vertically per layer."""
    by_layer: dict[int, list[Account]] = {}
    for account in scenario.accounts:
        by_layer.setdefault(account.layer, []).append(account)

    positions: dict[str, tuple[float, float]] = {}
    for layer, accounts in by_layer.items():
        accounts.sort(key=lambda a: a.account_id)
        offset = (len(accounts) - 1) / 2
        for index, account in enumerate(accounts):
            positions[account.account_id] = (float(layer), offset - index)
    return positions


def _victim_route_map(scenario: Scenario) -> dict[str, int]:
    """Map each non-cashout account to its victim's route index.

    A layer-1 mule serves exactly one victim (the generator guarantees one
    mule per victim); the mapping is derived from the graph structure, not
    from identifier conventions.
    """
    in_neighbours: dict[str, list[str]] = {a.account_id: [] for a in scenario.accounts}
    for tx in scenario.transactions:
        in_neighbours[tx.destination].append(tx.source)

    victims = sorted(
        (a.account_id for a in scenario.accounts if a.kind == "victim")
    )
    route_index = {victim: i for i, victim in enumerate(victims)}

    mapping: dict[str, int] = dict(route_index)
    for account in scenario.accounts:
        if account.kind != "mule":
            continue
        owners = [
            src
            for src in in_neighbours[account.account_id]
            if src in route_index
        ]
        if len(owners) == 1:
            mapping[account.account_id] = route_index[owners[0]]
    return mapping


def _edge_colour(
    source: Account,
    destination: Account,
    routes: dict[str, int],
) -> tuple[str, bool]:
    """Return (colour, dashed) for one transaction edge."""
    if destination.kind == "cashout" or (
        source.kind == "pool" and destination.kind != "mule"
    ):
        return CASHOUT_EDGE, True
    index = routes.get(source.account_id, routes.get(destination.account_id))
    if index is None:
        return CASHOUT_EDGE, True
    return ROUTE_PALETTE[index % len(ROUTE_PALETTE)], False


def build_trail_figure(scenario: Scenario) -> go.Figure:
    """Build the layered trail figure for one scenario."""
    positions = _positions(scenario)
    routes = _victim_route_map(scenario)
    accounts = {a.account_id: a for a in scenario.accounts}
    layers = sorted({a.layer for a in scenario.accounts})

    fig = go.Figure()

    # --- edges, grouped by route colour -------------------------------
    groups: dict[tuple[str, bool], list] = {}
    for tx in scenario.transactions:
        colour, dashed = _edge_colour(
            accounts[tx.source], accounts[tx.destination], routes
        )
        hover = (
            f"<b>{tx.transaction_id}</b><br>"
            f"{inr(tx.amount_paise)}<br>"
            f"{tx.occurred_at.strftime('%d %b %Y, %H:%M')}"
        )
        groups.setdefault((colour, dashed), []).append(
            (tx.source, tx.destination, hover)
        )

    for (colour, dashed), edges in groups.items():
        xs: list[float | None] = []
        ys: list[float | None] = []
        texts: list[str | None] = []
        for source, destination, hover in edges:
            sx, sy = positions[source]
            dx, dy = positions[destination]
            xs.extend([sx, dx, None])
            ys.extend([sy, dy, None])
            texts.extend([hover, "", None])
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines",
                line={"color": colour, "width": 2,
                      "dash": "dash" if dashed else "solid"},
                text=texts,
                hovertemplate="%{text}<extra></extra>",
                showlegend=False,
            )
        )

    # --- nodes, one trace per account kind (legend entries) -----------
    for kind in ("victim", "mule", "pool", "cashout"):
        nodes = [a for a in scenario.accounts if a.kind == kind]
        if not nodes:
            continue
        xs = [positions[a.account_id][0] for a in nodes]
        ys = [positions[a.account_id][1] for a in nodes]
        labels = [a.account_id for a in nodes]
        hover = [
            f"<b>{a.account_id}</b><br>Layer {a.layer} · {a.kind}<br>"
            f"{a.state}<br>{a.bank}"
            for a in nodes
        ]
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="markers+text",
                text=labels,
                textposition="top center",
                textfont={"size": 11, "color": INK},
                marker={
                    "color": NODE_COLOURS[kind],
                    "size": NODE_SIZE[kind],
                    "line": {"color": "#FFFFFF", "width": 2},
                },
                name=kind.capitalize() if kind != "cashout" else "Cash-out",
                hovertemplate="%{hovertext}<extra></extra>",
                hovertext=hover,
            )
        )

    # --- layer headers -------------------------------------------------
    top_y = max(y for _, y in positions.values()) + 1.1
    annotations = [
        dict(
            x=float(layer),
            y=top_y,
            text=LAYER_TITLES.get(layer, f"Layer {layer}"),
            showarrow=False,
            font={"size": 12, "color": INK_MUTED},
        )
        for layer in layers
    ]

    fig.update_layout(
        font={"family": FONT_STACK},
        annotations=annotations,
        showlegend=True,
        legend={"orientation": "h", "y": -0.08, "x": 0},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin={"l": 16, "r": 16, "t": 32, "b": 16},
        height=460,
        xaxis={
            "visible": False,
            "range": [-0.6, max(layers) + 0.6],
            "fixedrange": True,
        },
        yaxis={
            "visible": False,
            "fixedrange": True,
            "scaleanchor": None,
        },
        hoverlabel={"bgcolor": SURFACE, "bordercolor": BORDER,
                    "font": {"color": INK}},
    )
    return fig

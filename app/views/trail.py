"""Transaction trail view: the money trail and account register."""

import streamlit as st

from components import inr
from context import AppContext
from graph_view import build_trail_figure
from moneta.generator import Scenario


def render(scenario: Scenario, ctx: AppContext) -> None:
    layers = {a.account_id: a.layer for a in scenario.accounts}

    st.markdown("**Money trail**")
    st.plotly_chart(
        build_trail_figure(scenario),
        use_container_width=True,
        theme=None,
        config={"displaylogo": False},
    )
    st.caption(
        "Each colour follows one victim's money across layers; dashed "
        "slate lines are outflows from the pool to cash-out accounts. "
        "Hover any node or edge for detail. Synthetic data."
    )

    st.markdown("**Ledger**")
    trail_rows = [
        {
            "Time": tx.occurred_at.strftime("%d %b %Y, %H:%M"),
            "From": tx.source,
            "To": tx.destination,
            "Amount": inr(tx.amount_paise),
            "Route": f"L{layers[tx.source]} → L{layers[tx.destination]}",
        }
        for tx in scenario.transactions
    ]
    st.dataframe(trail_rows, use_container_width=True, hide_index=True)

    st.markdown("**Accounts**")
    account_rows = [
        {
            "Account": a.account_id,
            "Layer": a.layer,
            "Kind": a.kind,
            "State": a.state,
            "Bank": a.bank,
        }
        for a in scenario.accounts
    ]
    st.dataframe(account_rows, use_container_width=True, hide_index=True)

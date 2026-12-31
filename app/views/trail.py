"""Transaction trail view: the money trail and account register."""

import streamlit as st

from components import inr
from context import AppContext
from moneta.generator import Scenario


def render(scenario: Scenario, ctx: AppContext) -> None:
    layers = {a.account_id: a.layer for a in scenario.accounts}

    st.markdown(
        "The transaction trail as recorded on the pool's money trail, "
        "layer by layer."
    )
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

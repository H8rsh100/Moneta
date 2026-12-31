"""Scenario overview view: headline metrics, narrative and ground truth."""

import streamlit as st

from components import inr
from context import AppContext
from moneta.generator import Scenario


def render(scenario: Scenario, ctx: AppContext) -> None:
    states = sorted({c.state for c in scenario.complaints})
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Victims", len(scenario.complaints))
    c2.metric("States/UTs", len(states))
    c3.metric("Accounts", len(scenario.accounts))
    c4.metric("Pool balance", inr(scenario.pool_balance_paise))
    c5.metric(
        "Total claimed",
        inr(sum(c.claimed_paise for c in scenario.complaints)),
    )

    st.markdown(
        f"""
**Scenario {ctx.seed}.** {len(scenario.complaints)} victims across
{len(states)} States/UTs lost funds to layer-1 mule accounts in their own
states. Proceeds, less a mule commission, were consolidated into pool
account `{scenario.pool_account_id}` ({scenario.pool_state}); a portion was
siphoned to layer-3 cash-out accounts before a seizure was marked,
leaving **{inr(scenario.pool_balance_paise)}** available.

Ground truth for this synthetic run records exactly how much of each
victim's money reached the pool — attribution output can therefore be
scored against reality.
"""
    )
    with st.expander("Ground truth (synthetic)"):
        truth_rows = [
            {
                "Victim": v,
                "Reached pool": inr(a),
                "Claimed": inr(
                    next(
                        c.claimed_paise
                        for c in scenario.complaints
                        if c.victim_id == v
                    )
                ),
            }
            for v, a in sorted(scenario.ground_truth.contributions_paise.items())
        ]
        st.dataframe(truth_rows, use_container_width=True, hide_index=True)
        st.caption(
            f"Siphoned before seizure: "
            f"{inr(scenario.ground_truth.siphoned_paise)}. "
            "Synthetic data — not for operational use."
        )

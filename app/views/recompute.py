"""Recompute view: simulate a late complaint and show what moved."""

import streamlit as st

from components import assumption_footer, change_card, inr
from context import AppContext
from delta_chart import build_share_comparison
from moneta.attribution import ClaimInput
from moneta.generator import Scenario
from moneta.recompute import recompute


def _to_claims(complaints) -> list[ClaimInput]:
    return [ClaimInput(c.victim_id, c.claimed_paise) for c in complaints]


def render(scenario: Scenario, ctx: AppContext) -> None:
    ordered = sorted(scenario.complaints, key=lambda c: c.received_at)
    n = len(ordered)
    st.markdown(
        "Simulate a late complaint: choose how many complaints had arrived "
        "for the initial allocation, then recompute with the full set."
    )
    arrived = st.slider(
        "Complaints arrived at initial allocation",
        min_value=1,
        max_value=n - 1,
        value=n - 1,
    )

    result = recompute(
        _to_claims(ordered[:arrived]),
        _to_claims(ordered),
        scenario.pool_balance_paise,
        ctx.assumption,
        ctx.cap_at_hold,
    )

    left, right = st.columns(2)
    with left:
        st.markdown(
            f"**Before** (first {arrived} complaint"
            f"{'s' if arrived > 1 else ''})"
        )
        st.dataframe(
            [
                {
                    "Claimant": a.claimant,
                    "Share": inr(a.share_paise),
                    "Label": a.label,
                }
                for a in result.before.attributions
            ],
            use_container_width=True,
            hide_index=True,
        )
        st.markdown(
            assumption_footer(result.before.assumption_footer),
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(f"**After** (all {n} complaints)")
        st.dataframe(
            [
                {
                    "Claimant": a.claimant,
                    "Share": inr(a.share_paise),
                    "Label": a.label,
                }
                for a in result.after.attributions
            ],
            use_container_width=True,
            hide_index=True,
        )
        st.markdown(
            assumption_footer(result.after.assumption_footer),
            unsafe_allow_html=True,
        )

    if result.has_changes:
        st.info(result.summary)
        st.plotly_chart(
            build_share_comparison(result),
            use_container_width=True,
            theme=None,
            config={"displaylogo": False},
        )
        for change in sorted(
            result.changes, key=lambda c: abs(c.delta_paise), reverse=True
        ):
            st.markdown(change_card(change), unsafe_allow_html=True)
    else:
        st.success(result.summary)

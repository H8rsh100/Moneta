"""Scenario overview view: headline metrics, narrative and ground truth."""

import streamlit as st

from components import inr, state_chip
from context import AppContext
from moneta.generator import Scenario
from theme import (
    STATE_ATTRIBUTED,
    STATE_DISPUTED,
    STATE_PRO_RATA,
    SPACING,
    FONT_SIZE_SMALL,
    INK_MUTED,
    LINE_HEIGHT,
    BORDER,
    RADIUS,
    PAPER,
)


def _legend() -> str:
    """The three SOP states, rendered once as a visible legend.

    The attribution vocabulary appears on every result surface; showing it
    up front means a reader never meets an unexplained colour.
    """
    items = "".join(
        '<span style="'
        f"margin-right:{SPACING['lg']};white-space:nowrap;\""
        f">{state_chip(t.label)}</span>"
        for t in (STATE_ATTRIBUTED, STATE_PRO_RATA, STATE_DISPUTED)
    )
    return (
        '<div style="'
        f"background:{PAPER};border:1px solid {BORDER};"
        f"border-radius:{RADIUS};padding:{SPACING['md']} {SPACING['lg']};"
        f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
        f"line-height:{LINE_HEIGHT};margin-bottom:{SPACING['lg']};"
        f'"><strong style="color:{INK_MUTED};">SOP states:</strong> '
        f"{items}</div>"
    )


def render(scenario: Scenario, ctx: AppContext) -> None:
    states = sorted({c.state for c in scenario.complaints})
    st.markdown(_legend(), unsafe_allow_html=True)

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

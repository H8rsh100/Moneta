"""Attribution view: the suggested allocation with labels and reasons."""

import streamlit as st

from components import inr
from context import AppContext
from moneta.attribution import attribute
from moneta.generator import Scenario


def render(scenario: Scenario, ctx: AppContext) -> None:
    claims = scenario.claims_in_arrival_order()
    report = attribute(
        claims,
        scenario.pool_balance_paise,
        ctx.assumption,
        ctx.cap_at_hold,
    )

    st.markdown(
        f"**Suggested allocation of {inr(report.balance_paise)} "
        f"across {len(report.attributions)} verified claim(s).**"
    )

    table_rows = [
        {
            "Claimant": a.claimant,
            "Claimed": inr(a.disputed_paise),
            "Held on complaint": inr(a.hold_paise),
            "Suggested share": inr(a.share_paise),
            "SOP label": a.label,
        }
        for a in report.attributions
    ]
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.caption(report.assumption_footer)

    for a in report.attributions:
        with st.expander(f"{a.claimant} — {inr(a.share_paise)} ({a.label})"):
            st.write(a.reason)
            for note in a.notes:
                st.warning(note)

    for note in report.notes:
        st.warning(note)
    if report.unallocated_paise > 0:
        st.warning(
            f"Unallocated under the cap setting: "
            f"{inr(report.unallocated_paise)}. "
            "Not redistributed — residual allocation is an IO decision."
        )

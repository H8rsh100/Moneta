"""Attribution view: the suggested allocation with labels and reasons."""

import streamlit as st

from allocation_chart import build_allocation_chart
from citation import attribution_citation
from components import assumption_footer, claimant_card, inr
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

    # Column headers are kept short: the table measures its columns from
    # their content, and a long header pushes the ledger into a
    # sideways scroll. The claimant cards below carry the full wording.
    table_rows = [
        {
            "Claimant": a.claimant,
            "Claimed": inr(a.disputed_paise),
            "Held": inr(a.hold_paise),
            "Share": inr(a.share_paise),
            "SOP label": a.label,
        }
        for a in report.attributions
    ]
    st.dataframe(table_rows, width="stretch", hide_index=True)

    st.plotly_chart(
        build_allocation_chart(report),
        width="stretch",
        theme=None,
        config={"displaylogo": False},
    )

    st.markdown(
        assumption_footer(report.assumption_footer), unsafe_allow_html=True
    )

    # Result cards: every share visible beside its label and reason;
    # nothing hidden behind an expander.
    columns = st.columns(2)
    for index, a in enumerate(report.attributions):
        with columns[index % 2]:
            citation = attribution_citation(
                a,
                seed=ctx.seed,
                assumption=ctx.assumption,
                cap_at_hold=ctx.cap_at_hold,
            )
            st.markdown(
                claimant_card(a, citation=citation), unsafe_allow_html=True
            )

    for note in report.notes:
        st.warning(note)
    if report.unallocated_paise > 0:
        st.warning(
            f"Unallocated under the cap setting: "
            f"{inr(report.unallocated_paise)}. "
            "Not redistributed: residual allocation is an IO decision."
        )

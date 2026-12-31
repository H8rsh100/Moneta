"""Moneta — Phase 1 application shell.

Functional interface over the attribution engine, built for clarity of
reasoning rather than decoration (the dedicated interface pass is Phase 2).
Every rendered figure carries its SOP label and reason; the mixing-assumption
footer appears under every result. Synthetic data only.
"""

from datetime import datetime

import streamlit as st

from moneta.attribution import Assumption, ClaimInput, attribute
from moneta.generator import generate
from moneta.money import format_inr
from moneta.recompute import recompute
from moneta.signoff import SignOffLog

st.set_page_config(
    page_title="Moneta",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inr(paise: int) -> str:
    """Display formatting: engine output uses 'Rs'; the UI renders the
    rupee glyph."""
    return format_inr(paise).replace("Rs ", "₹", 1)


ASSUMPTION_LABELS = {
    "FIFO — complaint order (SOP default)": Assumption.FIFO,
    "LIFO — reverse complaint order": Assumption.LIFO,
    "Proportional — by claim share": Assumption.PROPORTIONAL,
}


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.title("Moneta")
    st.caption("*Suum cuique* — to each what is theirs.")
    st.divider()

    seed = st.number_input("Scenario seed", min_value=0, max_value=99_999, value=42)
    assumption_label = st.radio(
        "Mixing assumption",
        options=list(ASSUMPTION_LABELS),
        help="How per-complaint holds consume the available balance. "
             "Displayed in the footer of every result.",
    )
    assumption = ASSUMPTION_LABELS[assumption_label]
    cap_at_hold = st.checkbox(
        "Cap shares at per-complaint hold",
        value=False,
        help="SOP Annexure V, Illustration 2 does not cap: Z receives more "
             "than Z's hold and W receives a share with a zero hold. Leave "
             "unchecked to match the published example.",
    )
    st.divider()
    st.caption(
        "Scope: analysis support for NCRP-CFCFRMS Process 2 only. "
        "The engine suggests; the investigating officer decides. "
        "Synthetic data only."
    )

scenario = generate(seed=seed)
claims_all = scenario.claims_in_arrival_order()

st.title("Fund attribution — Process 2 analysis")
st.caption(
    "Multi-victim, multi-jurisdiction allocation of a held pool under "
    "SOP paragraph 5(xiii): direct attribution where reasonably possible, "
    "pro-rata distribution where commingled."
)


def claim_rows(claims: list[ClaimInput]) -> list[dict]:
    return [
        {"Claimant": c.claimant, "Claimed": inr(c.disputed_paise)}
        for c in claims
    ]


tab_overview, tab_trail, tab_attr, tab_recompute, tab_signoff = st.tabs(
    [
        "Scenario overview",
        "Transaction trail",
        "Attribution",
        "Recompute (late complaint)",
        "IO sign-off",
    ]
)

# --------------------------------------------------------------------------
# Tab 1 — overview
# --------------------------------------------------------------------------
with tab_overview:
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
**Scenario {seed}.** {len(scenario.complaints)} victims across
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
                    next(c.claimed_paise for c in scenario.complaints
                         if c.victim_id == v)
                ),
            }
            for v, a in sorted(scenario.ground_truth.contributions_paise.items())
        ]
        st.dataframe(truth_rows, use_container_width=True, hide_index=True)
        st.caption(
            f"Siphoned before seizure: {inr(scenario.ground_truth.siphoned_paise)}. "
            "Synthetic data — not for operational use."
        )

# --------------------------------------------------------------------------
# Tab 2 — trail
# --------------------------------------------------------------------------
with tab_trail:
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
            "Route": f"L{next(a.layer for a in scenario.accounts if a.account_id == tx.source)}"
                     f" → L{next(a.layer for a in scenario.accounts if a.account_id == tx.destination)}",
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

# --------------------------------------------------------------------------
# Tab 3 — attribution
# --------------------------------------------------------------------------
with tab_attr:
    report = attribute(claims_all, scenario.pool_balance_paise, assumption,
                       cap_at_hold)

    st.markdown(f"**Suggested allocation of {inr(report.balance_paise)} "
                f"across {len(report.attributions)} verified claim(s).**")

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
        with st.expander(
            f"{a.claimant} — {inr(a.share_paise)} ({a.label})"
        ):
            st.write(a.reason)
            for note in a.notes:
                st.warning(note)

    for note in report.notes:
        st.warning(note)
    if report.unallocated_paise > 0:
        st.warning(
            f"Unallocated under the cap setting: {inr(report.unallocated_paise)}. "
            "Not redistributed — residual allocation is an IO decision."
        )

# --------------------------------------------------------------------------
# Tab 4 — recompute
# --------------------------------------------------------------------------
with tab_recompute:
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

    def to_claims(complaints) -> list[ClaimInput]:
        return [ClaimInput(c.victim_id, c.claimed_paise) for c in complaints]

    result = recompute(
        to_claims(ordered[:arrived]),
        to_claims(ordered),
        scenario.pool_balance_paise,
        assumption,
        cap_at_hold,
    )

    left, right = st.columns(2)
    with left:
        st.markdown("**Before** (first "
                    f"{arrived} complaint{'s' if arrived > 1 else ''})")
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
        st.caption(result.before.assumption_footer)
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
        st.caption(result.after.assumption_footer)

    if result.has_changes:
        st.info(result.summary)
        for change in sorted(result.changes,
                             key=lambda c: abs(c.delta_paise), reverse=True):
            arrow = "▲" if change.delta_paise > 0 else "▼" if change.delta_paise < 0 else "■"
            with st.expander(
                f"{change.claimant} {arrow} {inr(abs(change.delta_paise))} "
                f"({inr(change.before_paise)} → {inr(change.after_paise)})"
            ):
                st.write(change.reason)
    else:
        st.success(result.summary)

# --------------------------------------------------------------------------
# Tab 5 — IO sign-off
# --------------------------------------------------------------------------
with tab_signoff:
    st.markdown(
        "SOP paragraph 11, Process 2(e): competing IOs “agree or disagree "
        "with the conclusions so offered with due justifications”. "
        "Moneta records the decision; it never makes it."
    )

    # One log per scenario seed: an agreement recorded against scenario A
    # must never satisfy scenario B's consensus check.
    if "signoff_logs" not in st.session_state:
        st.session_state.signoff_logs = {}
    if seed not in st.session_state.signoff_logs:
        st.session_state.signoff_logs[seed] = SignOffLog()
    log: SignOffLog = st.session_state.signoff_logs[seed]

    states = sorted({c.state for c in scenario.complaints})
    expected = {f"IO-{s}" for s in states}

    for state in states:
        io_id = f"IO-{state}"
        with st.container(border=True):
            st.markdown(f"**{io_id}** — {state}")
            decision = st.radio(
                "Decision",
                ["agree", "disagree"],
                horizontal=True,
                key=f"dec-{io_id}-{seed}",
            )
            justification = st.text_area(
                "Justification (required by the SOP)",
                key=f"just-{io_id}-{seed}",
                placeholder="Reasons for agreeing or disagreeing with the "
                            "suggested shares…",
            )
            if st.button("Record decision", key=f"btn-{io_id}-{seed}"):
                try:
                    log.record(io_id, state, decision, justification)
                    st.success(f"Decision recorded for {io_id}.")
                except ValueError as exc:
                    st.error(str(exc))

    st.divider()
    if log.entries:
        st.markdown("**Sign-off log**")
        st.dataframe(
            [
                {
                    "IO": e.io_id,
                    "State": e.state,
                    "Decision": e.decision,
                    "Justification": e.justification,
                    "Recorded at (UTC)": e.recorded_at.strftime(
                        "%d %b %Y, %H:%M:%S"
                    ),
                }
                for e in log.entries
            ],
            use_container_width=True,
            hide_index=True,
        )
        reached = log.consensus_reached(expected)
        if reached:
            elapsed = log.time_to_consensus(expected)
            st.success(
                "Consensus reached — all expected IOs have agreed."
            )
            st.metric("Time to consensus", f"{elapsed / 60:,.1f} minutes")
        else:
            pending = expected - set(log.latest_by_io())
            disagreeing = [
                io for io, d in log.status().items()
                if io in expected and d == "disagree"
            ]
            st.warning(
                "Consensus pending."
                + (f" Awaiting: {', '.join(sorted(pending))}." if pending else "")
                + (f" Disagreeing: {', '.join(sorted(disagreeing))}."
                   if disagreeing else "")
            )
        if st.button("Reset sign-off log"):
            st.session_state.signoff_logs[seed] = SignOffLog()
            st.rerun()
    else:
        st.caption("No decisions recorded yet.")

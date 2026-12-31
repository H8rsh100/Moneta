"""IO sign-off view: record agree/disagree decisions with justifications."""

import streamlit as st

from context import AppContext
from moneta.generator import Scenario
from moneta.signoff import SignOffLog


def render(scenario: Scenario, ctx: AppContext) -> None:
    st.markdown(
        "SOP paragraph 11, Process 2(e): competing IOs “agree or disagree "
        "with the conclusions so offered with due justifications”. "
        "Moneta records the decision; it never makes it."
    )

    # One log per scenario seed: an agreement recorded against scenario A
    # must never satisfy scenario B's consensus check.
    if "signoff_logs" not in st.session_state:
        st.session_state.signoff_logs = {}
    if ctx.seed not in st.session_state.signoff_logs:
        st.session_state.signoff_logs[ctx.seed] = SignOffLog()
    log: SignOffLog = st.session_state.signoff_logs[ctx.seed]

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
                key=f"dec-{io_id}-{ctx.seed}",
            )
            justification = st.text_area(
                "Justification (required by the SOP)",
                key=f"just-{io_id}-{ctx.seed}",
                placeholder="Reasons for agreeing or disagreeing with the "
                            "suggested shares…",
            )
            if st.button("Record decision", key=f"btn-{io_id}-{ctx.seed}"):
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
            st.success("Consensus reached — all expected IOs have agreed.")
            st.metric("Time to consensus", f"{elapsed / 60:,.1f} minutes")
        else:
            pending = expected - set(log.latest_by_io())
            disagreeing = [
                io
                for io, d in log.status().items()
                if io in expected and d == "disagree"
            ]
            st.warning(
                "Consensus pending."
                + (
                    f" Awaiting: {', '.join(sorted(pending))}."
                    if pending
                    else ""
                )
                + (
                    f" Disagreeing: {', '.join(sorted(disagreeing))}."
                    if disagreeing
                    else ""
                )
            )
        if st.button("Reset sign-off log"):
            st.session_state.signoff_logs[ctx.seed] = SignOffLog()
            st.rerun()
    else:
        st.caption("No decisions recorded yet.")

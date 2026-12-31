"""IO sign-off view: record agree/disagree decisions with justifications."""

from html import escape

import streamlit as st

from components import consensus_status, decision_pill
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
        latest = log.latest_by_io()
        pending = sorted(expected - set(latest))
        disagreeing = sorted(
            io
            for io in expected
            if io in latest and latest[io].decision == "disagree"
        )
        reached = log.consensus_reached(expected)
        elapsed = log.time_to_consensus(expected)

        # Current position per IO, as glyph-and-colour pills.
        pills = "".join(
            '<span style="margin-right:12px;white-space:nowrap;">'
            f"<strong>{escape(io)}</strong> "
            f"{decision_pill(latest[io].decision)}</span>"
            for io in sorted(expected)
            if io in latest
        )
        if pills:
            st.markdown(
                f'<div style="margin-bottom:12px;">{pills}</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            consensus_status(
                reached, elapsed, tuple(pending), tuple(disagreeing)
            ),
            unsafe_allow_html=True,
        )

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
        if st.button("Reset sign-off log"):
            st.session_state.signoff_logs[ctx.seed] = SignOffLog()
            st.rerun()
    else:
        st.caption("No decisions recorded yet.")

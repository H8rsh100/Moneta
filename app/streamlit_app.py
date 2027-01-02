"""Moneta: application shell.

Page configuration, sidebar controls and view dispatch. Rendering lives in
``app/views``; shared helpers live in ``app/components``. Every rendered
figure carries its SOP label and reason; the mixing-assumption footer
appears under every result. Synthetic data only.
"""

import sys
from pathlib import Path

# Ensure the application and package directories are importable regardless
# of entry point (`streamlit run app/streamlit_app.py`, AppTest, or an IDE
# runner). `src` is added only when moneta is not already installed, so an
# editable install still wins.
APP_DIR = Path(__file__).resolve().parent
SRC_DIR = APP_DIR.parent / "src"
for _path in (APP_DIR, SRC_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import streamlit as st
import streamlit.components.v1 as components

import styles
import theme
from components import masthead, section_marker, stamp
from context import AppContext
from controller import CONTROLLER_HTML
from moneta.attribution import Assumption
from moneta.generator import generate
from views import attribution, overview, recompute, signoff, trail

st.set_page_config(
    page_title="Moneta",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

styles.inject()

ASSUMPTION_LABELS = {
    "FIFO: complaint order (SOP default)": Assumption.FIFO,
    "LIFO: reverse complaint order": Assumption.LIFO,
    "Proportional: by claim share": Assumption.PROPORTIONAL,
}


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.title("Moneta")
    st.caption("*Suum cuique*: to each what is theirs.")
    st.markdown(stamp("Synthetic data only"), unsafe_allow_html=True)
    st.divider()

    seed = st.number_input(
        "Scenario seed", min_value=0, max_value=99_999, value=42
    )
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

ctx = AppContext(
    seed=seed, assumption=assumption, cap_at_hold=cap_at_hold
)
scenario = generate(seed=ctx.seed)

st.markdown(
    masthead(
        title="Fund attribution for Process 2 analysis",
        subtitle=(
            "Multi-victim, multi-jurisdiction allocation of a held pool "
            "under SOP paragraph 5(xiii): direct attribution where "
            "reasonably possible, pro-rata distribution where commingled."
        ),
        reference="NCRP-CFCFRMS SOP, 2 January 2026",
        seed=seed,
    ),
    unsafe_allow_html=True,
)

# Standing guardrails: visible on every tab, not buried in a caption.
st.markdown(
    '<div class="moneta-banner" style="'
    f"background:{theme.STATE_PRO_RATA.bg};"
    f"color:{theme.STATE_PRO_RATA.fg};"
    f"border:1px solid {theme.INK};"
    f"border-left:4px solid {theme.ACCENT};"
    f"border-radius:{theme.RADIUS};"
    f"padding:{theme.SPACING['md']} {theme.SPACING['lg']};"
    f"font-size:{theme.FONT_SIZE_SMALL};"
    f"line-height:{theme.LINE_HEIGHT};"
    f'margin-bottom:{theme.SPACING["lg"]};">'
    "<strong>Decision support only.</strong> Every figure below is a "
    "suggestion carrying its SOP label and reason; the investigating "
    "officer decides. Synthetic data only: no real complaint, account or "
    "victim data is used."
    "</div>",
    unsafe_allow_html=True,
)

tab_overview, tab_trail, tab_attr, tab_recompute, tab_signoff = st.tabs(
    [
        "Scenario overview",
        "Transaction trail",
        "Attribution",
        "Recompute (late complaint)",
        "IO sign-off",
    ]
)

# Each panel carries its own section marker: the stylesheet reads the
# marker of the visible panel to set the ghost numeral behind the page.
with tab_overview:
    st.markdown(section_marker("01"), unsafe_allow_html=True)
    overview.render(scenario, ctx)
with tab_trail:
    st.markdown(section_marker("02"), unsafe_allow_html=True)
    trail.render(scenario, ctx)
with tab_attr:
    st.markdown(section_marker("03"), unsafe_allow_html=True)
    attribution.render(scenario, ctx)
with tab_recompute:
    st.markdown(section_marker("04"), unsafe_allow_html=True)
    recompute.render(scenario, ctx)
with tab_signoff:
    st.markdown(section_marker("05"), unsafe_allow_html=True)
    signoff.render(scenario, ctx)

# One invisible, same-origin frame listens on the page for copy buttons:
# Streamlit strips inline handlers, and this frame is the only place a
# user gesture can reach the clipboard on their behalf.
components.html(CONTROLLER_HTML, height=1)

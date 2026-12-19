"""
Vector Operations & Visualization page for LINOVA.
Implements all 8 required operations with live 2D/3D Plotly visuals.
"""

import streamlit as st

from utils.styles import (
    get_vector_icon_svg,
    render_footer,
    render_html,
    render_page_header,
)
from utils.vector_math import (
    OPERATIONS,
    build_vector_figure,
    compute_operation,
)

# Operations that require a second vector B or a scalar k.
NEEDS_VECTOR_B = {
    "Vector Addition",
    "Vector Subtraction",
    "Dot Product",
    "Cross Product",
    "Angle Between Two Vectors",
    "Vector Projection",
}
NEEDS_SCALAR = {"Scalar Multiplication"}

# Sensible academic default values showcasing interesting geometry immediately.
DEFAULT_STATE = {
    "vec_operation": "Vector Addition",
    "vec_dim": "2D",
    "vec_ax": 3.0,
    "vec_ay": 2.0,
    "vec_az": 1.0,
    "vec_bx": 1.0,
    "vec_by": 4.0,
    "vec_bz": 2.0,
    "vec_scalar": 2.0,
}


def _init_vector_state() -> None:
    for key, val in DEFAULT_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _reset_vector_state() -> None:
    for key, val in DEFAULT_STATE.items():
        st.session_state[key] = val


def render_vector_operations() -> None:
    """Render the interactive two-column Vector Operations calculator."""
    _init_vector_state()

    render_page_header(
        title="Vector Operations & Visualization",
        subtitle="Compute exact vector operations with formulas, step-by-step derivations, and interactive 2D/3D plots.",
        icon_svg=get_vector_icon_svg(26),
        badge="8 Operations",
    )

    col_left, col_right = st.columns([1.0, 1.45], gap="large")

    # ------------------------------------------------------------------
    # LEFT COLUMN: Operation selector & interactive vector inputs
    # ------------------------------------------------------------------
    with col_left:
        with st.container(border=True):
            st.markdown("#### Input Parameters")

            operation = st.selectbox(
                "Select Operation",
                options=OPERATIONS,
                key="vec_operation",
            )

            # Cross Product is strictly 3D.
            if operation == "Cross Product":
                dim = 3
                st.info("Cross Product is defined in **3D** space (x, y, z).", icon=":material/info:")
            else:
                dim_choice = st.radio(
                    "Vector Dimension",
                    options=["2D", "3D"],
                    horizontal=True,
                    key="vec_dim",
                )
                dim = 2 if dim_choice == "2D" else 3

            st.markdown("**Vector A**")
            if dim == 2:
                ca1, ca2 = st.columns(2)
                ax = ca1.number_input("Ax", step=0.5, format="%.2f", key="vec_ax")
                ay = ca2.number_input("Ay", step=0.5, format="%.2f", key="vec_ay")
                vec_a = [ax, ay]
            else:
                ca1, ca2, ca3 = st.columns(3)
                ax = ca1.number_input("Ax", step=0.5, format="%.2f", key="vec_ax")
                ay = ca2.number_input("Ay", step=0.5, format="%.2f", key="vec_ay")
                az = ca3.number_input("Az", step=0.5, format="%.2f", key="vec_az")
                vec_a = [ax, ay, az]

            vec_b = None
            if operation in NEEDS_VECTOR_B:
                st.markdown("**Vector B**")
                if dim == 2:
                    cb1, cb2 = st.columns(2)
                    bx = cb1.number_input("Bx", step=0.5, format="%.2f", key="vec_bx")
                    by = cb2.number_input("By", step=0.5, format="%.2f", key="vec_by")
                    vec_b = [bx, by]
                else:
                    cb1, cb2, cb3 = st.columns(3)
                    bx = cb1.number_input("Bx", step=0.5, format="%.2f", key="vec_bx")
                    by = cb2.number_input("By", step=0.5, format="%.2f", key="vec_by")
                    bz = cb3.number_input("Bz", step=0.5, format="%.2f", key="vec_bz")
                    vec_b = [bx, by, bz]

            scalar = None
            if operation in NEEDS_SCALAR:
                st.markdown("**Scalar Multiplier**")
                scalar = st.number_input(
                    "Scalar k",
                    step=0.5,
                    format="%.2f",
                    key="vec_scalar",
                )

            st.write("")
            btn_calc, btn_reset = st.columns(2)
            # Calculations auto-update live on input changes; Calculate triggers explicit rerun feedback.
            calc_clicked = btn_calc.button(
                "Calculate",
                type="primary",
                use_container_width=True,
                key="vec_calculate_btn",
            )
            btn_reset.button(
                "Reset",
                type="secondary",
                use_container_width=True,
                key="vec_reset_btn",
                on_click=_reset_vector_state,
            )

            if calc_clicked:
                st.toast(f"Updated {operation} result!", icon=":material/check_circle:")

        # Compact legend card explaining vector color coding.
        with st.container(border=True):
            render_html(
                """
                <div style="font-size:0.82rem;font-weight:600;color:#312E81;margin-bottom:0.45rem;">Plot Color Key</div>
                <div style="display:flex;flex-wrap:wrap;gap:0.85rem;font-size:0.81rem;color:#27243A;">
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:99px;background:#6D5CE8;margin-right:5px;"></span>Vector A</span>
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:99px;background:#0D9488;margin-right:5px;"></span>Vector B</span>
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:99px;background:#312E81;margin-right:5px;"></span>Result</span>
                    <span><span style="display:inline-block;width:10px;height:10px;border-radius:99px;background:#A78BFA;margin-right:5px;"></span>Guide / Orthogonal</span>
                </div>
                """
            )

    # ------------------------------------------------------------------
    # RIGHT COLUMN: Result, formula, steps, and interactive plot
    # ------------------------------------------------------------------
    with col_right:
        try:
            result = compute_operation(operation, vec_a, vec_b, scalar)
        except ValueError as err:
            with st.container(border=True):
                st.error(str(err), icon=":material/error:")
                st.caption(
                    "Adjust the vector components on the left to resolve this mathematical edge case."
                )
            render_footer()
            return

        with st.container(border=True):
            render_html(
                f"""
                <div class="linova-result-card">
                    <div class="linova-result-label">{result.operation} ({result.dimension}D Result)</div>
                    <div class="linova-result-value">{result.result_display}</div>
                    <div class="linova-result-sub">{result.result_secondary}</div>
                </div>
                """
            )

            st.markdown("**Mathematical Formula**")
            st.latex(result.formula_latex)

            with st.expander("Step-by-Step Calculation", expanded=True):
                for step in result.steps_latex:
                    st.latex(step)
                st.caption(result.insight)

        with st.container(border=True):
            plot_mode = "Interactive 3D Plot (drag to rotate)" if result.dimension == 3 else "Interactive 2D Plot"
            st.markdown(f"**{plot_mode}**")
            fig = build_vector_figure(result)
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displaylogo": False},
            )

    render_footer()

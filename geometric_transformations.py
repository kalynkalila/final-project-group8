"""
Geometric Transformations page for LINOVA.
Interactive image editor powered by homogeneous 3x3 matrix math (NumPy + Pillow).
"""

import matplotlib.pyplot as plt
import streamlit as st

from utils.styles import (
    get_matrix_icon_svg,
    render_footer,
    render_html,
    render_page_header,
)
from utils.transformations import (
    REFLECTION_AXES,
    TRANSFORMATIONS,
    build_coordinate_comparison_figure,
    create_sample_image,
    image_to_png_bytes,
    load_uploaded_image,
    matrix_to_latex,
    run_transformation,
)

# Default parameters for each transformation.
PARAM_DEFAULTS = {
    "geo_transform": "Rotation",
    "geo_angle": 30.0,
    "geo_sx": 1.2,
    "geo_sy": 0.85,
    "geo_axis": "Y-axis",
    "geo_shx": 0.35,
    "geo_shy": 0.0,
    "geo_tx": 40.0,
    "geo_ty": 25.0,
}


def _init_geo_state() -> None:
    for key, val in PARAM_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = val
    if "geo_uploader_key" not in st.session_state:
        st.session_state["geo_uploader_key"] = 0


def _reset_parameters() -> None:
    for key, val in PARAM_DEFAULTS.items():
        if key != "geo_transform":
            st.session_state[key] = val
    st.session_state.pop("geo_tx_slider", None)
    st.session_state.pop("geo_ty_slider", None)


def _clear_uploaded_image() -> None:
    st.session_state["geo_uploader_key"] += 1


def render_geometric_transformations() -> None:
    """Render the interactive image transformation studio."""
    _init_geo_state()

    render_page_header(
        title="Geometric Transformations",
        subtitle="Upload an image and apply real 3×3 homogeneous matrix transformations using NumPy and Pillow.",
        icon_svg=get_matrix_icon_svg(26),
        badge="5 Matrices",
    )

    # ------------------------------------------------------------------
    # Top row: Image Upload + Controls (left) | Matrix & Info (right)
    # ------------------------------------------------------------------
    ctrl_col, info_col = st.columns([1.05, 1.15], gap="large")

    with ctrl_col:
        with st.container(border=True):
            st.markdown("#### 1. Image Source")
            uploaded = st.file_uploader(
                "Upload a PNG or JPG image",
                type=["png", "jpg", "jpeg"],
                key=f"geo_uploader_{st.session_state['geo_uploader_key']}",
                help="Accepted formats: PNG, JPG, JPEG. Large images are smoothly resized (max 800 px) for instant previews.",
            )

            source_label = "Built-in Sample Graphic"
            if uploaded is not None:
                try:
                    source_img = load_uploaded_image(uploaded)
                    source_label = f"Uploaded: {uploaded.name}"
                except ValueError as err:
                    st.error(str(err), icon=":material/error:")
                    source_img = create_sample_image()
                    source_label = "Fallback Sample Graphic"
            else:
                source_img = create_sample_image()

            meta_c1, meta_c2 = st.columns([1.4, 1])
            meta_c1.caption(f"**{source_label}** ({source_img.size[0]}×{source_img.size[1]} px)")
            if uploaded is not None:
                meta_c2.button(
                    "Reset Image",
                    on_click=_clear_uploaded_image,
                    use_container_width=True,
                    type="secondary",
                    key="geo_reset_img_btn",
                )
            else:
                meta_c2.caption("Upload to replace")

        with st.container(border=True):
            st.markdown("#### 2. Transformation & Parameters")
            transformation = st.selectbox(
                "Select Transformation",
                options=TRANSFORMATIONS,
                key="geo_transform",
            )

            params = {}
            max_shift_x = max(100, int(source_img.size[0] * 0.6))
            max_shift_y = max(100, int(source_img.size[1] * 0.6))

            if transformation == "Rotation":
                angle = st.slider(
                    "Rotation Angle θ (degrees, counter-clockwise)",
                    min_value=-180.0,
                    max_value=180.0,
                    step=1.0,
                    key="geo_angle",
                )
                params["angle"] = angle

            elif transformation == "Scaling":
                sc1, sc2 = st.columns(2)
                sx = sc1.slider("Horizontal Scale (sx)", -2.5, 2.5, step=0.05, key="geo_sx")
                sy = sc2.slider("Vertical Scale (sy)", -2.5, 2.5, step=0.05, key="geo_sy")
                params["sx"] = sx
                params["sy"] = sy

            elif transformation == "Reflection":
                axis = st.radio(
                    "Reflection Axis",
                    options=REFLECTION_AXES,
                    horizontal=True,
                    key="geo_axis",
                )
                params["axis"] = axis

            elif transformation == "Shearing":
                sh1, sh2 = st.columns(2)
                shx = sh1.slider("Horizontal Shear (shx)", -1.5, 1.5, step=0.05, key="geo_shx")
                shy = sh2.slider("Vertical Shear (shy)", -1.5, 1.5, step=0.05, key="geo_shy")
                params["shx"] = shx
                params["shy"] = shy

            elif transformation == "Translation":
                clamped_tx = float(max(-max_shift_x, min(max_shift_x, st.session_state["geo_tx"])))
                clamped_ty = float(max(-max_shift_y, min(max_shift_y, st.session_state["geo_ty"])))
                if "geo_tx_slider" not in st.session_state:
                    st.session_state["geo_tx_slider"] = clamped_tx
                else:
                    st.session_state["geo_tx_slider"] = float(
                        max(-max_shift_x, min(max_shift_x, st.session_state["geo_tx_slider"]))
                    )
                if "geo_ty_slider" not in st.session_state:
                    st.session_state["geo_ty_slider"] = clamped_ty
                else:
                    st.session_state["geo_ty_slider"] = float(
                        max(-max_shift_y, min(max_shift_y, st.session_state["geo_ty_slider"]))
                    )

                tr1, tr2 = st.columns(2)
                tx = tr1.slider(
                    "Horizontal Shift tx (px)",
                    float(-max_shift_x),
                    float(max_shift_x),
                    step=5.0,
                    key="geo_tx_slider",
                )
                ty = tr2.slider(
                    "Vertical Shift ty (px)",
                    float(-max_shift_y),
                    float(max_shift_y),
                    step=5.0,
                    key="geo_ty_slider",
                )
                st.session_state["geo_tx"] = tx
                st.session_state["geo_ty"] = ty
                params["tx"] = tx
                params["ty"] = ty

            st.button(
                "Reset Parameters",
                on_click=_reset_parameters,
                type="secondary",
                use_container_width=True,
                key="geo_reset_params_btn",
            )

    # Compute the real matrix transformation.
    output = run_transformation(source_img, transformation, params)

    with info_col:
        with st.container(border=True):
            render_html(
                f"""
                <div class="linova-result-card">
                    <div class="linova-result-label">Homogeneous Transformation Matrix (3×3)</div>
                    <div class="linova-result-value">{transformation}</div>
                    <div class="linova-result-sub">det(M₂ₓ₂) = {output.determinant:.3f} &nbsp;•&nbsp; {"Singular (non-invertible)" if output.is_singular else "Invertible mapping"}</div>
                </div>
                """
            )

            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.caption("**Symbolic Matrix**")
                st.latex(output.formula_latex)
            with m_col2:
                st.caption("**Active Numeric Matrix**")
                st.latex(rf"M = {matrix_to_latex(output.matrix)}")

            st.markdown("**Mathematical Explanation**")
            st.caption(output.explanation)

            if output.is_singular:
                st.warning(
                    "This matrix is singular (det = 0), so the 2D image collapses onto a lower-dimensional line or point.",
                    icon=":material/warning:",
                )

            with st.expander("Transformed Corner Coordinates (x, y) → (x', y')", expanded=False):
                labels = ["Top-Left", "Top-Right", "Bottom-Right", "Bottom-Left"]
                rows = [
                    {
                        "Corner": lbl,
                        "Original (x, y)": f"({orig[0]:.1f}, {orig[1]:.1f})",
                        "Transformed (x', y')": f"({dest[0]:.1f}, {dest[1]:.1f})",
                    }
                    for lbl, (orig, dest) in zip(labels, output.corner_mapping)
                ]
                st.dataframe(rows, use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # Bottom row: Side-by-side Original vs Transformed Image Comparison
    # ------------------------------------------------------------------
    with st.container(border=True):
        head_c1, head_c2 = st.columns([2.2, 1])
        with head_c1:
            st.markdown("#### 3. Side-by-Side Image Comparison")
            st.caption(
                "Both images share identical canvas dimensions and centered Cartesian axes (+X right, +Y up)."
            )
        with head_c2:
            png_bytes = image_to_png_bytes(output.image)
            st.download_button(
                label="Download Transformed PNG",
                data=png_bytes,
                file_name=f"linova_{transformation.lower()}.png",
                mime="image/png",
                use_container_width=True,
                key="geo_download_btn",
            )

        fig = build_coordinate_comparison_figure(
            original=source_img,
            transformed=output.image,
            transformed_title=f"Transformed ({transformation})",
        )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    render_footer()

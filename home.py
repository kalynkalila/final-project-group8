"""
Home Dashboard page for LINOVA.
"""

from typing import Callable
import streamlit as st

from pages.about_team import render_team_cards
from utils.styles import (
    get_matrix_icon_svg,
    get_vector_icon_svg,
    load_logo_svg,
    render_footer,
    render_html,
)


def render_home(navigate_to: Callable[[str], None]) -> None:
    """Render the LINOVA landing dashboard."""
    logo_svg = load_logo_svg(56)
    vector_icon = get_vector_icon_svg(30)
    matrix_icon = get_matrix_icon_svg(30)

    # Hero card with logo, brand name, heading, tagline, and description.
    render_html(
        f"""
        <div class="linova-hero">
            <div class="linova-hero-inner">
                <div class="linova-brand-pill">
                    <span>An Interactive Linear Algebra Platform</span>
                </div>
                <div class="linova-hero-brand-row">
                    {logo_svg}
                    <div>
                        <div style="font-family:Poppins,Inter,sans-serif;font-size:0.9rem;font-weight:700;letter-spacing:0.12em;color:#6D5CE8;text-transform:uppercase;">LINOVA</div>
                        <div class="linova-hero-title">Welcome to LINOVA!</div>
                    </div>
                </div>
                <p class="linova-hero-tagline">Explore Mathematics. Visualize Possibilities.</p>
                <p class="linova-hero-desc">
                    Discover the beauty of Linear Algebra through interactive mathematical operations and geometric visualizations.
                </p>
                <div class="linova-stat-row">
                    <span class="linova-stat-chip"><strong>8</strong> Vector Operations</span>
                    <span class="linova-stat-chip"><strong>2D &amp; 3D</strong> Interactive Plots</span>
                    <span class="linova-stat-chip"><strong>5</strong> Matrix Transformations</span>
                    <span class="linova-stat-chip"><strong>NumPy</strong> Verified Math</span>
                </div>
            </div>
        </div>
        """
    )

    # Core interactive modules section.
    render_html(
        """
        <div class="linova-section-header">
            <div class="linova-section-title">Interactive Modules</div>
            <p class="linova-section-sub">Choose a workspace below to compute, transform, and visualize linear algebra concepts.</p>
        </div>
        """
    )

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        render_html(
            f"""
            <div class="linova-feature-card">
                <div>
                    <div class="linova-feature-top">
                        <div class="linova-icon-badge">{vector_icon}</div>
                        <span class="linova-pill-tag">2D &amp; 3D</span>
                    </div>
                    <div class="linova-feature-title">Vector Operations &amp; Visualization</div>
                    <p class="linova-feature-desc">
                        Perform vector calculations and explore mathematical results through interactive 2D and 3D visualizations.
                    </p>
                </div>
                <div class="linova-tag-row">
                    <span class="linova-mini-tag">Add &amp; Subtract</span>
                    <span class="linova-mini-tag">Dot &amp; Cross Product</span>
                    <span class="linova-mini-tag">Angle &amp; Projection</span>
                </div>
            </div>
            """
        )
        if st.button(
            "Open Vector Operations →",
            key="home_go_vectors",
            type="primary",
            use_container_width=True,
        ):
            navigate_to("Vector Operations")
            st.rerun()

    with col_right:
        render_html(
            f"""
            <div class="linova-feature-card">
                <div>
                    <div class="linova-feature-top">
                        <div class="linova-icon-badge">{matrix_icon}</div>
                        <span class="linova-pill-tag">3×3 Matrix</span>
                    </div>
                    <div class="linova-feature-title">Geometric Transformations</div>
                    <p class="linova-feature-desc">
                        Explore how matrices transform images through rotation, scaling, reflection, shearing, and translation.
                    </p>
                </div>
                <div class="linova-tag-row">
                    <span class="linova-mini-tag">Rotation &amp; Scaling</span>
                    <span class="linova-mini-tag">Reflection &amp; Shear</span>
                    <span class="linova-mini-tag">Translation</span>
                </div>
            </div>
            """
        )
        if st.button(
            "Open Geometric Transformations →",
            key="home_go_transforms",
            type="primary",
            use_container_width=True,
        ):
            navigate_to("Geometric Transformations")
            st.rerun()

    # Team preview section near the bottom of Home.
    render_html(
        """
        <div class="linova-section-header" style="margin-top:2.3rem;">
            <div class="linova-section-title">Meet Our Team</div>
            <p class="linova-section-sub">Created for our university Linear Algebra Final Project 2026.</p>
        </div>
        """
    )

    render_team_cards()

    _, btn_col, _ = st.columns([1.2, 1, 1.2])
    with btn_col:
        if st.button(
            "View Team Details →",
            key="home_go_team",
            type="secondary",
            use_container_width=True,
        ):
            navigate_to("Meet Our Team")
            st.rerun()

    render_footer()

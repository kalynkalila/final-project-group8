"""
Meet Our Team page and reusable team card grid for LINOVA.
"""

import html
import streamlit as st

from data.team import TEAM_MEMBERS, resolve_member_photo
from utils.styles import (
    get_team_icon_svg,
    image_to_data_uri,
    render_footer,
    render_html,
    render_page_header,
)


def _render_single_member_card(member: dict) -> None:
    """Render one team member card with real photo if uploaded, else initials avatar."""
    name = html.escape(str(member.get("name") or ""))
    student_id = html.escape(str(member.get("student_id") or ""))
    major = str(member.get("major") or "").strip()
    batch = html.escape(str(member.get("batch") or ""))
    initials = html.escape(str(member.get("initials") or "LN").upper()[:2])

    photo_path = resolve_member_photo(member)
    photo_uri = image_to_data_uri(photo_path) if photo_path else None

    if photo_uri:
        avatar_html = (
            f'<img class="linova-avatar-img" src="{photo_uri}" '
            f'alt="Portrait of {name}" />'
        )
    else:
        avatar_html = f'<div class="linova-avatar-initials">{initials}</div>'

    meta_lines = []
    if major:
        meta_lines.append(f"<div><strong>Major:</strong> {html.escape(major)}</div>")
    if batch:
        meta_lines.append(f"<div><strong>Batch:</strong> {batch}</div>")
    meta_html = "".join(meta_lines)

    render_html(
        f"""
        <div class="linova-team-card">
            <div class="linova-avatar-wrap">{avatar_html}</div>
            <div class="linova-member-name">{name}</div>
            <div class="linova-member-id">ID: {student_id}</div>
            <div class="linova-member-meta">{meta_html}</div>
        </div>
        """
    )


def render_team_cards() -> None:
    """Render exactly three responsive team member cards horizontally on desktop."""
    cols = st.columns(3, gap="medium")
    for col, member in zip(cols, TEAM_MEMBERS[:3]):
        with col:
            _render_single_member_card(member)


def render_about_team() -> None:
    """Render the standalone Meet Our Team page."""
    render_page_header(
        title="Meet Our Team",
        subtitle="The students behind LINOVA — Linear Algebra Final Project 2026.",
        icon_svg=get_team_icon_svg(26),
        badge="Batch 2025",
    )

    render_team_cards()

    st.write("")
    with st.container(border=True):
        st.markdown("#### Project Overview")
        col1, col2 = st.columns(2, gap="large")
        with col1:
            st.markdown(
                """
                **LINOVA** (*Explore Mathematics. Visualize Possibilities.*) is an
                interactive web application designed for our university Linear Algebra
                Final Project. It pairs exact NumPy computation with intuitive 2D/3D
                geometric visualizations and real matrix-based image processing.
                """
            )
        with col2:
            st.markdown(
                """
                - **Vector Module:** 8 core operations with live 2D/3D Plotly plots
                - **Transformation Module:** 5 homogeneous 3×3 matrix image transforms
                - **Technology Stack:** Python, Streamlit, NumPy, Plotly, Matplotlib, Pillow
                """
            )

    with st.expander("How to upload or update team profile photos", expanded=False):
        st.markdown(
            """
            1. Place each member's real photo in `assets/team/` using:
               - `azka_rizuma.jpg` (or `.png`)
               - `kalyn_kalila.jpg` (or `.png`)
               - `salsabila_nur_rahmadhany.jpg` (or `.png`)
            2. Refresh the app — LINOVA automatically replaces the initials avatar with the uploaded portrait.
            3. Member names, student IDs, majors, and batches can be edited directly in `data/team.py`.
            """
        )

    render_footer()

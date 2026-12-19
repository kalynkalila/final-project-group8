"""
LINOVA — Interactive Linear Algebra Web Application
Entry point and sidebar navigation router.

Run locally with:
    streamlit run app.py
"""

import inspect
import streamlit as st

from utils.styles import (
    get_logo_data_uri,
    inject_global_css,
    load_logo_svg,
    render_html,
)

# Configure browser title, favicon, and layout before any other Streamlit calls.
st.set_page_config(
    page_title="LINOVA",
    page_icon=get_logo_data_uri(),
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()

# Navigation configuration in exact required sidebar order.
NAV_ITEMS = [
    ("Home", ":material/home:"),
    ("Vector Operations", ":material/north_east:"),
    ("Geometric Transformations", ":material/transform:"),
    ("Meet Our Team", ":material/groups:"),
]
VALID_PAGES = [label for label, _ in NAV_ITEMS]

_BUTTON_SUPPORTS_ICON = "icon" in inspect.signature(st.button).parameters


def navigate_to(page_name: str) -> None:
    """Update active route in session state."""
    if page_name in VALID_PAGES:
        st.session_state["current_page"] = page_name


if "current_page" not in st.session_state or st.session_state["current_page"] not in VALID_PAGES:
    st.session_state["current_page"] = "Home"


def render_sidebar() -> str:
    """Render LINOVA logo, brand identity, and purple-highlighted navigation."""
    active_page = st.session_state["current_page"]

    with st.sidebar:
        logo_svg = load_logo_svg(44)
        render_html(
            f"""
            <div class="linova-sidebar-brand">
                {logo_svg}
                <div>
                    <div class="linova-sidebar-brand-title">LINOVA</div>
                    <div class="linova-sidebar-brand-sub">An Interactive Linear Algebra Platform</div>
                </div>
            </div>
            <div class="linova-nav-label">Navigation</div>
            """
        )

        for label, icon in NAV_ITEMS:
            is_active = active_page == label
            btn_kwargs = {
                "label": label,
                "key": f"nav_{label.lower().replace(' ', '_')}",
                "type": "primary" if is_active else "secondary",
                "use_container_width": True,
            }
            if _BUTTON_SUPPORTS_ICON:
                btn_kwargs["icon"] = icon
            if st.button(**btn_kwargs):
                if active_page != label:
                    navigate_to(label)
                    st.rerun()

        render_html(
            """
            <div class="linova-sidebar-footer">
                <strong>Explore Mathematics.<br/>Visualize Possibilities.</strong>
                <div style="margin-top:0.4rem;">Linear Algebra Final Project 2026</div>
            </div>
            """
        )

    return st.session_state["current_page"]


def main() -> None:
    """Route to the active page module."""
    current = render_sidebar()

    if current == "Home":
        from pages.home import render_home

        render_home(navigate_to)
    elif current == "Vector Operations":
        from pages.vector_operations import render_vector_operations

        render_vector_operations()
    elif current == "Geometric Transformations":
        from pages.geometric_transformations import render_geometric_transformations

        render_geometric_transformations()
    elif current == "Meet Our Team":
        from pages.about_team import render_about_team

        render_about_team()


if __name__ == "__main__":
    main()

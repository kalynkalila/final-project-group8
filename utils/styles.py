"""
LINOVA visual identity, exact purple/lavender light-mode CSS, SVG logo,
mathematical icons, and reusable HTML layout helpers.
"""

from pathlib import Path
from typing import Optional
import base64
import html

import streamlit as st

# Exact brand color palette required by the specification.
PALETTE = {
    "primary": "#6D5CE8",
    "deep": "#312E81",
    "lavender": "#A78BFA",
    "soft_lavender": "#EDE9FE",
    "background": "#F8F7FC",
    "white": "#FFFFFF",
    "text_main": "#27243A",
    "text_secondary": "#858197",
    "border": "#E8E4F6",
    "border_strong": "#D7D0F0",
}

LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "linova_logo.svg"


def load_logo_svg(size: int = 44) -> str:
    """Return inline SVG markup for the LINOVA geometric logo."""
    if LOGO_PATH.is_file():
        svg = LOGO_PATH.read_text(encoding="utf-8")
        svg = svg.replace('width="64"', f'width="{size}"').replace(
            'height="64"', f'height="{size}"'
        )
        return svg.strip()

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
        f'width="{size}" height="{size}" role="img" aria-label="LINOVA Logo">'
        '<rect x="2" y="2" width="60" height="60" rx="16" fill="#6D5CE8"/>'
        '<line x1="22" y1="42" x2="22" y2="19" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round"/>'
        '<line x1="22" y1="42" x2="43" y2="42" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round"/>'
        '<line x1="22" y1="42" x2="40" y2="22" stroke="#A78BFA" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="22" cy="42" r="4" fill="#312E81" stroke="#FFFFFF" stroke-width="2"/>'
        "</svg>"
    )


def get_logo_data_uri() -> str:
    """Return a data URI for using the LINOVA logo as a favicon or <img>."""
    svg = load_logo_svg(64)
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def get_vector_icon_svg(size: int = 28, color: str = "#6D5CE8") -> str:
    """Clean geometric SVG icon representing 2D/3D vectors."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M4 20 L4 4"/>'
        '<path d="M4 20 L20 20"/>'
        '<path d="M4 20 L17 7"/>'
        '<path d="M12 7 L17 7 L17 12"/>'
        '<path d="M4 20 L19 15" stroke="#A78BFA"/>'
        '<path d="M15.5 13.5 L19 15 L16.8 18" stroke="#A78BFA"/>'
        '<circle cx="4" cy="20" r="1.6" fill="#312E81" stroke="#312E81"/>'
        "</svg>"
    )


def get_matrix_icon_svg(size: int = 28, color: str = "#6D5CE8") -> str:
    """Clean geometric SVG icon representing matrix image transformations."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<rect x="4" y="4" width="9" height="9" rx="1.5" stroke-dasharray="2.2 2" stroke="#A78BFA"/>'
        '<polygon points="10,7 20,9 17,20 7,17" fill="#EDE9FE" fill-opacity="0.7" stroke="#6D5CE8"/>'
        '<path d="M16 4 C18.5 4.6 20 6.2 20.5 8" stroke="#312E81" stroke-width="1.8"/>'
        '<polyline points="18.3,7.3 20.6,8.2 21,5.8" stroke="#312E81" stroke-width="1.8"/>'
        "</svg>"
    )


def get_team_icon_svg(size: int = 22, color: str = "#6D5CE8") -> str:
    """Minimal team icon SVG."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87" stroke="#A78BFA"/>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75" stroke="#A78BFA"/>'
        "</svg>"
    )


def image_to_data_uri(image_path: Path) -> Optional[str]:
    """Read an image file from disk and return it as a base64 data URI."""
    try:
        raw = image_path.read_bytes()
    except OSError:
        return None
    suffix = image_path.suffix.lower()
    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(suffix, "image/png")
    encoded = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def render_html(markup: str) -> None:
    """Render clean single-block HTML without triggering Markdown code blocks."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_global_css() -> None:
    """Inject LINOVA's light-mode SaaS design system CSS."""
    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap');

:root {{
    --linova-primary: {PALETTE["primary"]};
    --linova-primary-hover: #5A48DB;
    --linova-deep: {PALETTE["deep"]};
    --linova-lavender: {PALETTE["lavender"]};
    --linova-soft-lavender: {PALETTE["soft_lavender"]};
    --linova-bg: {PALETTE["background"]};
    --linova-white: {PALETTE["white"]};
    --linova-text: {PALETTE["text_main"]};
    --linova-muted: {PALETTE["text_secondary"]};
    --linova-border: {PALETTE["border"]};
    --linova-shadow: 0 6px 24px rgba(49, 46, 129, 0.055);
    --linova-shadow-hover: 0 12px 32px rgba(109, 92, 232, 0.13);
}}

html, body, [class*="css"], .stApp {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    background-color: var(--linova-bg) !important;
    color: var(--linova-text) !important;
    color-scheme: light !important;
}}

/* Main container spacing */
.main .block-container {{
    padding-top: 2rem;
    padding-bottom: 2.5rem;
    max-width: 1220px;
}}

/* Headings */
h1, h2, h3, h4 {{
    font-family: 'Poppins', 'Inter', sans-serif !important;
    color: var(--linova-text) !important;
    letter-spacing: -0.02em;
}}

/* Top header strip clean-up (keep sidebar toggle visible) */
header[data-testid="stHeader"] {{
    background-color: rgba(248, 247, 252, 0.85) !important;
    backdrop-filter: blur(8px);
}}

/* Sidebar surface */
section[data-testid="stSidebar"] {{
    background-color: var(--linova-white) !important;
    border-right: 1px solid var(--linova-border) !important;
    box-shadow: 2px 0 18px rgba(49, 46, 129, 0.03);
}}

section[data-testid="stSidebar"] > div:first-child {{
    padding-top: 1.4rem;
    padding-left: 1rem;
    padding-right: 1rem;
}}

/* Hide Streamlit default multipage nav if present */
div[data-testid="stSidebarNav"] {{
    display: none !important;
}}

/* Sidebar brand block */
.linova-sidebar-brand {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.4rem 0.35rem 1rem 0.35rem;
    margin-bottom: 0.75rem;
    border-bottom: 1px solid var(--linova-border);
}}

.linova-sidebar-brand-title {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--linova-deep);
    line-height: 1.1;
    letter-spacing: 0.02em;
}}

.linova-sidebar-brand-sub {{
    font-size: 0.72rem;
    color: var(--linova-muted);
    margin-top: 0.15rem;
    line-height: 1.25;
}}

.linova-nav-label {{
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--linova-muted);
    padding: 0.4rem 0.5rem 0.35rem 0.5rem;
}}

/* Sidebar navigation buttons */
section[data-testid="stSidebar"] .stButton > button {{
    width: 100%;
    border-radius: 12px !important;
    padding: 0.62rem 0.9rem !important;
    font-size: 0.91rem !important;
    font-weight: 500 !important;
    border: 1px solid transparent !important;
    transition: all 0.18s ease !important;
    display: flex !important;
    justify-content: flex-start !important;
    text-align: left !important;
    margin-bottom: 0.12rem !important;
    box-shadow: none !important;
}}

section[data-testid="stSidebar"] .stButton > button p {{
    width: 100%;
    text-align: left !important;
    margin: 0 !important;
}}

/* Inactive sidebar button */
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
    background-color: transparent !important;
    color: var(--linova-text) !important;
}}

section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
    background-color: var(--linova-soft-lavender) !important;
    color: var(--linova-deep) !important;
}}

/* Active sidebar button */
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background-color: var(--linova-primary) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 6px 16px rgba(109, 92, 232, 0.28) !important;
}}

section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
    background-color: var(--linova-primary-hover) !important;
    color: #FFFFFF !important;
}}

.linova-sidebar-footer {{
    margin-top: 2rem;
    padding: 0.85rem;
    border-radius: 14px;
    background-color: var(--linova-bg);
    border: 1px solid var(--linova-border);
    font-size: 0.74rem;
    color: var(--linova-muted);
    line-height: 1.45;
}}

.linova-sidebar-footer strong {{
    color: var(--linova-deep);
    font-weight: 600;
}}

/* Main area buttons */
.main .stButton > button {{
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1.15rem !important;
    transition: all 0.18s ease !important;
}}

.main .stButton > button[kind="primary"] {{
    background-color: var(--linova-primary) !important;
    border: 1px solid var(--linova-primary) !important;
    color: #FFFFFF !important;
    box-shadow: 0 4px 14px rgba(109, 92, 232, 0.24) !important;
}}

.main .stButton > button[kind="primary"]:hover {{
    background-color: var(--linova-primary-hover) !important;
    border-color: var(--linova-primary-hover) !important;
    transform: translateY(-1px);
}}

.main .stButton > button[kind="secondary"] {{
    background-color: var(--linova-white) !important;
    border: 1px solid var(--linova-border-strong, #D7D0F0) !important;
    color: var(--linova-deep) !important;
}}

.main .stButton > button[kind="secondary"]:hover {{
    background-color: var(--linova-soft-lavender) !important;
    border-color: var(--linova-lavender) !important;
}}

.main .stDownloadButton > button {{
    border-radius: 12px !important;
    background-color: var(--linova-soft-lavender) !important;
    border: 1px solid #D5CBFB !important;
    color: var(--linova-deep) !important;
    font-weight: 600 !important;
}}

.main .stDownloadButton > button:hover {{
    background-color: var(--linova-primary) !important;
    color: #FFFFFF !important;
    border-color: var(--linova-primary) !important;
}}

/* Streamlit bordered containers as sleek white cards */
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: var(--linova-white) !important;
    border: 1px solid var(--linova-border) !important;
    border-radius: 18px !important;
    box-shadow: var(--linova-shadow) !important;
    padding: 0.35rem 0.5rem;
}}

/* Hero section */
.linova-hero {{
    background-color: var(--linova-white);
    border: 1px solid var(--linova-border);
    border-radius: 24px;
    padding: 2.3rem 2.5rem;
    box-shadow: var(--linova-shadow);
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}}

.linova-hero::after {{
    content: "";
    position: absolute;
    top: -70px;
    right: -70px;
    width: 240px;
    height: 240px;
    border-radius: 999px;
    background: var(--linova-soft-lavender);
    opacity: 0.55;
    pointer-events: none;
}}

.linova-hero-inner {{
    position: relative;
    z-index: 1;
}}

.linova-brand-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    background-color: var(--linova-soft-lavender);
    color: var(--linova-deep);
    padding: 0.32rem 0.85rem 0.32rem 0.42rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-bottom: 1.1rem;
    letter-spacing: 0.01em;
}}

.linova-hero-brand-row {{
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 0.85rem;
    flex-wrap: wrap;
}}

.linova-hero-title {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: clamp(1.85rem, 3.2vw, 2.65rem);
    font-weight: 700;
    color: var(--linova-deep);
    line-height: 1.15;
    margin: 0 0 0.45rem 0;
}}

.linova-hero-tagline {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.12rem;
    font-weight: 500;
    color: var(--linova-primary);
    margin: 0 0 0.75rem 0;
}}

.linova-hero-desc {{
    font-size: 1rem;
    color: var(--linova-muted);
    line-height: 1.65;
    max-width: 680px;
    margin: 0;
}}

.linova-stat-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
    margin-top: 1.45rem;
}}

.linova-stat-chip {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.42rem 0.85rem;
    border-radius: 10px;
    background-color: var(--linova-bg);
    border: 1px solid var(--linova-border);
    font-size: 0.82rem;
    color: var(--linova-text);
    font-weight: 500;
}}

.linova-stat-chip strong {{
    color: var(--linova-primary);
    font-weight: 700;
}}

/* Section headers */
.linova-section-header {{
    margin: 1.85rem 0 0.9rem 0;
}}

.linova-section-title {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.32rem;
    font-weight: 700;
    color: var(--linova-deep);
    margin: 0 0 0.2rem 0;
}}

.linova-section-sub {{
    font-size: 0.9rem;
    color: var(--linova-muted);
    margin: 0;
}}

/* Page header */
.linova-page-header {{
    background-color: var(--linova-white);
    border: 1px solid var(--linova-border);
    border-radius: 20px;
    padding: 1.45rem 1.75rem;
    margin-bottom: 1.3rem;
    box-shadow: var(--linova-shadow);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
}}

.linova-page-header-left {{
    display: flex;
    align-items: center;
    gap: 1rem;
}}

.linova-icon-badge {{
    width: 52px;
    height: 52px;
    border-radius: 14px;
    background-color: var(--linova-soft-lavender);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}

.linova-page-title {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.48rem;
    font-weight: 700;
    color: var(--linova-deep);
    margin: 0 0 0.18rem 0;
    line-height: 1.2;
}}

.linova-page-sub {{
    font-size: 0.9rem;
    color: var(--linova-muted);
    margin: 0;
}}

.linova-pill-tag {{
    display: inline-block;
    padding: 0.26rem 0.7rem;
    border-radius: 999px;
    background-color: var(--linova-soft-lavender);
    color: var(--linova-primary);
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}}

/* Feature cards on Home */
.linova-feature-card {{
    background-color: var(--linova-white);
    border: 1px solid var(--linova-border);
    border-radius: 20px;
    padding: 1.55rem 1.65rem 1.25rem 1.65rem;
    box-shadow: var(--linova-shadow);
    margin-bottom: 0.65rem;
    min-height: 222px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}

.linova-feature-top {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 1rem;
}}

.linova-feature-title {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.18rem;
    font-weight: 700;
    color: var(--linova-deep);
    margin: 0 0 0.45rem 0;
}}

.linova-feature-desc {{
    font-size: 0.92rem;
    color: var(--linova-muted);
    line-height: 1.6;
    margin: 0 0 0.95rem 0;
}}

.linova-tag-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
}}

.linova-mini-tag {{
    font-size: 0.73rem;
    font-weight: 500;
    color: var(--linova-deep);
    background-color: var(--linova-bg);
    border: 1px solid var(--linova-border);
    border-radius: 8px;
    padding: 0.2rem 0.55rem;
}}

/* Team profile cards */
.linova-team-card {{
    background-color: var(--linova-white);
    border: 1px solid var(--linova-border);
    border-radius: 20px;
    padding: 1.65rem 1.35rem 1.5rem 1.35rem;
    box-shadow: var(--linova-shadow);
    text-align: center;
    height: 100%;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    margin-bottom: 0.75rem;
}}

.linova-team-card:hover {{
    transform: translateY(-3px);
    box-shadow: var(--linova-shadow-hover);
}}

.linova-avatar-wrap {{
    width: 140px;
    height: 140px;
    aspect-ratio: 1 / 1;
    margin: 0 auto 1rem auto;
    padding: 0;
    background: transparent;
    border: 2px solid var(--linova-lavender);
    border-radius: 50%;
    overflow: hidden;
    box-sizing: content-box;
    display: block;
    position: relative;
    flex-shrink: 0;
}}

.linova-avatar-initials {{
    width: 100%;
    height: 100%;
    aspect-ratio: 1 / 1;
    border-radius: 50%;
    background-color: var(--linova-soft-lavender);
    color: var(--linova-deep);
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    letter-spacing: 0.04em;
    margin: 0;
    padding: 0;
}}

.linova-team-card .linova-avatar-wrap img.linova-avatar-img {{
    width: 100% !important;
    height: 100% !important;
    max-width: none !important;
    max-height: none !important;
    aspect-ratio: 1 / 1;
    object-fit: cover !important;
    object-position: center !important;
    border-radius: 0 !important;
    display: block !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
}}

.linova-member-name {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.06rem;
    font-weight: 700;
    color: var(--linova-deep);
    margin: 0 0 0.3rem 0;
    line-height: 1.3;
}}

.linova-member-id {{
    display: inline-block;
    font-size: 0.79rem;
    font-weight: 600;
    color: var(--linova-primary);
    background-color: var(--linova-soft-lavender);
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    margin-bottom: 0.85rem;
    letter-spacing: 0.02em;
}}

.linova-member-meta {{
    font-size: 0.83rem;
    color: var(--linova-muted);
    line-height: 1.55;
    border-top: 1px solid var(--linova-border);
    padding-top: 0.75rem;
    margin-top: 0.2rem;
}}

.linova-member-meta strong {{
    color: var(--linova-text);
    font-weight: 600;
}}

/* Result highlight box */
.linova-result-card {{
    background-color: var(--linova-soft-lavender);
    border: 1px solid #D8CFFA;
    border-radius: 16px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.85rem;
}}

.linova-result-label {{
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--linova-primary);
    margin-bottom: 0.25rem;
}}

.linova-result-value {{
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 1.38rem;
    font-weight: 700;
    color: var(--linova-deep);
    word-break: break-word;
}}

.linova-result-sub {{
    font-size: 0.85rem;
    color: var(--linova-muted);
    margin-top: 0.25rem;
}}

/* Footer */
.linova-footer {{
    margin-top: 2.6rem;
    padding: 1.15rem 1.25rem;
    border-top: 1px solid var(--linova-border);
    text-align: center;
    font-size: 0.84rem;
    color: var(--linova-muted);
}}

.linova-footer strong {{
    color: var(--linova-deep);
    font-weight: 600;
}}

/* Form controls */
.stNumberInput input, .stTextInput input, div[data-baseweb="select"] > div {{
    background-color: var(--linova-white) !important;
    border-color: var(--linova-border) !important;
    border-radius: 10px !important;
    color: var(--linova-text) !important;
}}

.stNumberInput input:focus, .stTextInput input:focus {{
    border-color: var(--linova-primary) !important;
    box-shadow: 0 0 0 2px rgba(109, 92, 232, 0.16) !important;
}}

/* File uploader polish */
div[data-testid="stFileUploader"] section {{
    background-color: var(--linova-bg) !important;
    border: 1.5px dashed var(--linova-lavender) !important;
    border-radius: 14px !important;
}}

/* Tabs */
button[data-baseweb="tab"] {{
    color: var(--linova-muted) !important;
    font-weight: 600 !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    color: var(--linova-primary) !important;
}}

/* Mobile responsiveness */
@media (max-width: 768px) {{
    .main .block-container {{
        padding-top: 1.15rem;
        padding-left: 0.9rem;
        padding-right: 0.9rem;
    }}
    .linova-hero {{
        padding: 1.45rem 1.25rem;
    }}
    .linova-page-header {{
        padding: 1.15rem 1.2rem;
    }}
    .linova-feature-card {{
        min-height: auto;
    }}
}}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, icon_svg: str, badge: str) -> None:
    """Render a consistent header card at the top of subpages."""
    render_html(
        f"""
        <div class="linova-page-header">
            <div class="linova-page-header-left">
                <div class="linova-icon-badge">{icon_svg}</div>
                <div>
                    <div class="linova-page-title">{html.escape(title)}</div>
                    <p class="linova-page-sub">{html.escape(subtitle)}</p>
                </div>
            </div>
            <span class="linova-pill-tag">{html.escape(badge)}</span>
        </div>
        """
    )


def render_footer() -> None:
    """Render the official LINOVA footer."""
    render_html(
        """
        <div class="linova-footer">
            <strong>LINOVA</strong> | Linear Algebra Final Project 2026
        </div>
        """
    )

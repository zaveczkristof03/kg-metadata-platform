"""Közös Streamlit UI segédfüggvények."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

try:
    from streamlit_option_menu import option_menu
except ImportError:  # pragma: no cover - csak hiányzó csomag esetén fut.
    option_menu = None


ASSET_DIR = Path("assets")
CSS_PATH = ASSET_DIR / "custom.css"
LOGO_PATH = ASSET_DIR / "logo.png"

PAGE_TARGETS = {
    "Kezdőlap": "app.py",
    "Katalógus": "pages/1_Catalog.py",
    "Statisztikák": "pages/2_Statistics.py",
    "Összehasonlítás": "pages/3_Comparison.py",
    "Dokumentáció": "pages/4_Documentation.py",
}


def apply_page_config(title: str) -> None:
    """Egységes oldalbeállítás széles layouttal."""
    st.set_page_config(
        page_title=f"{title} | ECG MetaData Explorer",
        page_icon="assets/logo.png",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def load_custom_css() -> None:
    """Betölti az alkalmazás saját CSS szabályait."""
    if CSS_PATH.exists():
        st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def render_theme_selector() -> None:
    """Világos és sötét megjelenési mód közötti kapcsolót ad."""
    current_theme = st.session_state.get("theme_mode", "Sötét")
    selected_theme = st.sidebar.radio(
        "Megjelenés",
        options=["Sötét", "Világos"],
        index=0 if current_theme == "Sötét" else 1,
        horizontal=True,
        key="theme_mode",
        help="A Streamlit komponensek mellett a saját kártyák színvilágát is módosítja.",
    )
    theme_class = "theme-dark" if selected_theme == "Sötét" else "theme-light"
    st.markdown(f"<div class='{theme_class}'></div>", unsafe_allow_html=True)


def render_sidebar_navigation(current_page: str) -> None:
    """Egyedi navigációt jelenít meg a Streamlit többoldalas apphoz."""
    if LOGO_PATH.exists():
        st.sidebar.image(str(LOGO_PATH), use_container_width=True)

    st.sidebar.markdown("### ECG MetaData Explorer")

    options = list(PAGE_TARGETS.keys())
    default_index = options.index(current_page) if current_page in options else 0

    if option_menu is None:
        for label, target in PAGE_TARGETS.items():
            st.sidebar.page_link(target, label=label)
        return

    selected = option_menu(
        menu_title=None,
        options=options,
        icons=["house", "database", "bar-chart", "columns-gap", "book"],
        default_index=default_index,
        orientation="vertical",
        styles={
            "container": {"padding": "0", "background-color": "transparent"},
            "icon": {"color": "#60A5FA", "font-size": "16px"},
            "nav-link": {
                "font-size": "14px",
                "text-align": "left",
                "margin": "4px 0",
                "border-radius": "8px",
                "--hover-color": "rgba(96, 165, 250, 0.14)",
            },
            "nav-link-selected": {"background-color": "#2563EB"},
        },
    )

    if selected != current_page:
        st.switch_page(PAGE_TARGETS[selected])


def render_page_header(title: str, subtitle: str) -> None:
    """Oldalfejlécet rajzol konzisztens stílusban."""
    st.markdown(
        f"""
        <section class="page-header">
            <p class="eyebrow">Tudományos EKG metaadat portál</p>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(message: str) -> None:
    """Felhasználóbarát üres állapotot jelenít meg."""
    st.info(message)

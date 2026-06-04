"""Metrikakártyák és adatminőségi indikátorok."""

from __future__ import annotations

import streamlit as st


def render_metric_cards(statistics: dict[str, float | int]) -> None:
    """A fő dashboard mutatóit jeleníti meg kártyasorban."""
    cards = [
        ("Elérhető adatbázisok", statistics.get("database_count", 0), "Metaadat rekord"),
        ("Összes alany", statistics.get("total_subjects", 0), "Kutatási populáció"),
        ("Átlagos frekvencia", f"{statistics.get('average_frequency', 0)} Hz", "Mintavételezés"),
        ("Átlagos elvezetés", statistics.get("average_leads", 0), "Lead szám"),
    ]

    columns = st.columns(4)
    for column, (label, value, caption) in zip(columns, cards, strict=True):
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <span>{caption}</span>
                    <strong>{value}</strong>
                    <p>{label}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_quality_indicators(quality: dict[str, int]) -> None:
    """Adatminőségi státuszt jelenít meg a sidebarban."""
    st.sidebar.markdown("#### Adatminőség")
    st.sidebar.caption(f"Hiányzó értékek: {quality.get('missing_values', 0)}")
    st.sidebar.caption(f"Érvénytelen URL-ek: {quality.get('invalid_urls', 0)}")
    st.sidebar.caption(f"Nulla numerikus értékek: {quality.get('zero_numeric_values', 0)}")

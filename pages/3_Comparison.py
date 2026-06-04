"""Adatbázis összehasonlító oldal."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import comparison_bar, comparison_radar
from components.filters import render_sidebar_filters
from components.metrics import render_quality_indicators
from components.ui import (
    apply_page_config,
    load_custom_css,
    render_empty_state,
    render_page_header,
    render_sidebar_navigation,
    render_theme_selector,
)
from services.data_loader import load_ecg_data, validate_data_quality
from services.filtering import apply_filters


def build_summary(data: pd.DataFrame) -> str:
    """Rövid szöveges értékelést készít az összehasonlított adatbázisokról."""
    largest = data.loc[data["Alanyok száma"].idxmax()]
    fastest = data.loc[data["Frekvencia(hz)"].idxmax()]
    most_leads = data.loc[data["Elvezetés(lead)"].idxmax()]

    return (
        f"A legnagyobb populációt a(z) {largest['Adatbázis neve']} tartalmazza "
        f"({largest['Alanyok száma']} alany). A legmagasabb mintavételi frekvencia "
        f"a(z) {fastest['Adatbázis neve']} esetében látható ({fastest['Frekvencia(hz)']} Hz), "
        f"míg az elvezetésszám alapján a(z) {most_leads['Adatbázis neve']} a legerősebb "
        f"jelölt ({most_leads['Elvezetés(lead)']} lead)."
    )


def main() -> None:
    """Legfeljebb három adatbázis összehasonlítása."""
    apply_page_config("Összehasonlítás")
    load_custom_css()

    render_sidebar_navigation("Összehasonlítás")
    render_theme_selector()

    data = load_ecg_data()
    filters = render_sidebar_filters(data)
    filtered_data = apply_filters(data, **filters)
    render_quality_indicators(validate_data_quality(data))

    render_page_header(
        "Adatbázis összehasonlítás",
        "Válassz ki legfeljebb három adatbázist, és vizsgáld meg a kutatási használhatóság fő dimenzióit.",
    )

    if filtered_data.empty:
        render_empty_state("A jelenlegi szűrők mellett nincs összehasonlítható adatbázis.")
        return

    selected_names = st.multiselect(
        "Összehasonlítandó adatbázisok",
        options=filtered_data["Adatbázis neve"].tolist(),
        default=filtered_data["Adatbázis neve"].head(3).tolist(),
        max_selections=3,
        help="A radar chart legfeljebb három adatbázis esetén marad jól értelmezhető.",
    )

    if not selected_names:
        render_empty_state("Válassz legalább egy adatbázist az összehasonlításhoz.")
        return

    comparison_data = filtered_data[filtered_data["Adatbázis neve"].isin(selected_names)].copy()

    st.markdown("### Összehasonlító tábla")
    st.dataframe(
        comparison_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Forrás linkje": st.column_config.LinkColumn("Forrás linkje"),
            "Adatbázis linkje(lightwave)": st.column_config.LinkColumn("LightWAVE link"),
        },
    )

    st.markdown("### Kvantitatív összevetés")
    st.plotly_chart(comparison_radar(comparison_data), use_container_width=True)

    chart_columns = st.columns(3)
    metrics = ["Alanyok száma", "Frekvencia(hz)", "Elvezetés(lead)"]
    for column, metric in zip(chart_columns, metrics, strict=True):
        with column:
            st.plotly_chart(comparison_bar(comparison_data, metric), use_container_width=True)

    st.markdown("### Értelmező összefoglaló")
    st.markdown(
        f"""
        <div class="detail-card">
            <div>
                <span class="eyebrow">Erősségek és kompromisszumok</span>
                <h3>Kutatási döntéstámogatás</h3>
                <p>{build_summary(comparison_data)}</p>
            </div>
            <div class="detail-grid">
                <div><span>Vizsgált adatbázis</span><strong>{len(comparison_data)}</strong></div>
                <div><span>Összes alany</span><strong>{int(comparison_data["Alanyok száma"].sum())}</strong></div>
                <div><span>Átlag frekvencia</span><strong>{round(float(comparison_data["Frekvencia(hz)"].mean()), 1)} Hz</strong></div>
                <div><span>Max lead</span><strong>{int(comparison_data["Elvezetés(lead)"].max())}</strong></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

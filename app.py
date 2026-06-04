"""ECG MetaData Explorer főoldal."""

from __future__ import annotations

import streamlit as st

from components.filters import render_sidebar_filters
from components.metrics import render_metric_cards, render_quality_indicators
from components.ui import (
    apply_page_config,
    load_custom_css,
    render_page_header,
    render_sidebar_navigation,
    render_theme_selector,
)
from services.data_loader import calculate_statistics, load_ecg_data, validate_data_quality
from services.filtering import apply_filters


def main() -> None:
    """Alkalmazás kezdőlapja rövid áttekintéssel."""
    apply_page_config("Kezdőlap")
    load_custom_css()

    render_sidebar_navigation("Kezdőlap")
    render_theme_selector()

    data = load_ecg_data()
    filters = render_sidebar_filters(data)
    filtered_data = apply_filters(data, **filters)

    render_quality_indicators(validate_data_quality(data))
    render_page_header(
        "ECG MetaData Explorer",
        (
            "Kutatói célú, magyar nyelvű metaadat portál nyilvánosan elérhető "
            "EKG adatbázisok kereséséhez, szűréséhez, összehasonlításához és "
            "interaktív LightWAVE alapú megjelenítéséhez."
        ),
    )

    if data.empty:
        st.error("A data/ekg_adatbazis.csv fájl nem található vagy nem olvasható.")
        return

    render_metric_cards(calculate_statistics(filtered_data))

    st.markdown("### Kutatói munkafolyamat")
    columns = st.columns(3)
    cards = [
        (
            "Katalógus",
            "Metaadat-tábla kereséssel, kattintható forráslinkekkel, exporttal és LightWAVE nézettel.",
        ),
        (
            "Statisztikák",
            "Interaktív Plotly dashboard alanyszám, frekvencia, betegségfókusz és annotáció szerint.",
        ),
        (
            "Összehasonlítás",
            "Legfeljebb három adatbázis egymás melletti vizsgálata radar és oszlopdiagramokkal.",
        ),
    ]
    for column, (title, body) in zip(columns, cards, strict=True):
        with column:
            st.markdown(
                f"""
                <div class="info-card">
                    <h3>{title}</h3>
                    <p>{body}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.caption(f"Jelenlegi szűrés eredménye: {len(filtered_data)} adatbázis.")


if __name__ == "__main__":
    main()

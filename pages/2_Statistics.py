"""Statisztikai dashboard oldal."""

from __future__ import annotations

import streamlit as st

from components.charts import (
    annotation_donut,
    disease_distribution,
    frequency_histogram,
    lead_box_plot,
    subject_distribution,
    top_subject_databases,
)
from components.filters import render_sidebar_filters
from components.metrics import render_metric_cards, render_quality_indicators
from components.ui import (
    apply_page_config,
    load_custom_css,
    render_empty_state,
    render_page_header,
    render_sidebar_navigation,
    render_theme_selector,
)
from services.data_loader import calculate_statistics, load_ecg_data, validate_data_quality
from services.filtering import apply_filters


def main() -> None:
    """Interaktív Plotly statisztikai nézet."""
    apply_page_config("Statisztikák")
    load_custom_css()

    render_sidebar_navigation("Statisztikák")
    render_theme_selector()

    data = load_ecg_data()
    filters = render_sidebar_filters(data)
    filtered_data = apply_filters(data, **filters)
    render_quality_indicators(validate_data_quality(data))

    render_page_header(
        "Statisztikai dashboard",
        "Interaktív ábrák az EKG adatbázisok méretének, mintavételezésének és annotációs struktúrájának elemzéséhez.",
    )

    if filtered_data.empty:
        render_empty_state("Nincs megjeleníthető statisztika, mert a szűrés eredménye üres.")
        return

    render_metric_cards(calculate_statistics(filtered_data))

    first_row = st.columns(2)
    with first_row[0]:
        st.plotly_chart(subject_distribution(filtered_data), use_container_width=True)
    with first_row[1]:
        st.plotly_chart(frequency_histogram(filtered_data), use_container_width=True)

    second_row = st.columns(2)
    with second_row[0]:
        st.plotly_chart(disease_distribution(filtered_data), use_container_width=True)
    with second_row[1]:
        st.plotly_chart(lead_box_plot(filtered_data), use_container_width=True)

    third_row = st.columns(2)
    with third_row[0]:
        st.plotly_chart(annotation_donut(filtered_data), use_container_width=True)
    with third_row[1]:
        st.plotly_chart(top_subject_databases(filtered_data), use_container_width=True)


if __name__ == "__main__":
    main()

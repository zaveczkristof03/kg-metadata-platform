"""Adatbázis-katalógus oldal."""

from __future__ import annotations

import streamlit as st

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
from components.viewer import render_database_detail, render_lightwave_viewer
from services.data_loader import calculate_statistics, load_ecg_data, validate_data_quality
from services.export_service import (
    build_timestamped_filename,
    dataframe_to_csv,
    dataframe_to_excel,
)
from services.filtering import apply_filters


def main() -> None:
    """Katalógus nézet táblával, exporttal és LightWAVE iframe-mel."""
    apply_page_config("Katalógus")
    load_custom_css()

    render_sidebar_navigation("Katalógus")
    render_theme_selector()

    data = load_ecg_data()
    filters = render_sidebar_filters(data)
    filtered_data = apply_filters(data, **filters)
    render_quality_indicators(validate_data_quality(data))

    render_page_header(
        "Adatbázis katalógus",
        "Kereshető és exportálható áttekintés a nyilvános EKG adatbázisok legfontosabb metaadatairól.",
    )

    if data.empty:
        st.error("A CSV állomány hiányzik vagy nem olvasható. Ellenőrizd a data/ekg_adatbazis.csv fájlt.")
        return

    render_metric_cards(calculate_statistics(filtered_data))

    st.markdown("### Metaadat tábla")
    if filtered_data.empty:
        render_empty_state("A megadott szűrőkkel nincs találat. Próbálj meg lazítani a feltételeken.")
        return

    st.dataframe(
        filtered_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Forrás linkje": st.column_config.LinkColumn("Forrás linkje"),
            "Adatbázis linkje(lightwave)": st.column_config.LinkColumn("LightWAVE link"),
        },
    )

    export_columns = st.columns([1, 1, 5])
    with export_columns[0]:
        st.download_button(
            "CSV export",
            data=dataframe_to_csv(filtered_data),
            file_name=build_timestamped_filename("ekg_metaadatok", "csv"),
            mime="text/csv",
            use_container_width=True,
        )
    with export_columns[1]:
        st.download_button(
            "Excel export",
            data=dataframe_to_excel(filtered_data),
            file_name=build_timestamped_filename("ekg_metaadatok", "xlsx"),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.markdown("### Adatbázis részletei")
    selected_name = st.selectbox(
        "Válassz adatbázist",
        options=filtered_data["Adatbázis neve"].tolist(),
        help="A kiválasztás dinamikusan frissíti a metaadat-kártyát és a LightWAVE nézetet.",
    )
    selected_record = filtered_data.loc[filtered_data["Adatbázis neve"] == selected_name].iloc[0]
    render_database_detail(selected_record)
    render_lightwave_viewer(str(selected_record["Adatbázis linkje(lightwave)"]), height=800)


if __name__ == "__main__":
    main()

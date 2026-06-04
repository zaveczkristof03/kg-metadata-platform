"""Sidebar szűrőkomponensek."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from services.data_loader import get_value_bounds, split_disease_values


def reset_filters() -> None:
    """Törli a szűrők session state értékeit."""
    for key in [
        "filter_search",
        "filter_diseases",
        "filter_min_subjects",
        "filter_min_frequency",
        "filter_leads",
        "filter_annotation",
    ]:
        st.session_state.pop(key, None)


def render_sidebar_filters(data: pd.DataFrame) -> dict[str, object]:
    """Kirajzolja a globális szűrőket és visszaadja az aktuális értékeket."""
    st.sidebar.markdown("#### Szűrők")

    if data.empty:
        st.sidebar.warning("Nincs betölthető adat.")
        return {
            "search_text": "",
            "diseases": [],
            "minimum_subjects": 0,
            "minimum_frequency": 0,
            "lead_range": (0, 0),
            "annotation_type": "Összes",
        }

    if st.sidebar.button("Szűrők alaphelyzetbe", use_container_width=True):
        reset_filters()
        st.rerun()

    subject_min, subject_max = get_value_bounds(data, "Alanyok száma")
    frequency_min, frequency_max = get_value_bounds(data, "Frekvencia(hz)")
    lead_min, lead_max = get_value_bounds(data, "Elvezetés(lead)")

    diseases = split_disease_values(data)
    annotation_options = ["Összes"] + sorted(
        data["Annotáció típusa"].dropna().astype(str).unique().tolist(), key=str.casefold
    )

    search_text = st.sidebar.text_input(
        "Adatbázis neve",
        key="filter_search",
        placeholder="Keresés névrészlet alapján...",
        help="Kis- és nagybetűtől független részleges keresés.",
    )
    selected_diseases = st.sidebar.multiselect(
        "Fókuszbetegségek",
        options=diseases,
        key="filter_diseases",
        help="Több betegségfókusz egyszerre is választható.",
    )
    minimum_subjects = st.sidebar.slider(
        "Minimum alanyszám",
        min_value=subject_min,
        max_value=subject_max,
        value=st.session_state.get("filter_min_subjects", subject_min),
        key="filter_min_subjects",
    )
    minimum_frequency = st.sidebar.slider(
        "Minimum frekvencia (Hz)",
        min_value=frequency_min,
        max_value=frequency_max,
        value=st.session_state.get("filter_min_frequency", frequency_min),
        key="filter_min_frequency",
    )
    lead_range = st.sidebar.slider(
        "Elvezetések száma",
        min_value=lead_min,
        max_value=lead_max,
        value=st.session_state.get("filter_leads", (lead_min, lead_max)),
        key="filter_leads",
    )
    annotation_type = st.sidebar.selectbox(
        "Annotáció típusa",
        options=annotation_options,
        key="filter_annotation",
        help="Az annotációs módszertan szerinti szűrés.",
    )

    return {
        "search_text": search_text,
        "diseases": selected_diseases,
        "minimum_subjects": minimum_subjects,
        "minimum_frequency": minimum_frequency,
        "lead_range": lead_range,
        "annotation_type": annotation_type,
    }

"""Adatbázis részletező és LightWAVE megjelenítő komponensek."""

from __future__ import annotations

from urllib.parse import urlparse

import pandas as pd
import streamlit as st
from streamlit import components


def is_valid_url(url: str) -> bool:
    """Ellenőrzi, hogy egy URL beágyazásra alkalmasnak tűnik-e."""
    parsed = urlparse(str(url))
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def render_database_detail(record: pd.Series) -> None:
    """Részletes metaadat-kártyát jelenít meg egy kiválasztott adatbázishoz."""
    source_url = str(record["Forrás linkje"])
    st.markdown(
        f"""
        <div class="detail-card">
            <div>
                <span class="eyebrow">Kiválasztott adatbázis</span>
                <h3>{record["Adatbázis neve"]}</h3>
                <p>{record["Fókuszbetegségek"]}</p>
            </div>
            <div class="detail-grid">
                <div><span>Alanyok</span><strong>{record["Alanyok száma"]}</strong></div>
                <div><span>Frekvencia</span><strong>{record["Frekvencia(hz)"]} Hz</strong></div>
                <div><span>Elvezetés</span><strong>{record["Elvezetés(lead)"]}</strong></div>
                <div><span>Annotáció</span><strong>{record["Annotáció típusa"]}</strong></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if is_valid_url(source_url):
        st.link_button("Forrás megnyitása", source_url, use_container_width=False)
    else:
        st.warning("A forrás linkje hiányzik vagy érvénytelen.")


def render_lightwave_viewer(url: str, height: int = 800) -> None:
    """LightWAVE iframe-et ágyaz be dinamikusan."""
    st.markdown("#### Interaktív LightWAVE megjelenítő")
    if not is_valid_url(url):
        st.warning("A LightWAVE hivatkozás hiányzik vagy érvénytelen, ezért nem ágyazható be.")
        return

    with st.spinner("LightWAVE nézet betöltése..."):
        components.v1.iframe(url, height=height, scrolling=True)

"""Dokumentációs oldal."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from components.filters import render_sidebar_filters
from components.metrics import render_quality_indicators
from components.ui import (
    apply_page_config,
    load_custom_css,
    render_page_header,
    render_sidebar_navigation,
    render_theme_selector,
)
from services.data_loader import load_ecg_data, validate_data_quality
from services.filtering import apply_filters


DOCS_DIR = Path("docs")


def build_pdf_bytes() -> bytes:
    """Egyszerű, letölthető PDF dokumentációt készít külső függőség nélkül."""
    lines = [
        "ECG MetaData Explorer",
        "Szakdolgozati rendszer dokumentacio",
        "",
        "Cel: nyilvanos EKG adatbazisok metaadatainak katalogizalasa, szurese,",
        "osszehasonlitasa es LightWAVE alapu interaktiv megjelenitese.",
        "",
        "Technologia: Python, Streamlit, Pandas, NumPy, Plotly, CSV es XLSX export.",
        "Architektura: app.py, pages, components, services, data, assets es docs retegek.",
        "",
        "Jovobeli fejlesztes: SQLite adattar, felhasznaloi mentett szurok,",
        "automatikus PhysioNet metaadat szinkron es fejlettebb minosegi scoring.",
    ]
    content = "BT\n/F1 12 Tf\n72 760 Td\n"
    for index, line in enumerate(lines):
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        if index:
            content += "0 -18 Td\n"
        content += f"({escaped}) Tj\n"
    content += "ET"

    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(content.encode('latin-1'))} >>\nstream\n{content}\nendstream",
    ]

    pdf = "%PDF-1.4\n"
    offsets: list[int] = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf.encode("latin-1")))
        pdf += f"{number} 0 obj\n{obj}\nendobj\n"
    xref_offset = len(pdf.encode("latin-1"))
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n"
    pdf += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF"
    return pdf.encode("latin-1")


def main() -> None:
    """Szakdolgozati dokumentációs nézet."""
    apply_page_config("Dokumentáció")
    load_custom_css()

    render_sidebar_navigation("Dokumentáció")
    render_theme_selector()

    data = load_ecg_data()
    filters = render_sidebar_filters(data)
    filtered_data = apply_filters(data, **filters)
    render_quality_indicators(validate_data_quality(data))

    render_page_header(
        "Dokumentáció",
        "Rendszeráttekintés, adatmodell, architektúra és továbbfejlesztési irányok a szakdolgozati leíráshoz.",
    )

    st.markdown("### Rendszeráttekintés")
    st.write(
        "Az alkalmazás egy Streamlit alapú tudományos adatportál, amely CSV-ből betöltött "
        "EKG adatbázis metaadatokat kezel. A szolgáltatásréteg elkülöníti az adatbetöltést, "
        "a szűrést és az exportot, a komponensréteg pedig újrahasznosítható felületi elemeket ad."
    )

    st.markdown("### Projektcélok")
    st.markdown(
        """
        - Nyilvános EKG adatbázisok gyors áttekintése és keresése.
        - Kutatási szempontú összehasonlítás alanyszám, mintavétel és elvezetés alapján.
        - Interaktív statisztikai dashboard készítése Plotly segítségével.
        - LightWAVE iframe integráció a kiválasztott adatbázisok vizsgálatához.
        - Exportálható, szakdolgozati demonstrációra alkalmas prototípus.
        """
    )

    image_columns = st.columns(2)
    with image_columns[0]:
        st.markdown("### Architektúra diagram")
        architecture_path = DOCS_DIR / "Architecture.png"
        if architecture_path.exists():
            st.image(str(architecture_path), use_container_width=True)
        else:
            st.warning("Az Architecture.png még nem található.")
    with image_columns[1]:
        st.markdown("### ER diagram")
        er_path = DOCS_DIR / "ER_Diagram.png"
        if er_path.exists():
            st.image(str(er_path), use_container_width=True)
        else:
            st.warning("Az ER_Diagram.png még nem található.")

    st.markdown("### Technológiai stack")
    st.table(
        {
            "Réteg": ["Frontend", "Backend", "Adatforrás", "Vizualizáció", "Export"],
            "Technológia": ["Streamlit", "Python, Pandas, NumPy", "CSV, jövőben SQLite", "Plotly, LightWAVE", "CSV, XLSX"],
        }
    )

    st.markdown("### Jövőbeli fejlesztési ötletek")
    st.markdown(
        """
        - SQLite adatbázis és adminisztrációs adatfeltöltés.
        - Automatikus PhysioNet metaadat-frissítés.
        - Többnyelvű felület magyar és angol kutatók számára.
        - Adatminőségi pontszám részletes validációval.
        - Menthető szűrési profilok és kutatói jegyzetek.
        """
    )

    st.download_button(
        "PDF dokumentáció letöltése",
        data=build_pdf_bytes(),
        file_name="ECG_MetaData_Explorer_dokumentacio.pdf",
        mime="application/pdf",
    )

    st.caption(f"A jelenlegi szűrés {len(filtered_data)} adatbázist érint.")


if __name__ == "__main__":
    main()

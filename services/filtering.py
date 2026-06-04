"""Központi szűrési logika Pandas DataFrame-ekhez."""

from __future__ import annotations

import pandas as pd


def apply_filters(
    data: pd.DataFrame,
    search_text: str = "",
    diseases: list[str] | None = None,
    minimum_subjects: int = 0,
    minimum_frequency: int = 0,
    lead_range: tuple[int, int] | None = None,
    annotation_type: str = "Összes",
) -> pd.DataFrame:
    """A katalógus összes szűrőjét egyszerre alkalmazza."""
    if data.empty:
        return data.copy()

    filtered = data.copy()

    if search_text.strip():
        query = search_text.strip().casefold()
        filtered = filtered[
            filtered["Adatbázis neve"].astype(str).str.casefold().str.contains(query, na=False)
        ]

    if diseases:
        disease_patterns = [disease.casefold() for disease in diseases]
        filtered = filtered[
            filtered["Fókuszbetegségek"]
            .astype(str)
            .str.casefold()
            .apply(lambda value: any(pattern in value for pattern in disease_patterns))
        ]

    filtered = filtered[filtered["Alanyok száma"] >= int(minimum_subjects)]
    filtered = filtered[filtered["Frekvencia(hz)"] >= int(minimum_frequency)]

    if lead_range is not None:
        min_leads, max_leads = lead_range
        filtered = filtered[
            filtered["Elvezetés(lead)"].between(int(min_leads), int(max_leads), inclusive="both")
        ]

    if annotation_type and annotation_type != "Összes":
        filtered = filtered[filtered["Annotáció típusa"] == annotation_type]

    return filtered.reset_index(drop=True)

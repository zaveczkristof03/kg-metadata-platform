"""Adatbetöltési és előkészítési szolgáltatások."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


DATA_PATH = Path("data") / "ekg_adatbazis.csv"

EXPECTED_COLUMNS = [
    "Adatbázis neve",
    "Forrás linkje",
    "Adatbázis linkje(lightwave)",
    "Alanyok száma",
    "Frekvencia(hz)",
    "Fókuszbetegségek",
    "Annotáció típusa",
    "Elvezetés(lead)",
]

NUMERIC_COLUMNS = ["Alanyok száma", "Frekvencia(hz)", "Elvezetés(lead)"]


@st.cache_data(show_spinner=False)
def load_ecg_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Betölti és normalizálja az EKG adatbázis metaadat CSV-t."""
    csv_path = Path(path)
    if not csv_path.exists():
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    try:
        data = pd.read_csv(csv_path, sep=";", encoding="utf-8")
    except UnicodeDecodeError:
        data = pd.read_csv(csv_path, sep=";", encoding="utf-8-sig")
    except Exception:
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    for column in EXPECTED_COLUMNS:
        if column not in data.columns:
            data[column] = pd.NA

    data = data[EXPECTED_COLUMNS].copy()
    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="coerce").fillna(0).astype(int)

    text_columns = [column for column in EXPECTED_COLUMNS if column not in NUMERIC_COLUMNS]
    data[text_columns] = data[text_columns].fillna("Nincs adat")

    return data


@st.cache_data(show_spinner=False)
def calculate_statistics(data: pd.DataFrame) -> dict[str, float | int]:
    """Kiszámítja a dashboard legfontosabb aggregált mutatóit."""
    if data.empty:
        return {
            "database_count": 0,
            "total_subjects": 0,
            "average_frequency": 0,
            "average_leads": 0,
        }

    return {
        "database_count": int(len(data)),
        "total_subjects": int(data["Alanyok száma"].sum()),
        "average_frequency": round(float(data["Frekvencia(hz)"].mean()), 1),
        "average_leads": round(float(data["Elvezetés(lead)"].mean()), 1),
    }


def get_value_bounds(data: pd.DataFrame, column: str) -> tuple[int, int]:
    """Visszaadja egy numerikus oszlop minimum és maximum értékét."""
    if data.empty or column not in data.columns:
        return 0, 0

    return int(data[column].min()), int(data[column].max())


def split_disease_values(data: pd.DataFrame) -> list[str]:
    """Kinyeri a betegségfókuszokat többértékű szövegmezőből."""
    if data.empty:
        return []

    values: set[str] = set()
    separators = [",", ";", "|", "/"]
    for raw_value in data["Fókuszbetegségek"].dropna().astype(str):
        normalized = raw_value
        for separator in separators[1:]:
            normalized = normalized.replace(separator, separators[0])
        for part in normalized.split(","):
            cleaned = part.strip()
            if cleaned and cleaned.lower() != "nincs adat":
                values.add(cleaned)

    return sorted(values, key=str.casefold)


def validate_data_quality(data: pd.DataFrame) -> dict[str, int]:
    """Egyszerű adatminőségi ellenőrzéseket futtat a metaadatokon."""
    if data.empty:
        return {"missing_values": 0, "invalid_urls": 0, "zero_numeric_values": 0}

    missing_values = int(data.replace("Nincs adat", pd.NA).isna().sum().sum())
    invalid_urls = 0
    for column in ["Forrás linkje", "Adatbázis linkje(lightwave)"]:
        valid_mask = data[column].astype(str).str.startswith(("http://", "https://"))
        invalid_urls += int((~valid_mask).sum())

    zero_numeric_values = int((data[NUMERIC_COLUMNS] <= 0).sum().sum())
    return {
        "missing_values": missing_values,
        "invalid_urls": invalid_urls,
        "zero_numeric_values": zero_numeric_values,
    }

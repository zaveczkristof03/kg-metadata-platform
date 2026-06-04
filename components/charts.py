"""Plotly-alapú statisztikai és összehasonlító ábrák."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


PLOTLY_TEMPLATE = "plotly_dark"
COLOR_SEQUENCE = ["#2563EB", "#7C3AED", "#10B981", "#F59E0B", "#EF4444", "#14B8A6"]


def subject_distribution(data: pd.DataFrame) -> go.Figure:
    """Alanyszám szerinti oszlopdiagram."""
    sorted_data = data.sort_values("Alanyok száma", ascending=False)
    return px.bar(
        sorted_data,
        x="Adatbázis neve",
        y="Alanyok száma",
        color="Fókuszbetegségek",
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=COLOR_SEQUENCE,
        title="Alanyszám eloszlás adatbázisonként",
    )


def frequency_histogram(data: pd.DataFrame) -> go.Figure:
    """Mintavételi frekvencia hisztogram."""
    return px.histogram(
        data,
        x="Frekvencia(hz)",
        nbins=12,
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=["#10B981"],
        title="Mintavételi frekvencia eloszlás",
    )


def disease_distribution(data: pd.DataFrame) -> go.Figure:
    """Betegségfókusz megoszlás kördiagramon."""
    disease_rows: list[str] = []
    for value in data["Fókuszbetegségek"].dropna().astype(str):
        for part in value.replace(";", ",").replace("|", ",").split(","):
            cleaned = part.strip()
            if cleaned:
                disease_rows.append(cleaned)
    disease_data = pd.DataFrame({"Fókuszbetegség": disease_rows})
    counts = disease_data.value_counts().reset_index(name="Darab")
    return px.pie(
        counts,
        names="Fókuszbetegség",
        values="Darab",
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=COLOR_SEQUENCE,
        title="Betegségfókusz megoszlás",
    )


def lead_box_plot(data: pd.DataFrame) -> go.Figure:
    """Elvezetéseloszlást mutató box plot."""
    return px.box(
        data,
        y="Elvezetés(lead)",
        points="all",
        hover_name="Adatbázis neve",
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=["#7C3AED"],
        title="Elvezetésszám eloszlás",
    )


def annotation_donut(data: pd.DataFrame) -> go.Figure:
    """Annotációtípus megoszlás donut charton."""
    counts = data["Annotáció típusa"].value_counts().reset_index()
    counts.columns = ["Annotáció típusa", "Darab"]
    figure = px.pie(
        counts,
        names="Annotáció típusa",
        values="Darab",
        hole=0.55,
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=COLOR_SEQUENCE,
        title="Annotációtípus megoszlás",
    )
    return figure


def top_subject_databases(data: pd.DataFrame, limit: int = 10) -> go.Figure:
    """Legnagyobb adatbázisok horizontális oszlopdiagramon."""
    top_data = data.nlargest(limit, "Alanyok száma").sort_values("Alanyok száma")
    return px.bar(
        top_data,
        x="Alanyok száma",
        y="Adatbázis neve",
        orientation="h",
        template=PLOTLY_TEMPLATE,
        color="Alanyok száma",
        color_continuous_scale=["#2563EB", "#10B981"],
        title=f"Top {min(limit, len(top_data))} adatbázis alanyszám szerint",
    )


def comparison_radar(data: pd.DataFrame) -> go.Figure:
    """Normalizált radar chart három fő mutatóval."""
    categories = ["Alanyszám", "Frekvencia", "Elvezetés"]
    source_columns = ["Alanyok száma", "Frekvencia(hz)", "Elvezetés(lead)"]
    maxima = data[source_columns].max().replace(0, 1)

    figure = go.Figure()
    for _, row in data.iterrows():
        values = [
            round(float(row[column] / maxima[column] * 100), 1)
            for column in source_columns
        ]
        figure.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                name=row["Adatbázis neve"],
            )
        )

    figure.update_layout(
        template=PLOTLY_TEMPLATE,
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title="Normalizált összehasonlító radar chart",
    )
    return figure


def comparison_bar(data: pd.DataFrame, metric: str) -> go.Figure:
    """Összehasonlító oszlopdiagram egy kiválasztott metrikára."""
    return px.bar(
        data,
        x="Adatbázis neve",
        y=metric,
        template=PLOTLY_TEMPLATE,
        color="Adatbázis neve",
        color_discrete_sequence=COLOR_SEQUENCE,
        title=f"{metric} összehasonlítás",
    )

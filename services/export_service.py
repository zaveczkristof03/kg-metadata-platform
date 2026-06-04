"""Export szolgáltatások CSV és XLSX formátumhoz."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO

import pandas as pd


def build_timestamped_filename(prefix: str, extension: str) -> str:
    """Időbélyeggel ellátott letöltési fájlnevet készít."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{extension}"


def dataframe_to_csv(data: pd.DataFrame) -> bytes:
    """Pontosvesszővel tagolt, Excel-barát CSV bájtfolyamot készít."""
    return data.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")


def dataframe_to_excel(data: pd.DataFrame) -> bytes:
    """XLSX exportot készít memóriában."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        data.to_excel(writer, index=False, sheet_name="EKG metaadatok")
        worksheet = writer.sheets["EKG metaadatok"]
        for column_cells in worksheet.columns:
            max_length = max(len(str(cell.value or "")) for cell in column_cells)
            worksheet.column_dimensions[column_cells[0].column_letter].width = min(max_length + 2, 60)

    return buffer.getvalue()

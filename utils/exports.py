"""
Utilidades para exportar datos en CSV y Excel
"""

from io import BytesIO

import pandas as pd


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convierte un DataFrame a bytes CSV en UTF-8."""
    return df.to_csv(index=False).encode("utf-8")


def to_excel_bytes(
    df: pd.DataFrame,
    df_estadisticas: pd.DataFrame,
    df_crecimiento: pd.DataFrame,
) -> bytes:
    """
    Genera un archivo Excel en memoria con tres hojas:
    - Datos: serie temporal completa
    - Estadisticas: estadísticas descriptivas
    - Crecimiento: tasas de crecimiento
    """
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Datos", index=False)
        if not df_estadisticas.empty:
            df_estadisticas.to_excel(writer, sheet_name="Estadisticas", index=False)
        if not df_crecimiento.empty:
            df_crecimiento.to_excel(writer, sheet_name="Crecimiento", index=False)
    return output.getvalue()
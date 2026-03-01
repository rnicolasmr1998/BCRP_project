"""
Analizador de series temporales del BCRP
"""

from typing import Dict, Optional
from datetime import datetime

import numpy as np
import pandas as pd

def _to_float(value) -> float:
    """Convierte cualquier escalar numérico de pandas/numpy a float nativo."""
    return float(value)

class SeriesAnalyzer:
    """Analizador de series temporales del BCRP"""

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._preprocess_data()

    

    def _preprocess_data(self):
        if self.df.empty:
            return
        if not pd.api.types.is_datetime64_any_dtype(self.df["Fecha"]):
            self.df["Fecha"] = pd.to_datetime(self.df["Fecha"])
        self.df = self.df.sort_values("Fecha").reset_index(drop=True)
        self.df["Valor"] = pd.to_numeric(self.df["Valor"], errors="coerce")

    def _get_valores(self) -> Optional[pd.Series]:
        if self.df.empty or "Valor" not in self.df.columns:
            return None
        valores = self.df["Valor"].dropna()
        return valores if len(valores) > 0 else None

    def descriptive_statistics(self) -> Dict[str, Dict[str, float]]:
        valores = self._get_valores()
        if valores is None:
            return {}

        q1, q3 = valores.quantile(0.25), valores.quantile(0.75)
        mean = valores.mean()

        return {
            "Estadísticas Básicas": {
                "Media": float(mean),
                "Mediana": float(valores.median()),
                "Moda": float(valores.mode().iloc[0]) if not valores.mode().empty else np.nan,
                "Número de observaciones": float(len(valores)),
                "Número de valores faltantes": float(self.df["Valor"].isna().sum()),
            },
            "Medidas de Dispersión": {
                "Desviación estándar": float(valores.std()),
                "Varianza": float(valores.var()),
                "Rango": float(valores.max() - valores.min()),
                "Rango intercuartil": float(q3 - q1),
                "Coeficiente de variación": float((valores.std() / mean) * 100) if mean != 0 else np.nan,
            },
            "Valores Extremos": {
                "Mínimo": float(valores.min()),
                "Máximo": float(valores.max()),
                "Percentil 25 (Q1)": float(q1),
                "Percentil 75 (Q3)": float(q3),
                "Rango": float(valores.max() - valores.min()),
            },
            "Medidas de Forma": {
                "Asimetría (Skewness)": _to_float(valores.skew()),
                "Curtosis": _to_float(valores.kurtosis()),
                "Suma total": float(valores.sum()),
                "Suma de cuadrados": float((valores ** 2).sum()),
            },
        }

    def calculate_growth_rates(self) -> pd.DataFrame:
        if self.df.empty:
            return pd.DataFrame()

        df_calc = self.df.copy()
        df_calc["Fecha"] = pd.to_datetime(df_calc["Fecha"])
        df_calc["Crecimiento_Interperiodo"] = df_calc["Valor"].pct_change() * 100
        df_calc["Año"] = df_calc["Fecha"].dt.year
        df_calc["Mes"] = df_calc["Fecha"].dt.month
        df_calc = df_calc.sort_values(["Año", "Mes"]).reset_index(drop=True)

        # Crecimiento anual: mismo mes del año anterior
        year_month_index = df_calc.set_index(["Año", "Mes"])["Valor"]

        def _get_prev_year_value(row):
            try:
                return year_month_index.loc[(row["Año"] - 1, row["Mes"])]
            except KeyError:
                return None

        df_calc["Valor_Anio_Anterior"] = df_calc.apply(_get_prev_year_value, axis=1)
        df_calc["Crecimiento_Anual"] = (
            (df_calc["Valor"] - df_calc["Valor_Anio_Anterior"])
            / df_calc["Valor_Anio_Anterior"]
        ) * 100

        return df_calc[["Fecha", "Valor", "Crecimiento_Interperiodo", "Crecimiento_Anual"]]

    def get_summary_table(self) -> pd.DataFrame:
        stats = self.descriptive_statistics()
        rows = [
            {
                "Categoría": categoria,
                "Estadística": estadistica,
                "Valor": f"{valor:.4f}" if isinstance(valor, float) else str(valor),
            }
            for categoria, valores in stats.items()
            for estadistica, valor in valores.items()
        ]
        return pd.DataFrame(rows)

    def filter_by_date_range(self, start_date: datetime, end_date: datetime) -> "SeriesAnalyzer":
        mask = (self.df["Fecha"] >= start_date) & (self.df["Fecha"] <= end_date)
        return SeriesAnalyzer(self.df[mask].copy())
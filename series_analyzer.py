"""
Analizador de series temporales del BCRP
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional
import streamlit as st

class SeriesAnalyzer:
    """Analizador de series temporales del BCRP"""
    
    def __init__(self, df: pd.DataFrame):
        """
        Inicializa el analizador con un DataFrame
        
        Args:
            df: DataFrame con columnas 'Fecha' y 'Valor'
        """
        self.df = df.copy()
        self._preprocess_data()
    
    def _preprocess_data(self):
        """Preprocesa los datos para análisis"""
        if self.df.empty:
            return
        
        # Asegurar que Fecha sea datetime
        if not pd.api.types.is_datetime64_any_dtype(self.df["Fecha"]):
            self.df["Fecha"] = pd.to_datetime(self.df["Fecha"])
        
        # Ordenar por fecha
        self.df = self.df.sort_values("Fecha").reset_index(drop=True)
        
        # Asegurar que Valor sea numérico
        self.df["Valor"] = pd.to_numeric(self.df["Valor"], errors='coerce')
    
    def descriptive_statistics(self) -> Dict[str, Dict[str, float]]:
        """
        Calcula estadísticas descriptivas organizadas en categorías
        
        Returns:
            Diccionario con estadísticas por categoría
        """
        if self.df.empty or "Valor" not in self.df.columns:
            return {}
        
        valores = self.df["Valor"].dropna()
        
        if len(valores) == 0:
            return {}
        
        # Estadísticas básicas
        basicas = {
            "Media": float(valores.mean()),
            "Mediana": float(valores.median()),
            "Moda": float(valores.mode().iloc[0] if not valores.mode().empty else np.nan),
            "Número de observaciones": float(len(valores)),
            "Número de valores faltantes": float(self.df["Valor"].isna().sum())
        }
        
        # Medidas de dispersión
        dispersion = {
            "Desviación estándar": float(valores.std()),
            "Varianza": valores.var(),
            "Rango": float(valores.max() - valores.min()),
            "Rango intercuartil": float(valores.quantile(0.75) - valores.quantile(0.25)),
            "Coeficiente de variación": float((valores.std() / valores.mean()) * 100 if valores.mean() != 0 else np.nan)
        }
        
        # Valores extremos
        extremos = {
            "Mínimo": float(valores.min()),
            "Máximo": float(valores.max()),
            "Percentil 25 (Q1)": float(valores.quantile(0.25)),
            "Percentil 75 (Q3)": float(valores.quantile(0.75)),
            "Rango": float(valores.max() - valores.min())
        }
        
        # Medidas de forma
        forma = {
            "Asimetría (Skewness)": valores.skew(),
            "Curtosis": valores.kurtosis(),
            "Suma total": float(valores.sum()),
            "Suma de cuadrados": float((valores ** 2).sum())
        }
        
        return {
            "Estadísticas Básicas": basicas,
            "Medidas de Dispersión": dispersion,
            "Valores Extremos": extremos,
            "Medidas de Forma": forma
        }
    
    def calculate_growth_rates(self) -> pd.DataFrame:
        """
        Calcula tasas de crecimiento para la serie
        
        Returns:
            DataFrame con tasas de crecimiento calculadas
        """
        if self.df.empty:
            return pd.DataFrame()
        
        df_calc = self.df.copy()
        
        # Tasa de crecimiento mensual/interperíodo
        df_calc["Crecimiento_Interperiodo"] = df_calc["Valor"].pct_change() * 100
        
        # Tasa de crecimiento anual
        # Agrupar por año y calcular crecimiento anual
        df_calc["Fecha"] = pd.to_datetime(df_calc["Fecha"])
        df_calc = df_calc.assign(
            Año=lambda x: pd.to_datetime(x["Fecha"]).dt.year,
            Mes=lambda x: pd.to_datetime(x["Fecha"]).dt.month
        )

        
        # Para crecimiento anual, necesitamos comparar el mismo mes en años consecutivos
        df_calc = df_calc.sort_values(["Año", "Mes"])
        
        # Calcular crecimiento anual (mismo mes, año siguiente)
        df_calc["Valor_Anio_Anterior"] = None
        
        for i in range(1, len(df_calc)):
            current_row = df_calc.iloc[i]
            prev_year_same_month = df_calc[
                (df_calc["Año"] == current_row["Año"] - 1) & 
                (df_calc["Mes"] == current_row["Mes"])
            ]
            
            if not prev_year_same_month.empty:
                df_calc.at[i, "Valor_Anio_Anterior"] = prev_year_same_month.iloc[0]["Valor"]
        
        df_calc["Crecimiento_Anual"] = ((df_calc["Valor"] - df_calc["Valor_Anio_Anterior"]) / 
                                        df_calc["Valor_Anio_Anterior"]) * 100
        
        # Mantener solo columnas relevantes
        resultado = df_calc[["Fecha", "Valor", "Crecimiento_Interperiodo", "Crecimiento_Anual"]].copy()
        
        return resultado
    
    def get_summary_table(self) -> pd.DataFrame:
        """
        Crea una tabla resumen con las estadísticas principales
        
        Returns:
            DataFrame con resumen de estadísticas
        """
        stats = self.descriptive_statistics()
        
        rows = []
        for categoria, valores in stats.items():
            for estadistica, valor in valores.items():
                rows.append({
                    "Categoría": categoria,
                    "Estadística": estadistica,
                    "Valor": f"{valor:.4f}" if isinstance(valor, float) else str(valor)
                })
        
        return pd.DataFrame(rows)
    
    def filter_by_date_range(self, start_date: datetime, end_date: datetime) -> 'SeriesAnalyzer':
        """
        Filtra los datos por rango de fechas
        
        Args:
            start_date: Fecha inicial
            end_date: Fecha final
            
        Returns:
            Nuevo objeto SeriesAnalyzer con datos filtrados
        """
        mask = (self.df["Fecha"] >= start_date) & (self.df["Fecha"] <= end_date)
        filtered_df = self.df[mask].copy()
        return SeriesAnalyzer(filtered_df)

"""
Cliente para consumir la API del BCRP
"""

from typing import Tuple, Optional
from datetime import datetime

import streamlit as st
import pandas as pd
import requests

MESES = {
    "Ene.": 1, "Feb.": 2, "Mar.": 3, "Abr.": 4,
    "May.": 5, "Jun.": 6, "Jul.": 7, "Ago.": 8,
    "Sep.": 9, "Oct.": 10, "Nov.": 11, "Dic.": 12
}

class BCRPClient:
    BASE_URL = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api"

    def __init__(
        self,
        series_code: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        language: str = "esp",
    ):
        self.series_code = series_code
        self.start_date = start_date
        self.end_date = end_date
        self.language = language

    def build_url(self) -> str:
        url = f"{self.BASE_URL}/{self.series_code}/json"
        if self.start_date:
            url += f"/{self.start_date}"
            if self.end_date:
                url += f"/{self.end_date}"
        elif self.end_date:
            url += f"//{self.end_date}"
        url += f"/{self.language}"
        return url

    @staticmethod
    def parse_date(date_str: str) -> datetime:
        try:
            partes = date_str.split(".")
            if len(partes) >= 2:
                mes_str = partes[0] + "."
                anio_str = partes[1]
                anio = 2000 + int(anio_str) if len(anio_str) == 2 else int(anio_str)
                return datetime(anio, MESES[mes_str], 1)
            return datetime.strptime(date_str, "%Y-%m")
        except Exception as e:
            st.warning(f"Error al parsear fecha '{date_str}': {e}")
            return datetime.now()

    @staticmethod
    def _parse_value(valor_str: str) -> Optional[float]:
        if valor_str in ("n.d.", ""):
            return None
        return float(valor_str.replace(",", ""))

    def get_data(self) -> Tuple[pd.DataFrame, str]:
        try:
            url = self.build_url()
            st.info(f"Consultando: {url}")

            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            if "config" not in data or "periods" not in data:
                raise ValueError("Respuesta de API no tiene el formato esperado")

            title = data["config"]["title"]
            rows = []

            for period in data["periods"]:
                try:
                    rows.append({
                        "Fecha": self.parse_date(period["name"]),
                        "Valor": self._parse_value(period["values"][0]),
                    })
                except Exception as e:
                    st.warning(f"Error procesando período {period.get('name')}: {e}")

            if not rows:
                raise ValueError("No se pudieron procesar datos de la serie")

            df = pd.DataFrame(rows).sort_values("Fecha").reset_index(drop=True)
            return df, title

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Error de conexión con la API: {e}") from e
        except Exception as e:
            raise RuntimeError(f"Error al obtener datos: {e}") from e
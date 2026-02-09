"""
Cliente para consumir la API del BCRP
"""

from typing import Tuple, Optional
from datetime import datetime

import streamlit as st
import pandas as pd
import requests

class BCRPClient:
    BASE_URL = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api"

    MESES = {
        "Ene.": 1, "Feb.": 2, "Mar.": 3, "Abr.": 4,
        "May.": 5, "Jun.": 6, "Jul.": 7, "Ago.": 8,
        "Sep.": 9, "Oct.": 10, "Nov.": 11, "Dic.": 12
    }

    def __init__(self, series_code: str, start_date: Optional[str] = None, 
                end_date: Optional[str] = None, language: str = "esp"):
        """
        Inicializa el cliente BCRP
        
        Args:
            series_code: Código de la serie BCRP
            start_date: Fecha inicio en formato YYYY-M
            end_date: Fecha fin en formato YYYY-M
            language: Idioma (esp/ing)
        """
        self.series_code = series_code
        self.start_date = start_date
        self.end_date = end_date
        self.language = language

    def build_url(self) -> str:
        """
        Construye la URL para la API del BCRP
        
        Returns:
            URL completa para la consulta
        """
        url = f"{self.BASE_URL}/{self.series_code}/json"
        
        # Agregar fechas si están definidas
        if self.start_date:
            url += f"/{self.start_date}"
            if self.end_date:
                url += f"/{self.end_date}"
        elif self.end_date:
            # Si solo hay fecha fin, agregar placeholder para inicio
            url += f"//{self.end_date}"
            
        url += f"/{self.language}"
        return url

    def parse_date(self, date_str: str) -> datetime:
        """
        Parsea la fecha del formato BCRP a datetime
        
        Args:
            date_str: Fecha en formato BCRP (ej: "Ene.2023")
            
        Returns:
            Objeto datetime
        """
        try:
            # Separar mes y año
            partes = date_str.split(".")
            if len(partes) >= 2:
                mes_str = partes[0] + "."
                anio_str = partes[1]
                
                # Verificar si el año tiene 2 dígitos
                if len(anio_str) == 2:
                    anio = 2000 + int(anio_str)
                else:
                    anio = int(anio_str)
                    
                return datetime(anio, self.MESES[mes_str], 1)
            else:
                # Intentar otro formato
                return datetime.strptime(date_str, "%Y-%m")
        except Exception as e:
            st.warning(f"Error al parsear fecha '{date_str}': {e}")
            return datetime.now()

    def get_data(self) -> Tuple[pd.DataFrame, str]:
        """
        Obtiene datos de la API del BCRP
        
        Returns:
            Tupla con (DataFrame con datos, título de la serie)
            
        Raises:
            Exception: Si hay error en la consulta
        """
        try:
            url = self.build_url()
            st.info(f"Consultando: {url}")
            
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            data = response.json()
            
            # Verificar si hay datos
            if "config" not in data or "periods" not in data:
                raise Exception("Respuesta de API no tiene el formato esperado")
            
            title = data["config"]["title"]
            
            # Procesar los datos
            rows = []
            for period in data["periods"]:
                period: dict
                try:
                    fecha = self.parse_date(period["name"])
                    valor_str: str
                    valor_str = period["values"][0]
                    
                    # Manejar valores nulos o no numéricos
                    if valor_str == "n.d." or valor_str == "":
                        valor = None
                    else:
                        valor = float(valor_str.replace(",", ""))
                        
                    rows.append({"Fecha": fecha, "Valor": valor})
                except Exception as e:
                    st.warning(f"Error procesando período {period.get('name')}: {e}")
                    continue
            
            if not rows:
                raise Exception("No se pudieron procesar datos de la serie")
            
            df = pd.DataFrame(rows)
            
            # Ordenar por fecha
            df = df.sort_values("Fecha").reset_index(drop=True)
            
            return df, title
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error de conexión con la API: {e}")
        except Exception as e:
            raise Exception(f"Error al obtener datos: {e}")

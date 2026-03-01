"""
Aplicación Streamlit para análisis de series del BCRP
"""

import streamlit as st

from core.bcrp_client import BCRPClient
from core.series_analyzer import SeriesAnalyzer
from ui.components import (
    render_sidebar,
    render_series_header,
    render_time_series_chart,
    render_growth_rates,
    render_descriptive_stats,
    render_data_table,
    render_downloads,
    render_welcome,
    render_error,
)

st.set_page_config(
    page_title="BCRP Series Analyzer Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📊 Analizador de Series Económicas del BCRP")
st.markdown(
    "Consulta y analiza series económicas del Banco Central de Reserva del Perú. "
    "Ingresa el código de la serie, define el período y explora las estadísticas."
)

series_code, start_date, end_date = render_sidebar()
consultar = st.session_state.get("consultar", False)

if consultar and series_code:
    try:
        with st.spinner(f"Consultando serie {series_code}..."):
            client = BCRPClient(series_code, start_date, end_date)
            df, title = client.get_data()

        if df.empty:
            st.error("No se obtuvieron datos para la serie especificada.")
            st.stop()

        analyzer = SeriesAnalyzer(df)
        df_crecimiento = analyzer.calculate_growth_rates()
        estadisticas = analyzer.descriptive_statistics()
        tabla_resumen = analyzer.get_summary_table()

        render_series_header(df, series_code, title)
        render_time_series_chart(df, title)
        render_growth_rates(df_crecimiento)
        render_descriptive_stats(estadisticas, tabla_resumen)
        render_data_table(df)
        render_downloads(df, tabla_resumen, df_crecimiento, series_code, start_date, end_date)

    except Exception as e:
        render_error(e)

else:
    render_welcome()

st.markdown("---")
st.markdown(
    "<div style='text-align:center'>"
    "<p><strong>BCRP Series Analyzer Pro</strong> | Desarrollado con Streamlit</p>"
    "<p><small>Datos obtenidos de la API pública del Banco Central de Reserva del Perú</small></p>"
    "</div>",
    unsafe_allow_html=True,
)
"""
Componentes de UI reutilizables para la aplicación Streamlit
"""
from utils.charts import plot_time_series, plot_growth_rates
from utils.exports import to_csv_bytes, to_excel_bytes

import streamlit as st
import pandas as pd

SERIES_POPULARES = {
    "PN38714BM": "Balanza comercial - Exportaciones (millones US$)",
    "PN38718BM": "Balanza comercial - Importaciones (millones US$)",
    "PN02311FM": "Ingresos corrientes del gobierno general (millones S/)",
    "PN01207PM": "Tipo de cambio interbancario promedio (S/ por US$)",
    "PN31879GM": "Puestos de trabajo del sector formal total (miles)",
    "PN31883GM": "Ingresos promedio del sector formal total nominal (S/)"
}

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

def render_sidebar() -> tuple[str, str, str]:
    """
    Renderiza la barra lateral y devuelve (series_code, start_date, end_date).
    """
    st.sidebar.header("⚙️ Parámetros de Consulta")

    serie_seleccionada = st.sidebar.selectbox(
        "Seleccionar serie de ejemplo:",
        options=["Personalizada"] + list(SERIES_POPULARES.keys()),
        format_func=lambda x: SERIES_POPULARES.get(x, "Personalizada"),
    )

    default_code = "" if serie_seleccionada == "Personalizada" else serie_seleccionada
    series_code = st.sidebar.text_input(
        "Código de la serie:",
        value=default_code or "PN01275PM"
    ).strip().upper()

    if serie_seleccionada != "Personalizada":
        st.sidebar.info(f"Serie: {SERIES_POPULARES.get(series_code, 'Desconocida')}")

    col1, col2 = st.sidebar.columns(2)

    with col1:
        start_date = st.text_input(
            "Fecha inicio",
            value="2022-1",
            help="Formato requerido: YYYY-M\nEjemplo: 2023-1 (enero 2023)"
        )

    with col2:
        end_date = st.text_input(
            "Fecha fin",
            value="2023-12",
            help="Formato requerido: YYYY-M\nEjemplo: 2023-12 (diciembre 2023)"
        )

    consultar = st.sidebar.button(
        "🔍 Consultar Serie",
        type="primary",
        width="stretch",
        key="consultar"
    )

    # 👉 VALIDACIÓN DESPUÉS DEL CLICK
    if consultar:
        if not series_code.endswith("M"):
            st.sidebar.error(
                "❌ Código inválido.\n\n"
                "El código de la serie debe terminar en **'M'**.\n"
                "Ejemplo: `PN01275PM`"
            )
            st.stop()  # Detiene la ejecución

    with st.sidebar.expander("ℹ️ Ayuda"):
        st.markdown("""
        **Formato de fechas:** YYYY-M (ej: 2023-1 para enero 2023)

        **Ejemplos de códigos válidos:**
        - PN01275PM
        - PN01794AM
        - PN01239PM
        """)

    st.sidebar.markdown("---")
    st.sidebar.markdown("**📊 BCRP Series Analyzer v2.0**\n\n*Febrero 2024*")

    return series_code, start_date, end_date


# ---------------------------------------------------------------------------
# Sección: métricas de cabecera
# ---------------------------------------------------------------------------

def render_series_header(df: pd.DataFrame, series_code: str, title: str):
    st.success("✅ Datos obtenidos exitosamente")
    col1, col2, col3 = st.columns(3)
    col1.metric("Serie", series_code)
    col2.metric("Período", f"{df['Fecha'].min():%b %Y} - {df['Fecha'].max():%b %Y}")
    col3.metric("Observaciones", len(df))
    st.markdown(f"**Título:** {title}")
    st.markdown("---")


# ---------------------------------------------------------------------------
# Sección: gráfico temporal
# ---------------------------------------------------------------------------

def render_time_series_chart(df: pd.DataFrame, title: str):
    st.subheader("📈 Serie Temporal")
    st.pyplot(plot_time_series(df, title))
    st.markdown("---")


# ---------------------------------------------------------------------------
# Sección: tasas de crecimiento
# ---------------------------------------------------------------------------

def _growth_column_config() -> dict:
    return {
        "Fecha": st.column_config.DateColumn("Fecha", format="YYYY-MM"),
        "Crecimiento_Interperiodo": st.column_config.NumberColumn("Crec. Interperíodo (%)", format="%.2f"),
        "Crecimiento_Anual": st.column_config.NumberColumn("Crec. Anual (%)", format="%.2f"),
    }


def render_growth_rates(df_crecimiento: pd.DataFrame):
    st.subheader("📈 Tasas de Crecimiento")
    if df_crecimiento.empty:
        st.warning("No hay datos suficientes para calcular tasas de crecimiento.")
        return

    st.pyplot(plot_growth_rates(df_crecimiento))

    with st.expander("📋 Ver tabla de tasas de crecimiento"):
        st.dataframe(
            df_crecimiento.round(4),
            width='stretch',
            column_config=_growth_column_config(),
        )
    st.markdown("---")


# ---------------------------------------------------------------------------
# Sección: estadísticas descriptivas
# ---------------------------------------------------------------------------

def _format_stat_value(nombre: str, valor) -> str:
    if isinstance(valor, float):
        if "faltantes" in nombre.lower() or "observaciones" in nombre.lower():
            return str(int(valor))
        return f"{valor:.4f}"
    return str(valor)


def render_descriptive_stats(estadisticas: dict, tabla_resumen: pd.DataFrame):
    st.subheader("📊 Estadísticas Descriptivas")
    cols = st.columns(len(estadisticas))
    for idx, (categoria, valores) in enumerate(estadisticas.items()):
        with cols[idx]:
            st.markdown(f"**{categoria}**")
            for nombre, valor in valores.items():
                st.text(f"{nombre}: {_format_stat_value(nombre, valor)}")

    with st.expander("📋 Ver tabla detallada de estadísticas"):
        st.dataframe(tabla_resumen, width='stretch')
    st.markdown("---")


# ---------------------------------------------------------------------------
# Sección: tabla de datos
# ---------------------------------------------------------------------------

def render_data_table(df: pd.DataFrame):
    st.subheader("📋 Datos Completos")
    st.dataframe(
        df,
        width='stretch',
        hide_index=True,
        column_config={
            "Fecha": st.column_config.DateColumn("Fecha", format="YYYY-MM", help="Fecha del registro"),
            "Valor": st.column_config.NumberColumn("Valor", format="%.4f", help="Valor de la serie"),
        },
    )
    st.markdown("---")


# ---------------------------------------------------------------------------
# Sección: descargas
# ---------------------------------------------------------------------------

def _download_button(label: str, data: bytes, filename: str, mime: str, key_suffix: str):
    """Renderiza un bloque de descarga con input de nombre de archivo."""
    filename_input = st.text_input(f"Nombre del archivo ({key_suffix.upper()}):",
                                    value=filename, key=f"filename_{key_suffix}")
    st.download_button(
        label=f"📥 Descargar {key_suffix.upper()}",
        data=data,
        file_name=filename_input,
        mime=mime,
        width='stretch',
    )


def render_downloads(
    df: pd.DataFrame,
    tabla_resumen: pd.DataFrame,
    df_crecimiento: pd.DataFrame,
    series_code: str,
    start_date: str,
    end_date: str,
):
    st.subheader("💾 Descargar Datos")
    base_name = f"{series_code}_{start_date}_to_{end_date}"
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### CSV")
        _download_button(
            label="CSV",
            data=to_csv_bytes(df),
            filename=f"{base_name}.csv",
            mime="text/csv",
            key_suffix="csv",
        )

    with col2:
        st.markdown("### Excel")
        _download_button(
            label="Excel",
            data=to_excel_bytes(df, tabla_resumen, df_crecimiento),
            filename=f"{base_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key_suffix="xlsx",
        )

    with st.expander("ℹ️ Información sobre los archivos"):
        st.markdown("""
        **CSV:** Datos de la serie, compatible con Excel y Google Sheets.

        **Excel:** Tres hojas incluidas:
        1. **Datos** – Serie temporal completa
        2. **Estadisticas** – Estadísticas descriptivas
        3. **Crecimiento** – Tasas de crecimiento calculadas
        """)


# ---------------------------------------------------------------------------
# Pantalla inicial (sin datos)
# ---------------------------------------------------------------------------

def render_welcome():
    st.info("👈 Configura los parámetros en la barra lateral y haz clic en 'Consultar Serie'")

    with st.expander("🎯 Guía Rápida de Uso", expanded=True):
        st.markdown("""
        ### ¿Cómo usar esta aplicación?
        1. **Selecciona o ingresa un código de serie** en la barra lateral
        2. **Define el período** de análisis (fecha inicio y fin)
        3. **Haz clic en "Consultar Serie"** para obtener los datos

        ### 📈 Qué puedes hacer:
        - Visualizar la serie temporal completa
        - Calcular tasas de crecimiento interperíodo y anual
        - Analizar estadísticas descriptivas por categorías
        - Descargar los datos en CSV o Excel
        """)

    st.subheader("📚 Series Populares")
    cols = st.columns(4)
    for idx, (codigo, descripcion) in enumerate(list(SERIES_POPULARES.items())[:8]):
        with cols[idx % 4]:
            st.markdown(f"**{codigo}**")
            st.caption(descripcion[:40] + "...")


# ---------------------------------------------------------------------------
# Pantalla de error
# ---------------------------------------------------------------------------

def render_error(error: Exception):
    st.error(f"❌ Error al procesar la consulta: {error}")
    with st.expander("🔧 Solución de problemas"):
        st.markdown("""
        1. **Código de serie:** Verifica que sea correcto (ej: PN01275PM)
        2. **Formato de fechas:** Usa YYYY-M (ej: 2023-1). Inicio debe ser anterior al fin.
        3. **Conexión:** Verifica tu internet o si la API del BCRP está disponible.
        4. **Series de ejemplo para probar:** `PN01275PM`, `PN01794AM`, `PN01239PM`
        """)
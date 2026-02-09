"""
Aplicación Streamlit para análisis de series del BCRP
"""

from series_analyzer import SeriesAnalyzer
from matplotlib.figure import Figure
from bcrp_client import BCRPClient
from matplotlib.axes import Axes
from io import BytesIO

import matplotlib.pyplot as plt
import streamlit as st
import pandas as pd

# Configuración de la página
st.set_page_config(
    page_title="BCRP Series Analyzer Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título y descripción
st.title("📊 Analizador de Series Económicas del BCRP")
st.markdown("""
Esta aplicación permite consultar y analizar series económicas del Banco Central de Reserva del Perú (BCRP).
Ingresa el código de la serie, define el período de análisis y explora las estadísticas.
""")

# Sidebar para parámetros
st.sidebar.header("⚙️ Parámetros de Consulta")

# Ejemplos de series populares
series_ejemplos = {
    "PN38714BM": "Balanza comercial - valores FOB (millones US$) - Exportaciones",
    "PN38718BM": "Balanza comercial - valores FOB (millones US$) - Importaciones",
    "PN02311FM": "Ingresos corrientes del gobierno general (millones S/) - Total Ingresos Corrientes",
    "PN01207PM": "Tipo de cambio - promedio del periodo (S/ por US$) - Interbancario - Promedio",
    "PN31879GM": "Puestos de trabajo e ingresos del sector formal - Puestos de trabajo del sector formal total (miles)",
    "PN31883GM": "Puestos de trabajo e ingresos del sector formal - Ingresos promedio del sector formal total nominal (S/)",
}

# Seleccionar serie predefinida o ingresar manual
serie_seleccionada = st.sidebar.selectbox(
    "Seleccionar serie de ejemplo:",
    options=["Personalizada"] + list(series_ejemplos.keys()),
    format_func=lambda x: series_ejemplos.get(x, "Personalizada")
)

if serie_seleccionada == "Personalizada":
    series_code = st.sidebar.text_input("Código de la serie:", value="PN01275PM")
else:
    series_code = st.sidebar.text_input("Código de la serie:", value=serie_seleccionada)
    st.sidebar.info(f"Serie: {series_ejemplos.get(series_code, 'Desconocida')}")

# Fechas
col1, col2 = st.sidebar.columns(2)
with col1:
    start_date = st.text_input("Fecha inicio (YYYY-M):", value="2022-1")
with col2:
    end_date = st.text_input("Fecha fin (YYYY-M):", value="2023-12")

# Botón de consulta
consultar = st.sidebar.button("🔍 Consultar Serie", type="primary", use_container_width=True)

# Información de ayuda
with st.sidebar.expander("ℹ️ Ayuda"):
    st.markdown("""
    **Formato de fechas:** 
    - Usar formato YYYY-M (ej: 2023-1 para enero 2023)
    - Dejar en blanco para usar límites por defecto
    
    **Ejemplos de códigos:**
    - PN01275PM: Tipo de cambio
    - PN01794AM: Reservas internacionales
    - PN01239PM: Índice de precios
    
    **Nota:** Los datos son obtenidos de la API pública del BCRP.
    """)

# Espaciador
st.sidebar.markdown("---")

# Información sobre la aplicación
st.sidebar.markdown("""
**📊 BCRP Series Analyzer v1.0**

Desarrollado para análisis de series económicas del Banco Central de Reserva del Perú.

*Última actualización: Febrero 2024*
""")

# Contenido principal
if consultar and series_code:
    try:
        # Mostrar indicador de progreso
        with st.spinner(f"Consultando serie {series_code}..."):
            # Crear cliente y obtener datos
            client = BCRPClient(series_code, start_date, end_date)
            df, title = client.get_data()
            
            if df.empty:
                st.error("No se obtuvieron datos para la serie especificada")
                st.stop()
            
            # Crear analizador
            analyzer = SeriesAnalyzer(df)
            
            # Mostrar información de la serie
            st.success(f"✅ Datos obtenidos exitosamente")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Serie", series_code)
            with col2:
                st.metric("Período", f"{df['Fecha'].min():%b %Y} - {df['Fecha'].max():%b %Y}")
            with col3:
                st.metric("Observaciones", len(df))
            
            st.markdown(f"**Título:** {title}")
            
            # Separador
            st.markdown("---")
            
            # Gráfico principal - Serie temporal
            st.subheader("📈 Serie Temporal")
            
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Gráfico de línea
            ax.plot(df["Fecha"], df["Valor"], 
                    color='#1f77b4', 
                    linewidth=2, 
                    marker='o', 
                    markersize=4,
                    label="Valor")
            
            # Personalización
            ax.set_title(f"{title}\nPeríodo: {df['Fecha'].min():%b %Y} - {df['Fecha'].max():%b %Y}", 
                        fontsize=14, fontweight='bold')
            ax.set_xlabel("Fecha", fontsize=12)
            ax.set_ylabel("Valor", fontsize=12)
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            # Formato de fechas en eje X
            fig.autofmt_xdate()
            
            st.pyplot(fig)
            
            # Separador
            st.markdown("---")
            
            # Tasa de crecimiento anual
            st.subheader("📈 Tasas de Crecimiento")
            
            # Calcular tasas de crecimiento
            df_crecimiento = analyzer.calculate_growth_rates()
            
            if not df_crecimiento.empty:
                # Con type hints
                fig2: Figure
                ax1: Axes
                ax2: Axes

                # Gráfico de tasas de crecimiento
                fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
                
                # Gráfico 1: Crecimiento interperíodo
                bars1 = ax1.bar(
                    df_crecimiento["Fecha"],
                    df_crecimiento["Crecimiento_Interperiodo"], 
                    color="#2ca02d",
                    alpha=0.7,
                    label="Crecimiento Interperíodo"
                )

                ax1.axhline(y=0, color='red', linestyle='-', alpha=0.3)
                ax1.set_title("Tasa de Crecimiento Interperíodo (%)", fontsize=12)
                ax1.set_xlabel("Fecha")
                ax1.set_ylabel("Crecimiento %")
                ax1.grid(True, alpha=0.3)
                ax1.legend()
                '''
                ax1.bar_label(
                    bars1,
                    fmt="%.2f%%",
                    padding=3,
                    fontsize=9
                )
                '''
                
                # Gráfico 2: Crecimiento anual
                bars2 = ax2.bar(
                    df_crecimiento["Fecha"],
                    df_crecimiento["Crecimiento_Anual"],
                    color="#ff7f0e",
                    alpha=0.7,
                    label="Crecimiento Anual"
                )
                
                ax2.axhline(y=0, color='red', linestyle='-', alpha=0.3)
                ax2.set_title("Tasa de Crecimiento Anual (%)", fontsize=12)
                ax2.set_xlabel("Fecha")
                ax2.set_ylabel("Crecimiento %")
                ax2.grid(True, alpha=0.3)
                ax2.legend()
                '''
                ax2.bar_label(
                    bars2,
                    fmt="%.2f%%",
                    padding=3,
                    fontsize=9
                )
                '''

                plt.tight_layout()
                st.pyplot(fig2)
                
                # Tabla de tasas de crecimiento
                with st.expander("📋 Ver tabla de tasas de crecimiento"):
                    st.dataframe(
                        df_crecimiento.round(4),
                        use_container_width=True,
                        column_config={
                            "Fecha": st.column_config.DateColumn(
                                "Fecha",
                                format="YYYY-MM"
                            ),
                            "Crecimiento_Interperiodo": st.column_config.NumberColumn(
                                "Crec. Interperíodo (%)",
                                format="%.2f"
                            ),
                            "Crecimiento_Anual": st.column_config.NumberColumn(
                                "Crec. Anual (%)",
                                format="%.2f"
                            )
                        }
                    )
            
            # Separador
            st.markdown("---")
            
            # Estadísticas descriptivas
            st.subheader("📊 Estadísticas Descriptivas")
            
            # Obtener estadísticas
            estadisticas = analyzer.descriptive_statistics()
            
            # Mostrar estadísticas en cuadros organizados
            cols = st.columns(len(estadisticas))
            
            for idx, (categoria, valores) in enumerate(estadisticas.items()):
                with cols[idx]:
                    st.markdown(f"**{categoria}**")
                    for nombre, valor in valores.items():
                        if isinstance(valor, float):
                            if "faltantes" in nombre.lower() or "observaciones" in nombre.lower():
                                st.text(f"{nombre}: {int(valor)}")
                            else:
                                st.text(f"{nombre}: {valor:.4f}")
                        else:
                            st.text(f"{nombre}: {valor}")
            
            # Tabla detallada de estadísticas
            with st.expander("📋 Ver tabla detallada de estadísticas"):
                tabla_resumen = analyzer.get_summary_table()
                st.dataframe(tabla_resumen, use_container_width=True)
            
            # Separador
            st.markdown("---")
            
            # Tabla de datos
            st.subheader("📋 Datos Completos")
            
            # Mostrar datos con formato
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Fecha": st.column_config.DateColumn(
                        "Fecha",
                        format="YYYY-MM",
                        help="Fecha del registro"
                    ),
                    "Valor": st.column_config.NumberColumn(
                        "Valor",
                        format="%.4f",
                        help="Valor de la serie"
                    )
                }
            )
            
            # Separador
            st.markdown("---")
            
            # Sección de descargas
            st.subheader("💾 Descargar Datos")
            
            # Crear dos columnas para botones de descarga
            col_dl1, col_dl2 = st.columns(2)
            
            # Función para descargar con nombre personalizado
            def create_download_link(data, filename, filetype):
                """Crea un enlace de descarga para los datos"""
                import base64
                b64 = base64.b64encode(data).decode()
                return f'<a href="data:file/{filetype};base64,{b64}" download="{filename}">Descargar {filetype.upper()}</a>'
            
            with col_dl1:
                st.markdown("### Descargar como CSV")
                
                # Nombre de archivo sugerido
                default_csv_name = f"{series_code}_{start_date}_to_{end_date}.csv"
                csv_filename = st.text_input("Nombre del archivo CSV:", 
                                            value=default_csv_name,
                                            key="csv_name")
                
                # Crear CSV
                csv_data = df.to_csv(index=False).encode('utf-8')
                
                # Botón de descarga CSV
                st.download_button(
                    label="📥 Descargar CSV",
                    data=csv_data,
                    file_name=csv_filename,
                    mime="text/csv",
                    use_container_width=True
                )
            
            with col_dl2:
                st.markdown("### Descargar como Excel")
                
                # Nombre de archivo sugerido
                default_excel_name = f"{series_code}_{start_date}_to_{end_date}.xlsx"
                excel_filename = st.text_input("Nombre del archivo Excel:",
                                                value=default_excel_name,
                                                key="excel_name")
                
                # Crear Excel en memoria
                output = BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    # Hoja 1: Datos completos
                    df.to_excel(writer, sheet_name='Datos', index=False)
                    
                    # Hoja 2: Estadísticas
                    if not tabla_resumen.empty:
                        tabla_resumen.to_excel(writer, sheet_name='Estadisticas', index=False)
                    
                    # Hoja 3: Tasas de crecimiento
                    if not df_crecimiento.empty:
                        df_crecimiento.to_excel(writer, sheet_name='Crecimiento', index=False)
                
                excel_data = output.getvalue()
                
                # Botón de descarga Excel
                st.download_button(
                    label="📥 Descargar Excel",
                    data=excel_data,
                    file_name=excel_filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            
            # Información adicional sobre los archivos
            with st.expander("ℹ️ Información sobre los archivos"):
                st.markdown("""
                **Archivo CSV:**
                - Contiene los datos de la serie en formato tabla
                - Fácil de abrir con Excel, Google Sheets o cualquier editor de texto
                
                **Archivo Excel:**
                - Contiene múltiples hojas:
                  1. **Datos**: Serie temporal completa
                  2. **Estadisticas**: Estadísticas descriptivas
                  3. **Crecimiento**: Tasas de crecimiento calculadas
                - Incluye formato y múltiples hojas de cálculo
                """)
    
    except Exception as e:
        st.error(f"❌ Error al procesar la consulta: {str(e)}")
        
        # Sugerencias para solucionar el error
        with st.expander("🔧 Solución de problemas"):
            st.markdown("""
            **Posibles soluciones:**
            
            1. **Verifica el código de la serie:**
                - Asegúrate que el código sea correcto (ej: PN01275PM)
                - Consulta el catálogo de series del BCRP
            
            2. **Revisa el formato de fechas:**
                - Usa el formato YYYY-M (ej: 2023-1)
                - La fecha de inicio debe ser anterior a la fecha fin
            
            3. **Problemas de conexión:**
                - Verifica tu conexión a internet
                - La API del BCRP podría estar temporalmente indisponible
            
            4. **Código de serie no válido:**
                - Algunas series requieren suscripción especial
                - Prueba con series públicas como PN01275PM
            
            **Series de ejemplo para probar:**
            - `PN01275PM`: Tipo de cambio
            - `PN01794AM`: Reservas internacionales
            - `PN01239PM`: Índice de precios
            """)

else:
    # Pantalla inicial
    st.info("👈 Configura los parámetros en la barra lateral y haz clic en 'Consultar Serie'")
    
    # Mostrar guía de uso
    with st.expander("🎯 Guía Rápida de Uso", expanded=True):
        st.markdown("""
        ### ¿Cómo usar esta aplicación?
        
        1. **Selecciona o ingresa un código de serie** en la barra lateral
        2. **Define el período** de análisis (fecha inicio y fin)
        3. **Haz clic en "Consultar Serie"** para obtener los datos
        
        ### 📈 Qué puedes hacer con los datos:
        
        - **Visualizar la serie temporal** completa
        - **Calcular tasas de crecimiento** interperíodo y anual
        - **Analizar estadísticas descriptivas** organizadas por categorías
        - **Descargar los datos** en formato CSV o Excel con nombre personalizado
        
        ### 🎯 Ejemplo de consulta:
        
        Para analizar el tipo de cambio:
        - Código: `PN01275PM`
        - Inicio: `2022-1`
        - Fin: `2023-12`
        - Haz clic en **Consultar Serie**
        """)
    
    # Ejemplos de series
    st.subheader("📚 Ejemplos de Series Populares")
    
    cols = st.columns(4)
    series_ejemplo_demo = list(series_ejemplos.items())[:8]
    
    for idx, (codigo, descripcion) in enumerate(series_ejemplo_demo):
        with cols[idx % 4]:
            st.markdown(f"**{codigo}**")
            st.caption(descripcion[:30] + "...")

# Pie de página
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
    <p><strong>BCRP Series Analyzer Pro</strong> | Desarrollado con Streamlit</p>
    <p><small>Datos obtenidos de la API pública del Banco Central de Reserva del Perú</small></p>
    <p><small>Esta herramienta es para fines educativos y de análisis</small></p>
    </div>
    """,
    unsafe_allow_html=True
)

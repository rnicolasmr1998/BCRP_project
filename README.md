# 📊 BCRP Series Analyzer Pro

Aplicación web para consultar y analizar series económicas del Banco Central de Reserva del Perú (BCRP). Permite visualizar datos históricos, calcular tasas de crecimiento y explorar estadísticas descriptivas de cualquier serie pública disponible en la API del BCRP.

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Tecnologías Utilizadas](#️-tecnologías-utilizadas)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Series de Ejemplo](#-series-de-ejemplo)
- [Módulos Principales](#-módulos-principales)
- [Notas Importantes](#-notas-importantes)
- [Próximas Mejoras](#-próximas-mejoras-sugeridas)
- [Licencia](#-licencia)

---

## ✨ Características

- Consulta de cualquier serie pública de la API del BCRP por código
- Selección de series predefinidas populares desde un menú desplegable
- Filtrado por rango de fechas personalizado
- Visualización de la serie temporal con gráfico de líneas
- Cálculo de tasas de crecimiento interperíodo y anual
- Estadísticas descriptivas organizadas por categorías
- Exportación de datos en formato **CSV** y **Excel** (multi-hoja)

---

## 🛠️ Tecnologías Utilizadas

| Tecnología | Descripción |
| --- | --- |
| **Streamlit** | Framework de interfaz web |
| **Pandas** | Manipulación y análisis de datos |
| **Matplotlib** | Visualización de gráficos |
| **Requests** | Consumo de la API REST del BCRP |
| **OpenPyXL** | Generación de archivos Excel |

---

## 📁 Estructura del Proyecto

```bash
bcrp_analyzer/
├── app.py                  # Punto de entrada — orquestador principal
├── requirements.txt        # Dependencias del proyecto
├── core/                   # Lógica de negocio (sin dependencias de UI)
│   ├── __init__.py
│   ├── bcrp_client.py      # Cliente HTTP para la API del BCRP
│   └── series_analyzer.py  # Estadísticas y tasas de crecimiento
├── ui/                     # Componentes de interfaz Streamlit
│   ├── __init__.py
│   └── components.py       # Funciones render_* reutilizables
└── utils/                  # Utilidades sin estado
    ├── __init__.py
    ├── charts.py           # Generación de figuras matplotlib
    └── exports.py          # Exportación a CSV y Excel
```

### Principios de diseño

- **`core/`** no importa Streamlit — puede usarse desde notebooks o scripts sin UI
- **`ui/`** centraliza toda la capa visual en funciones `render_*` independientes
- **`utils/`** contiene funciones puras sin efectos secundarios
- **`app.py`** solo orquesta: obtiene parámetros → ejecuta lógica → llama UI

---

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/bcrp-analyzer.git
cd bcrp-analyzer

# Crear entorno virtual (recomendado)
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows

# Instalar dependencias
pip install -r requirements.txt

# Iniciar la aplicación
streamlit run app.py
```

---

## 💻 Uso

1. **Seleccionar una serie** — elige una de las series predefinidas o ingresa un código manualmente
2. **Definir el período** — ingresa las fechas de inicio y fin en formato `YYYY-M` (ej: `2022-1`)
3. **Consultar** — haz clic en **🔍 Consultar Serie**
4. **Explorar resultados:**
   - 📈 Gráfico de la serie temporal
   - 📊 Tasas de crecimiento interperíodo y anual
   - 🔢 Estadísticas descriptivas por categoría
   - 📋 Tabla de datos completa
5. **Exportar** — descarga los datos en CSV o Excel con nombre personalizado

### Formato de fechas

```text
YYYY-M    →    2023-1   (enero 2023)
               2023-12  (diciembre 2023)
```

---

## 📚 Series de Ejemplo

| Código | Descripción |
| --- | --- |
| `PN01275PM` | Tipo de cambio interbancario promedio (S/ por US$) |
| `PN38714BM` | Balanza comercial — Exportaciones FOB (millones US$) |
| `PN38718BM` | Balanza comercial — Importaciones FOB (millones US$) |
| `PN02311FM` | Ingresos corrientes del gobierno general (millones S/) |
| `PN01207PM` | Tipo de cambio promedio del período (S/ por US$) |
| `PN31879GM` | Puestos de trabajo del sector formal total (miles) |
| `PN31883GM` | Ingresos promedio del sector formal total nominal (S/) |
| `PN01794AM` | Reservas internacionales netas |

---

## 🧩 Módulos Principales

### `core/bcrp_client.py` — `BCRPClient`

Consume la API REST del BCRP y retorna un `DataFrame` limpio.

| Método | Descripción |
| --- | --- |
| `build_url()` | Construye la URL de consulta con fechas y código de serie |
| `get_data()` | Realiza la petición HTTP y retorna `(DataFrame, título)` |
| `parse_date()` | Convierte fechas del formato BCRP a `datetime` |

### `core/series_analyzer.py` — `SeriesAnalyzer`

Recibe el `DataFrame` y expone análisis estadístico.

| Método | Descripción |
| --- | --- |
| `descriptive_statistics()` | Estadísticas básicas, dispersión, extremos y forma |
| `calculate_growth_rates()` | Tasas de crecimiento interperíodo y anual |
| `get_summary_table()` | Tabla consolidada de todas las estadísticas |
| `filter_by_date_range()` | Retorna un nuevo `SeriesAnalyzer` con datos filtrados |

### `utils/charts.py`

| Función | Descripción |
| --- | --- |
| `plot_time_series()` | Gráfico de línea de la serie temporal |
| `plot_growth_rates()` | Subplots de barras para tasas de crecimiento |

### `utils/exports.py`

| Función | Descripción |
| --- | --- |
| `to_csv_bytes()` | Convierte el DataFrame a bytes CSV |
| `to_excel_bytes()` | Genera un Excel multi-hoja (Datos, Estadísticas, Crecimiento) |

---

## 📝 Notas Importantes

- Los datos provienen de la **API pública del BCRP** y no requieren autenticación
- Algunas series pueden no estar disponibles para todos los períodos
- Los valores marcados como `n.d.` (no disponible) se tratan como `NaN`
- El crecimiento anual requiere al menos **dos años** de datos para calcularse
- Las series con frecuencia distinta a la mensual pueden requerir ajustes en el parseo de fechas

---

## 🔄 Próximas Mejoras Sugeridas

- Soporte para series con frecuencia trimestral y anual
- Comparación simultánea de múltiples series en un mismo gráfico
- Descomposición de series (tendencia, estacionalidad, residuo)
- Pruebas estadísticas (estacionariedad, normalidad)
- Caché de consultas para reducir llamadas a la API
- Buscador de series por nombre o categoría
- Deploy en Streamlit Cloud con URL pública

---

## 📄 Licencia

Proyecto de análisis económico con datos públicos del BCRP — uso educativo y de investigación.

---

> Desarrollado con ❤️ para el análisis de series económicas peruanas 🇵🇪

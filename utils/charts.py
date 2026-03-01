"""
Funciones para generar gráficos de series temporales
"""
from matplotlib.figure import Figure
from matplotlib.axes import Axes

import matplotlib.pyplot as plt
import pandas as pd

def _style_axis(ax: Axes, title: str, xlabel: str = "Fecha", ylabel: str = "Valor"):
    """Aplica estilo base común a un eje matplotlib."""
    ax.set_title(title, fontsize=12)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend()


def plot_time_series(df: pd.DataFrame, title: str) -> Figure:
    """Genera el gráfico principal de la serie temporal."""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(
        df["Fecha"], df["Valor"],
        color="#1f77b4", linewidth=2,
        marker="o", markersize=4, label="Valor",
    )
    period_label = f"{df['Fecha'].min():%b %Y} - {df['Fecha'].max():%b %Y}"
    _style_axis(ax, f"{title}\nPeríodo: {period_label}", ylabel="Valor")
    ax.set_xlabel("Fecha", fontsize=12)
    ax.set_ylabel("Valor", fontsize=12)
    ax.set_title(ax.get_title(), fontsize=14, fontweight="bold")
    fig.autofmt_xdate()
    return fig


def _bar_subplot(ax: Axes, dates, values, color: str, title: str):
    """Renderiza un subplot de barras con línea de cero y estilo común."""
    ax.bar(dates, values, color=color, alpha=0.7, label=title)
    ax.axhline(y=0, color="red", linestyle="-", alpha=0.3)
    _style_axis(ax, title, ylabel="Crecimiento %")


def plot_growth_rates(df_crecimiento: pd.DataFrame) -> Figure:
    """Genera el gráfico de tasas de crecimiento (interperíodo y anual)."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    _bar_subplot(ax1, df_crecimiento["Fecha"], df_crecimiento["Crecimiento_Interperiodo"],
                "#2ca02d", "Tasa de Crecimiento Interperíodo (%)")
    _bar_subplot(ax2, df_crecimiento["Fecha"], df_crecimiento["Crecimiento_Anual"],
                "#ff7f0e", "Tasa de Crecimiento Anual (%)")
    plt.tight_layout()
    return fig
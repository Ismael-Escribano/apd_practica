from pathlib import Path
from typing import Optional
import logging
import time
import numpy as np
import pandas as pd
import plotly.express as px

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

BASE = Path(__file__).resolve().parent
BASE_OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "visualizations"

ORDEN_PATRIMONIO = ["Alto", "Medio", "Bajo"]
COLORES_PATRIMONIO = {
    "Alto": "#1f77b4",
    "Medio": "#ff7f0e",
    "Bajo": "#7f7f7f",
}


def preparar_datos(ruta_csv: Path, anios: Optional[list[int]] = None) -> pd.DataFrame:
    df = pd.read_csv(ruta_csv)

    if anios is not None:
        df = df[df["anio"].isin(anios)]

    df["pernoctaciones_por_hab"] = np.where(
        df["habitantes_ref"] > 0,
        df["total_pernoctaciones"] / df["habitantes_ref"],
        0.0,
    )
    df["viajeros_por_hab"] = np.where(
        df["habitantes_ref"] > 0,
        df["total_viajeros"] / df["habitantes_ref"],
        0.0,
    )
    # Acortamos la etiqueta (Eliminación de "ES-") para evitar solapamientos
    df["etiqueta_corta"] = df["codigo_iso"].str.replace("ES-", "")
    return df.sort_values(["anio", "ccaa_key"])


def crear_grafico_burbujas(
    df: pd.DataFrame,
    titulo: str = "Relación entre actividad turística, población y patrimonio cultural por CCAA",
    salida_html: Optional[Path] = None
):
    max_x = df["habitantes_ref"].max() * 1.08
    max_y = df["total_pernoctaciones"].max() * 1.08

    fig = px.scatter(
        df,
        x="habitantes_ref",
        y="total_pernoctaciones",
        size="n_bic",
        color="nivel_patrimonio",
        text="etiqueta_corta",
        animation_frame="anio",
        hover_name="comunidad",
        custom_data=[
            "nivel_poblacion",
            "n_bic",
            "nivel_patrimonio",
            "total_viajeros",
            "pernoctaciones_por_hab",
        ],
        category_orders={"nivel_patrimonio": ORDEN_PATRIMONIO},
        color_discrete_map=COLORES_PATRIMONIO,
        size_max=52,
        range_x=[-300_000, max_x],
        range_y=[-5_000_000, max_y],
        labels={
            "habitantes_ref": "Población de referencia (habitantes)",
            "total_pernoctaciones": "Pernoctaciones",
            "n_bic": "Bienes de Interés Cultural (BIC)",
            "nivel_patrimonio": "Nivel de patrimonio",
            "anio": "Año",
        },
        title=titulo,
    )

    estilo_traza = {
        "textposition": "top center",
        "marker": {"line": {"width": 1, "color": "black"}, "opacity": 0.85},
        "hovertemplate": (
            "<b>%{hovertext}</b><br>"
            "Población: %{x:,.0f} hab. (%{customdata[0]})<br>"
            "Patrimonio: %{customdata[1]:,.0f} BIC (Nivel %{customdata[2]})<br>"
            "Pernoctaciones: %{y:,.0f}<br>"
            "Viajeros: %{customdata[3]:,.0f}<br>"
            "Presión turística: %{customdata[4]:.2f} pernoct./hab.<extra></extra>"
        ),
    }

    fig.update_traces(**estilo_traza)
    for frame in fig.frames:
        for trace in frame.data:
            trace.update(**estilo_traza)

    fig.update_layout(
        height=640,
        margin={"r": 20, "t": 65, "l": 10, "b": 20},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "left", "x": 0},
    )

    if salida_html is not None:
        salida_html.parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(salida_html, include_plotlyjs="cdn")

    fig.show()
    return fig


if __name__ == "__main__":
    logger.info("Preparando datos...")
    datos_p3 = preparar_datos(BASE / "consulta_p3.csv")

    p3_t_inicio = time.perf_counter()
    output_p3 = BASE_OUTPUT / "p3_poblacion_patrimonio.html"
    logger.info("Creando gráfico de burbujas para P3...")
    crear_grafico_burbujas(df=datos_p3, salida_html=output_p3)
    logger.info(f"Gráfico guardado en: {output_p3} ({time.perf_counter() - p3_t_inicio:.2f}s)")
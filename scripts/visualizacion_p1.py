from pathlib import Path
from typing import Optional
import logging
import time
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

BASE = Path(__file__).resolve().parent
BASE_OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "visualizations"

CCAA_NOMBRE = {
    1: "Andalucía",
    2: "Aragón",
    3: "Principado de Asturias",
    4: "Illes Balears",
    5: "Canarias",
    6: "Cantabria",
    7: "Castilla y León",
    8: "Castilla-La Mancha",
    9: "Cataluña",
    10: "Comunitat Valenciana",
    11: "Extremadura",
    12: "Galicia",
    13: "Comunidad de Madrid",
    14: "Región de Murcia",
    15: "Comunidad Foral de Navarra",
    16: "País Vasco",
    17: "La Rioja",
    18: "Ceuta",
    19: "Melilla",
}

TIPO_ALOJAMIENTO = {
    1: "Hotel",
    2: "Apartamento turístico",
    3: "Camping",
    4: "Turismo rural",
}

COLORES_ALOJAMIENTO = {
    "Hotel": "#1d73b1",
    "Apartamento turístico": "#ff7700",
    "Camping": "#2fa32f",
    "Turismo rural": "#925c51",
}


def preparar_datos(ruta_csv: Path, anios: Optional[list[int]] = None) -> pd.DataFrame:
    df = pd.read_csv(ruta_csv)

    df["comunidad"] = df["ccaa_key"].map(CCAA_NOMBRE)
    claves_sin_ccaa = df[df["comunidad"].isna()]["ccaa_key"].unique().tolist()
    if claves_sin_ccaa:
        logger.error(f"Claves ccaa_key sin mapear: {claves_sin_ccaa}")

    df["alojamiento"] = df["tipo_key"].map(TIPO_ALOJAMIENTO)
    claves_sin_tipo = df[df["alojamiento"].isna()]["tipo_key"].unique().tolist()
    if claves_sin_tipo:
        logger.error(f"Claves tipo_key sin mapear: {claves_sin_tipo}")

    if anios is not None:
        df = df[df["anio"].isin(anios)]

    # Dejamos valores nulos como 0
    df["total_pernoctaciones"] = df["total_pernoctaciones"].fillna(0)
    df["total_viajeros"] = df["total_viajeros"].fillna(0)
    df["estancia_media"] = np.where(
        df["total_viajeros"] > 0,
        df["total_pernoctaciones"] / df["total_viajeros"],
        0.0,
    )
    return df.sort_values(["anio", "ccaa_key", "tipo_key"])


def crear_grafico_distribucion_ccaa(
    df: pd.DataFrame,
    titulo: str = "Distribución de pernoctaciones por CCAA y tipo de alojamiento",
    salida_html: Optional[Path] = None
):
    anio_ref = df["anio"].max()
    orden_ccaa = (
        df[df["anio"] == anio_ref]
        .groupby("comunidad")["total_pernoctaciones"]
        .sum()
        .sort_values(ascending=True)
        .index.tolist()
    )
    max_x = df.groupby(["anio", "comunidad"])["total_pernoctaciones"].sum().max()

    fig = px.bar(
        df.sort_values(["anio", "tipo_key"]),
        x="total_pernoctaciones",
        y="comunidad",
        color="alojamiento",
        orientation="h",
        animation_frame="anio",
        custom_data=["alojamiento", "total_viajeros", "estancia_media"],
        category_orders={
            "comunidad": orden_ccaa,
            "alojamiento": list(TIPO_ALOJAMIENTO.values()),
        },
        color_discrete_map=COLORES_ALOJAMIENTO,
        range_x=[0, max_x * 1.05],
        labels={
            "total_pernoctaciones": "Pernoctaciones",
            "comunidad": "Comunidad Autónoma",
            "alojamiento": "Tipo de alojamiento",
            "anio": "Año",
        },
        title=titulo,
    )

    estilo_hover = (
        "<b>%{y}</b> — %{customdata[0]}<br>"
        "Pernoctaciones: %{x:,.0f}<br>"
        "Viajeros: %{customdata[1]:,.0f}<br>"
        "Estancia media: %{customdata[2]:.2f} noches<extra></extra>"
    )

    fig.update_traces(hovertemplate=estilo_hover)
    for frame in fig.frames:
        for trace in frame.data:
            trace.update(hovertemplate=estilo_hover)

    fig.update_layout(
        height=680,
        margin={"r": 20, "t": 65, "l": 10, "b": 20},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "left", "x": 0},
    )

    if salida_html is not None:
        salida_html.parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(salida_html, include_plotlyjs="cdn")

    fig.show()
    return fig


def crear_grafico_evolucion_temporal(
    df: pd.DataFrame,
    titulo: str = "Evolución de pernoctaciones por tipo de alojamiento",
    salida_html: Optional[Path] = None
):
    df_esp = (
        df.groupby(["anio", "tipo_key", "alojamiento"], as_index=False)[
            ["total_pernoctaciones", "total_viajeros"]
        ]
        .sum()
    )
    df_esp["comunidad"] = "Total España"
    df_esp["estancia_media"] = np.where(
        df_esp["total_viajeros"] > 0,
        df_esp["total_pernoctaciones"] / df_esp["total_viajeros"],
        0.0,
    )

    columnas = [
        "anio", "comunidad", "tipo_key", "alojamiento",
        "total_pernoctaciones", "total_viajeros", "estancia_media",
    ]
    df_evol = pd.concat([df_esp[columnas], df[columnas]], ignore_index=True)

    anio_ref = df["anio"].max()
    ranking_ccaa = (
        df[df["anio"] == anio_ref]
        .groupby("comunidad")["total_pernoctaciones"]
        .sum()
        .sort_values(ascending=False)
        .index.tolist()
    )
    territorios = ["Total España"] + ranking_ccaa
    alojamientos = list(TIPO_ALOJAMIENTO.values())
    n_aloj = len(alojamientos)

    fig = go.Figure()
    for idx_t, terr in enumerate(territorios):
        sub_t = df_evol[df_evol["comunidad"] == terr]
        for aloj in alojamientos:
            sub_a = sub_t[sub_t["alojamiento"] == aloj].sort_values("anio")
            fig.add_trace(
                go.Scatter(
                    x=sub_a["anio"],
                    y=sub_a["total_pernoctaciones"],
                    name=aloj,
                    mode="lines+markers",
                    stackgroup="one",
                    line={"color": COLORES_ALOJAMIENTO[aloj], "width": 1.5},
                    visible=(idx_t == 0),
                    customdata=np.stack(
                        [sub_a["total_viajeros"], sub_a["estancia_media"]], axis=-1
                    ),
                    hovertemplate=(
                        f"<b>{terr} — {aloj}</b><br>"
                        "Pernoctaciones: %{y:,.0f}<br>"
                        "Viajeros: %{customdata[0]:,.0f}<br>"
                        "Estancia media: %{customdata[1]:.2f} noches<extra></extra>"
                    ),
                )
            )

    botones = []
    for idx_t, terr in enumerate(territorios):
        visibilidad = [False] * (len(territorios) * n_aloj)
        for j in range(n_aloj):
            visibilidad[idx_t * n_aloj + j] = True
        botones.append(
            {
                "label": terr,
                "method": "update",
                "args": [
                    {"visible": visibilidad},
                    {"title": f"{titulo} — {terr}"},
                ],
            }
        )

    fig.update_layout(
        title=f"{titulo} — Total España",
        xaxis={"title": "Año", "dtick": 1},
        yaxis={"title": "Pernoctaciones"},
        hovermode="x unified",
        height=560,
        margin={"r": 20, "t": 85, "l": 10, "b": 20},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "left", "x": 0},
        updatemenus=[
            {
                "buttons": botones,
                "direction": "down",
                "showactive": True,
                "x": 1.0,
                "xanchor": "right",
                "y": 1.13,
                "yanchor": "top",
            }
        ],
    )

    if salida_html is not None:
        salida_html.parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(salida_html, include_plotlyjs="cdn")

    fig.show()
    return fig


if __name__ == "__main__":
    logger.info("Preparando datos...")
    datos_p1 = preparar_datos(BASE / "consulta_p1.csv")

    dist_t_inicio = time.perf_counter()
    output_dist = BASE_OUTPUT / "p1_distribucion_ccaa.html"
    logger.info("Creando gráfico de distribución por CCAA...")
    crear_grafico_distribucion_ccaa(datos_p1, salida_html=output_dist)
    logger.info(f"Gráfico guardado en: {output_dist} ({time.perf_counter() - dist_t_inicio:.2f}s)")

    evol_t_inicio = time.perf_counter()
    output_evol = BASE_OUTPUT / "p1_evolucion_temporal.html"
    logger.info("Creando gráfico de evolución temporal...")
    crear_grafico_evolucion_temporal(datos_p1, salida_html=output_evol)
    logger.info(f"Gráfico guardado en: {output_evol} ({time.perf_counter() - evol_t_inicio:.2f}s)")
"""
Nota Ismael (01-12-2026):
    Este script reemplaza a "mapa_coropletico.py", para más
    información, lee la nota de ese archivo.
"""
from pathlib import Path
from typing import Optional
import logging
import geopandas as gpd
import pandas as pd
import plotly.express as px
from shapely.affinity import translate

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
BASE = Path(__file__).resolve().parent
BASE_OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "visualizations"

ETIQUETA_ORIGEN = {None: "totales", 1: "nacionales", 2: "extranjeros"}
ORIGEN = None # None = total, 1 = nacionales, 2 = extranjeros

# ccaa_key (CSV) -> código ISO. Ceuta y Melilla se agrupan porque GADM las trae juntas
CCAA_ISO = {
    1: "ES-AN", 2: "ES-AR", 3: "ES-AS", 4: "ES-IB", 5: "ES-CN",
    6: "ES-CB", 7: "ES-CL", 8: "ES-CM", 9: "ES-CT", 10: "ES-VC",
    11: "ES-EX", 12: "ES-GA", 13: "ES-MD", 14: "ES-MC", 15: "ES-NC",
    16: "ES-PV", 17: "ES-RI", 18: "ES-CEML", 19: "ES-CEML",
}

# NAME_1 (GADM) -> código ISO
GADM_ISO = {
    "Andalucía": "ES-AN",
    "Aragón": "ES-AR",
    "PrincipadodeAsturias": "ES-AS",
    "IslasBaleares": "ES-IB",
    "IslasCanarias": "ES-CN",
    "Cantabria": "ES-CB",
    "Castilla-LaMancha": "ES-CM",
    "CastillayLeón": "ES-CL",
    "Cataluña": "ES-CT",
    "ComunidadValenciana": "ES-VC",
    "Extremadura": "ES-EX",
    "Galicia": "ES-GA",
    "LaRioja": "ES-RI",
    "ComunidaddeMadrid": "ES-MD",
    "RegióndeMurcia": "ES-MC",
    "ComunidadForaldeNavarra": "ES-NC",
    "PaísVasco": "ES-PV",
    "CeutayMelilla": "ES-CEML",
}

# código ISO -> Nombre (no el de GADM)
ISO_NOMBRE = {
    "ES-AN": "Andalucía",
    "ES-AR": "Aragón",
    "ES-AS": "Principado de Asturias",
    "ES-IB": "Illes Balears",
    "ES-CN": "Canarias",
    "ES-CB": "Cantabria",
    "ES-CL": "Castilla y León",
    "ES-CM": "Castilla-La Mancha",
    "ES-CT": "Cataluña",
    "ES-VC": "Comunitat Valenciana",
    "ES-EX": "Extremadura",
    "ES-GA": "Galicia",
    "ES-MD": "Comunidad de Madrid",
    "ES-MC": "Región de Murcia",
    "ES-NC": "Comunidad Foral de Navarra",
    "ES-PV": "País Vasco",
    "ES-RI": "La Rioja",
    "ES-CEML": "Ceuta y Melilla",
}


def cargar_geojson_espana(ruta_geojson: Path) -> gpd.GeoDataFrame:
    g = gpd.read_file(ruta_geojson)
    g["codigo_iso"] = g["NAME_1"].map(GADM_ISO)
    sin_asignar = g[g["codigo_iso"].isna()]["NAME_1"].tolist()
    if sin_asignar:
        logger.warning(f"Sin asignar: {sin_asignar}")
    g = g[["codigo_iso", "geometry"]].dissolve(by="codigo_iso", as_index=False)

    # Canarias en un recuadro cerca de la península
    es_can = g["codigo_iso"] == "ES-CN"
    g.loc[es_can, "geometry"] = g.loc[es_can, "geometry"].apply(
        lambda geom: translate(geom, xoff=6.5, yoff=5.5)
    )
    return g


def preparar_datos_viajeros(
    ruta_csv: Path, 
    origen: Optional[int] = 0, 
    anios: Optional[list[int]] = None,
) -> pd.DataFrame:
    df = pd.read_csv(ruta_csv)
    df["codigo_iso"] = df["ccaa_key"].map(CCAA_ISO)
    claves_sin_iso = df[df["codigo_iso"].isna()]["ccaa_key"].unique().tolist()
    if claves_sin_iso:
        logger.warning(f"Claves sin ISO: {claves_sin_iso}") 

    if origen is not None:
        df = df[df["origen_key"] == origen]
    if anios is not None:
        df = df[df["anio"].isin(anios)]

    agg = df.groupby(["anio", "codigo_iso"], as_index=False)["total_viajeros"].sum()

    todos_anios = sorted(agg["anio"].unique())
    rejilla = pd.MultiIndex.from_product(
        [todos_anios, list(ISO_NOMBRE.keys())],
        names=["anio", "codigo_iso"],
    ).to_frame(index=False)

    resultado = rejilla.merge(agg, on=["anio", "codigo_iso"], how="left")
    resultado["comunidad"] = resultado["codigo_iso"].map(ISO_NOMBRE)
    return resultado.sort_values(["anio", "comunidad"])


def crear_mapa_coropletico(
    df: pd.DataFrame,
    geojson: dict,
    columna_valor: str = "total_viajeros",
    etiqueta_valor: str = "Viajeros",
    titulo: str = "",
    cmap: str = "YlOrRd",
    salida_html: Path | None = None,
):
    vmin = df[columna_valor].min()
    vmax = df[columna_valor].max()

    fig = px.choropleth(
        df,
        geojson=geojson,
        locations="codigo_iso",
        featureidkey="properties.codigo_iso",
        color=columna_valor,
        animation_frame="anio",
        hover_name="comunidad",
        color_continuous_scale=cmap,
        range_color=[vmin, vmax],
        labels={columna_valor: etiqueta_valor, "anio": "Año"},
        title=titulo,
    )

    estilo_traza = dict(
        marker_line_color="black",
        marker_line_width=0.6,
        hovertemplate=(
            "<b>%{hovertext}</b><br>"
            f"{etiqueta_valor}: %{{z:{',.0f'}}}<extra></extra>"
        ),
    )

    # Aplicar estilo y formato de tooltip tanto al fotograma inicial como al resto de años
    fig.update_traces(**estilo_traza)
    for frame in fig.frames:
        for trace in frame.data:
            trace.update(**estilo_traza)

    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(
        margin={"r": 10, "t": 55, "l": 10, "b": 10},
        coloraxis_colorbar_title=etiqueta_valor,
    )

    if salida_html is not None:
        salida_html.parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(salida_html, include_plotlyjs="cdn")

    fig.show()
    return fig


if __name__ == "__main__":
    logger.info(f"Origen seleccionado: {ETIQUETA_ORIGEN.get(ORIGEN, None)}")

    logger.info("Cargando datos GADM...")
    geojson_esp = cargar_geojson_espana(BASE / "gadm41_ESP_1.json")
    logger.info("Preprando datos para el mapa...")
    datos = preparar_datos_viajeros(BASE / "consulta_workbench.csv", origen=ORIGEN)

    logger.info("Creando mapa...")
    output = BASE_OUTPUT / f"mapa_{ETIQUETA_ORIGEN[ORIGEN]}.html"
    crear_mapa_coropletico(
        df=datos,
        geojson=geojson_esp.__geo_interface__,
        columna_valor="total_viajeros",
        etiqueta_valor=f"Viajeros ({ETIQUETA_ORIGEN[ORIGEN]})",
        titulo=f"Evolución de viajeros {ETIQUETA_ORIGEN[ORIGEN]} por comunidad autónoma",
        salida_html=output,
    )
    logger.info(f"Mapa creado en: {output}")
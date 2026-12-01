"""
Nota Ismael (01-12-2026):
    Este script ha sido actualizado en "mapa_coropletico_w.py"
    El nuevo script cambia la creación de visualizaciones (.png)
    a visualizaciones interactivas (.html) para facilitar la
    extracción de datos desde la misma.
    He decidido no borrar este script ya que aunque su objetivo
    es el mismo (generar visualizaciones), lo consigue con un
    resultado distinto, que podría ser útil en un futuro.
"""
from pathlib import Path
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from shapely.affinity import translate

BASE = Path(__file__).resolve().parent

ANIOS = [2016, 2025]
ORIGEN = 1      # None = total, 1 = nacionales, 2 = extranjeros
CMAP = "YlOrRd"

ETIQUETA_ORIGEN = {None: "total", 1: "nacionales", 2: "extranjeros"}

# ccaa_key (CSV) -> código ISO. Ceuta y Melilla se agrupan porque GADM las trae juntas
ccaa_iso = {
    1: "ES-AN", 2: "ES-AR", 3: "ES-AS", 4: "ES-IB", 5: "ES-CN",
    6: "ES-CB", 7: "ES-CL", 8: "ES-CM", 9: "ES-CT", 10: "ES-VC",
    11: "ES-EX", 12: "ES-GA", 13: "ES-MD", 14: "ES-MC", 15: "ES-NC",
    16: "ES-PV", 17: "ES-RI", 18: "ES-CEML", 19: "ES-CEML",
}

# NAME_1 (GADM) -> código ISO
gadm_iso = {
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

# --- Geometrías (se preparan una sola vez) ---
g = gpd.read_file(BASE / "gadm41_ESP_1.json")  
g["codigo_iso"] = g["NAME_1"].map(gadm_iso)
print("Sin asignar:", g[g["codigo_iso"].isna()]["NAME_1"].tolist())  
g = g[["codigo_iso", "geometry"]]

# Canarias en un recuadro cerca de la península
es_can = g["codigo_iso"] == "ES-CN"
g.loc[es_can, "geometry"] = g.loc[es_can, "geometry"].apply(
    lambda geom: translate(geom, xoff=6.5, yoff=5.5)
)

# --- Datos ---
df = pd.read_csv(BASE / "consulta_workbench.csv")      
df["codigo_iso"] = df["ccaa_key"].map(ccaa_iso)
print("Claves sin ISO:", df[df["codigo_iso"].isna()]["ccaa_key"].unique().tolist()) 

if ORIGEN is not None:
    df = df[df["origen_key"] == ORIGEN]

def mapa_anio(anio):
    d = df[df["anio"] == anio]
    d = d.groupby("codigo_iso", as_index=False)["total_viajeros"].sum()
    m = g.merge(d, on="codigo_iso", how="left")
    print(anio, "- sin dato:", m[m["total_viajeros"].isna()]["codigo_iso"].tolist())
    return m

mapas = {a: mapa_anio(a) for a in ANIOS}

# --- Escala común ---
vmin = min(m["total_viajeros"].min() for m in mapas.values())
vmax = max(m["total_viajeros"].max() for m in mapas.values())
norm = Normalize(vmin=vmin, vmax=vmax)

# --- Subplots ---
fig, axes = plt.subplots(1, len(ANIOS), figsize=(14, 6))

for ax, anio in zip(axes, ANIOS):
    mapas[anio].plot(
        column="total_viajeros", cmap=CMAP, norm=norm, ax=ax,
        edgecolor="black", linewidth=0.5,
        missing_kwds={"color": "lightgrey"},
    )
    ax.set_title(str(anio))
    ax.axis("off")

sm = ScalarMappable(norm=norm, cmap=CMAP)
cbar = fig.colorbar(sm, ax=axes, shrink=0.6, location="bottom", pad=0.05)
cbar.set_label(f"Viajeros ({ETIQUETA_ORIGEN[ORIGEN]})")

fig.suptitle(f"Viajeros {ETIQUETA_ORIGEN[ORIGEN]} por comunidad autónoma", fontsize=14)
plt.show()
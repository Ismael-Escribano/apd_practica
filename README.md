# Turismo en España por Comunidad Autónoma: almacén de datos y ETL

Proyecto de la asignatura **Adquisición y preparación de datos**
Grado en Ingeniería en Inteligencia Artificial · Escuela Politécnica Superior · Universidad de Alicante · Curso 2026-27

**Autores:** 
- _José Francisco Hurtado_ | jfhv1@alu.ua.es
- _Sergio Azorín_ | saj13@alu.ua.es
- _Pablo Serna_ | pss81@alu.ua.es
- _Ismael Escribano_ | ieo9@alu.ua.es

**Fecha de entrega:** 11 de diciembre de 2026

---

## Índice

1. [Resumen](#1-resumen)
2. [Apartado 1: Temática, problema y objetivos](#2-apartado-1-temática-problema-y-objetivos)
3. [Apartado 2: Análisis y selección de datos](#3-apartado-2-análisis-y-selección-de-datos)
4. [Apartado 3: Diseño del almacén de datos](#4-apartado-3-diseño-del-almacén-de-datos)
5. [Apartado 4: Extracción, limpieza y carga (Pentaho)](#5-apartado-4-extracción-limpieza-y-carga-pentaho)
6. [Apartado 5: Transformación y enriquecimiento semántico de datos](#6-apartado-5-transformación-y-enriquecimiento-semántico-de-datos)
7. [Apartado 6: Visualizaciones](#7-apartado-6-visualizaciones)
8. [Estructura del repositorio](#8-estructura-del-repositorio)
9. [Cómo reproducir el trabajo](#9-cómo-reproducir-el-trabajo)
10. [Estado del proyecto](#10-estado-del-proyecto)
11. [Fuentes y referencias](#11-fuentes-y-referencias)
12. [Licencia](#12-licencia)

---

## 1. Resumen 
[Volver al Índice](#índice)

El proyecto integra estadísticas oficiales de ocupación turística de España (hoteles, apartamentos turísticos, campings y turismo rural), desagregadas por **Comunidad Autónoma (CCAA)** y mes, en un **almacén de datos MySQL**. Los datos se extraen, limpian, transforman y cargan con **Pentaho Data Integration (PDI)** y se enriquecen con **Wikidata** (identificadores, coordenadas y patrimonio cultural) y con los límites administrativos oficiales del **CNIG/IGN**.

El objetivo final es poder comparar la demanda turística entre territorios, relacionarla con la población y con el patrimonio cultural reconocido, publicar los datos como tripletas **schema.org** y visualizarlos en mapas y gráficas.

---

## 2. Apartado 1: Temática, problema y objetivos
[Volver al Índice](#índice)

### Temática
**Turismo**: demanda y oferta turística en España, analizada de forma comparativa entre Comunidades Autónomas.

### Problema
No existe una visión integrada, actualizada y comparable de cómo se distribuye la demanda turística entre las CCAA, ni de cómo esa distribución se relaciona con el tipo de alojamiento, el perfil del turista (procedencia) y la riqueza patrimonial de cada territorio. Esto dificulta la planificación turística, tanto pública como privada.

### Preguntas de investigación
1. ¿Cómo se distribuye y evoluciona la demanda turística (viajeros, pernoctaciones y estancia media) entre las CCAA y según el tipo de alojamiento (hotel, apartamento, camping, turismo rural) durante 2016-2025?
2. ¿Qué peso tienen los viajeros residentes en el extranjero frente a los residentes en España en cada CCAA, y ha cambiado entre 2016 y 2025?
3. ¿Las CCAA con más patrimonio cultural reconocido concentran también más demanda turística?

### Lienzo del problema (4W)

| | |
|---|---|
| **Who** | Administraciones turísticas (Ministerio de Industria, Comercio y Turismo y consejerías autonómicas), sector empresarial (hoteles, apartamentos, campings, turismo rural), investigadores y analistas, turistas y ciudadanía |
| **What** | No existe una herramienta abierta y unificada que permita comparar la evolución de la demanda turística entre CCAA y tipos de alojamiento, ni relacionarla con la oferta cultural de cada territorio |
| **Where** | España, por Comunidad Autónoma (17 CCAA + Ceuta y Melilla), con un horizonte de aproximadamente los últimos 10 años, según la cobertura real de los datos |
| **Why** | Facilitar la planificación turística y la asignación de recursos (infraestructuras, promoción, desestacionalización); ayudar al sector privado a detectar oportunidades por región y tipo de alojamiento; dar transparencia al fenómeno turístico |

### Objetivos
1. Integrar y homogeneizar en un almacén de datos las principales estadísticas oficiales de ocupación turística (EOH, EOAP, EOAC, EOTR), por CCAA y periodo.
2. Enriquecer los datos con información semántica y geográfica externa (Wikidata, CNIG).
3. Representar los datos con el vocabulario schema.org para facilitar su reutilización.
4. Generar visualizaciones que respondan a las preguntas de investigación.

### Casos de uso
1. Un técnico de una consejería de turismo consulta la evolución de pernoctaciones de su CCAA por tipo de alojamiento para justificar una campaña de promoción fuera de temporada alta.
2. Una empresa hotelera analiza en qué CCAA ha crecido más la demanda de apartamentos o turismo rural para valorar una expansión.
3. Un ciudadano o periodista de datos compara, en un mapa interactivo, qué comunidades reciben más turismo en relación con su patrimonio cultural.
4. Un tercero reutiliza las tripletas schema.org publicadas en otro proyecto de datos abiertos.

### Métricas clave
- Nº de pernoctaciones y viajeros (totales y por tipo de alojamiento), por CCAA y periodo.
- Estancia media (días) por CCAA.
- Grado de ocupación (%) por CCAA y tipo de alojamiento.
- % de viajeros residentes en España frente a residentes en el extranjero, por CCAA.
- Nº de Bienes de Interés Cultural (BIC) por CCAA, como indicador de oferta cultural.
- Pernoctaciones por habitante (con la población de referencia de cada CCAA).
- % de registros sin valores perdidos tras la limpieza (métrica de calidad del ETL).

---

## 3. Apartado 2: Análisis y selección de datos
[Volver al Índice](#índice)

### Necesidades de datos

| Necesidad | Tipo | Formato |
|---|---|---|
| Viajeros, pernoctaciones y estancia media (P1) | Cuantitativo, serie temporal mensual | CSV / JSON |
| Procedencia del viajero: residente en España o en el extranjero (P2) | Categórico | CSV / JSON |
| Tipo de alojamiento (P1) | Categórico (determinado por la encuesta de origen) | CSV / JSON |
| Patrimonio cultural por CCAA (P3) | Conteo de entidades enlazadas | SPARQL → JSON/CSV |
| Población por CCAA (normalización por habitante) | Cuantitativo (valor de referencia más reciente) | CSV |
| Geometría de las CCAA (mapa) | Geoespacial | Shapefile / GeoJSON |

### Requisitos de calidad
- **Oficialidad:** fuente institucional y citable.
- **Granularidad:** CCAA × mes.
- **Cobertura temporal:** al menos 10 años.
- **Homogeneidad:** códigos y nombres de CCAA conciliables entre fuentes (se resuelve en el ETL).
- **Licencia abierta** y reutilizable.
- **Trazabilidad:** identificador de tabla y fecha de descarga documentados.

**Datos ficticios:** no se utilizan. Todos los datos proceden de fuentes reales.

### Fuentes analizadas

| Fuente | Decisión | Motivo |
|---|---|---|
| TData (portal de turismo de la UA) | Descartada | Servidor no disponible durante un periodo prolongado, riesgo para la entrega |
| Portales de datos abiertos regionales (GVA, Ayuntamiento de Alicante) | Descartadas | Cobertura regional, no comparable entre todas las CCAA |
| **INE** | **Elegida** | Oficial, estable, CCAA homogéneas, descarga CSV y API |
| **Wikidata** | **Elegida** | Enriquecimiento semántico y geográfico (requisito del apartado 5) |
| **CNIG / IGN** | **Elegida** | Límites administrativos oficiales para el mapa |

> El enfoque inicial se centraba en Alicante. Se amplió a todas las CCAA para trabajar con fuentes oficiales, estables y comparables.

### Datasets seleccionados

| ID | Dataset | Pregunta | Enlace |
|---|---|---|---|
| D1 | Encuesta de Ocupación Hotelera (EOH): viajeros y pernoctaciones por CCAA y provincias · API 67190 | P1, P2 | [INE t=67190](https://www.ine.es/jaxiT3/Tabla.htm?t=67190) · [catálogo datos.gob.es](https://datos.gob.es/es/catalogo/ea0042823-viajeros-y-pernoctaciones-por-comunidades-autonomas-y-provincias-eoh-identificador-api-67190) |
| D2 | Encuesta de Ocupación en Apartamentos Turísticos (EOAP): viajeros y pernoctaciones por CCAA · API 67191 | P1, P2 | [INE t=67191](https://www.ine.es/jaxiT3/Tabla.htm?t=67191) · [catálogo](https://datos.gob.es/gl/catalogo/ea0042823-viajeros-y-pernoctaciones-por-comunidades-autonomas-eoap-identificador-api-67191) |
| D3 | Encuesta de Ocupación en Campings (EOAC): viajeros y pernoctaciones por CCAA · API 67192 | P1, P2 | [INE t=67192](https://www.ine.es/jaxiT3/Tabla.htm?t=67192) · [catálogo](https://datos.gob.es/gl/catalogo/ea0042823-viajeros-y-pernoctaciones-por-comunidades-autonomas-eoac-identificador-api-67192) |
| D4 | Encuesta de Ocupación en Alojamientos de Turismo Rural (EOTR): viajeros y pernoctaciones por CCAA · API 67193 | P1, P2 | [INE t=67193](https://www.ine.es/jaxiT3/Tabla.htm?t=67193) · [catálogo](https://datos.gob.es/es/catalogo/ea0042823-viajeros-y-pernoctaciones-por-comunidades-y-ciudades-autonomas-eotr-identificador-api-67193) |
| D5 | Estadística Continua de Población (ECP): población residente por fecha, sexo, nacionalidad y lugar de nacimiento, CCAA y ciudades autónomas · API 56944 (alternativa: API 59238, por fecha, sexo y edad) | per cápita | [Catálogo datos.gob.es](https://datos.gob.es/en/catalogo/ea0042823-poblacion-residente-por-fecha-sexo-nacionalidad-agrupacion-de-paises-y-lugar-de-nacimiento-agrupacion-de-paises-ecp-identificador-api-56944) · [Metadatos de la operación](https://ine.es/dynt3/metadatos/es/RespuestaDatos.html?oe=30282) |
| D6 | Límites administrativos de las CCAA (CNIG/IGN) | mapa | [Centro de Descargas CNIG](https://centrodedescargas.cnig.es/CentroDescargas/index.jsp) · [WFS INSPIRE](https://www.ign.es/wfs-inspire/unidades-administrativas?request=GetCapabilities&service=WFS) |
| D7 | CCAA y Bienes de Interés Cultural en Wikidata | P3 | [Wikidata Query Service](https://query.wikidata.org/) · [endpoint SPARQL](https://query.wikidata.org/sparql) |

Punto de entrada a todas las estadísticas de turismo del INE: [INEbase, Hostelería y turismo](https://www.ine.es/dyngs/INEbase/es/categoria.htm?c=Estadistica_P&cid=1254735576863).

### Cómo obtener los datos

Los ficheros descargados se guardan en `data/raw/`. Las descargas automáticas (INE y Wikidata) se hacen con un único script y dejan un registro con URL, fecha, tamaño y huella SHA-256 en `data/raw/_descargas.log.csv`:

```bash
python scripts/descargar_fuentes.py              # ocupación y población (INE) + Wikidata
python scripts/descargar_fuentes.py --solo ine   # también: poblacion, ccaa, bic
python scripts/descargar_fuentes.py --dry-run    # solo muestra las URL y consultas
```

El script no repite lo que ya está descargado (`--forzar` para repetirlo). Wikidata limita las peticiones, así que la consulta de patrimonio se hace por lotes con una pausa de un minuto entre ellos y, si se interrumpe, al volver a ejecutarla continúa donde lo dejó.

**INE (D1 a D4).** Cada tabla se descarga por su identificador de API. Formato: CSV separado por `;`, decimales con coma, UTF-8 (con BOM al inicio) y una fila por valor.

| Acceso | Patrón |
|---|---|
| CSV (API de INEbase) | `https://ine.es/wstempus/csv_sc/es/DATOS_TABLA/{ID}` |
| CSV (descarga de la tabla) | `https://www.ine.es/jaxiT3/files/t/csv_bdsc/{ID}.csv` |
| JSON | `https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/{ID}` |
| Vista web | `https://www.ine.es/jaxiT3/Tabla.htm?t={ID}` o, para tablas del sistema anterior, `https://www.ine.es/jaxi/Tabla.htm?tpx={ID}` |

**INE, población (D5).** La tabla 56944 se descarga con el script (`--solo poblacion`) y se guarda comprimida en `.zip` (unos 82 MB sin comprimir). Columnas: `Sexo; Comunidades y ciudades autónomas; Nacionalidad; País de Nacimiento; Periodo; Total`. Los periodos son trimestrales y están escritos en texto (`1 de enero de 2025`, `1 de octubre de 2024`). La población total de cada territorio es la fila con Sexo, Nacionalidad y País de Nacimiento iguales a "Total"; de ellas se conserva la de **1 de enero más reciente** como población de referencia. En Pentaho, *Text file input* lee el fichero comprimido (pestaña *Content*, desplegable *Compression*). Para descomprimirlo a mano: `unzip data/raw/ine_56944_*.zip -d data/raw/`. Alternativa manual: la tabla 59238 (por sexo y edad) desde la vista web (`https://www.ine.es/jaxiT3/Tabla.htm?t=59238`), seleccionando todas las CCAA, sexo **Total**, edad **Todas las edades** y los periodos de 1 de enero, en formato **CSV separado por ;**.

**CNIG (D6).** En el [Centro de Descargas](https://centrodedescargas.cnig.es/CentroDescargas/index.jsp), producto *Límites municipales, provinciales y autonómicos*, se descarga **Límites y Unidades Administrativas Actuales (Shapefile)**, que contiene la Base de Datos de Divisiones Administrativas de España. Del zip solo se usan las dos capas de recintos autonómicos, que se copian a `data/raw/cnig/`:

| Carpeta del zip | Cobertura | Sistema |
|---|---|---|
| `SHP_ETRS89/recintos_autonomicas_inspire_peninbal_etrs89` | Península, Baleares, Ceuta y Melilla | ETRS89, coordenadas geográficas |
| `SHP_WGS84/recintos_autonomicas_inspire_canarias_wgs84` | Canarias | REGCAN95 (compatible con WGS84), coordenadas geográficas |

Atributos relevantes: `NAMEUNIT` (nombre), `NATCODE` (código nacional), `CODNUT1`-`CODNUT3` (regiones NUTS) y `NATLEVNAME`. Ambas capas están en longitud/latitud compatibles con WGS84, por lo que no se reproyectan. El zip original (unos 157 MB) no se incluye en el repositorio por superar el límite de GitHub. El script `scripts/preparar_geometrias.py` (requiere `pip install pyshp shapely`) une las dos capas, asigna a cada CCAA su código INE, simplifica la geometría y genera `data/clean/ccaa.geojson`, que usan el ETL y las visualizaciones. El shapefile incluye un recinto adicional (*Territorios no asociados a ninguna autonomía*) que el script descarta; el GeoJSON resultante tiene 19 entidades y pesa 1,1 MB.

**Wikidata (D7).** Las dos consultas siguientes se ejecutan en el [Wikidata Query Service](https://query.wikidata.org/) (botón *Download → CSV file* sobre los resultados) o con el script. Se identifican las CCAA por su código ISO 3166-2, de modo que incluyen también Ceuta y Melilla.

```sparql
# CCAA con QID, código ISO y coordenadas (19 filas)
SELECT ?ccaa ?ccaaLabel ?iso ?coord WHERE {
  VALUES ?iso { "ES-AN" "ES-AR" "ES-AS" "ES-IB" "ES-CN" "ES-CB" "ES-CL" "ES-CM" "ES-CT" "ES-VC"
                "ES-EX" "ES-GA" "ES-MD" "ES-MC" "ES-NC" "ES-PV" "ES-RI" "ES-CE" "ES-ML" }
  ?ccaa wdt:P300 ?iso ;
        wdt:P17 wd:Q29 .
  OPTIONAL { ?ccaa wdt:P625 ?coord . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "es,en". }
}
ORDER BY ?iso
```

```sparql
# Nº de Bienes de Interés Cultural por CCAA (se ejecuta por lotes de pocas CCAA para evitar el tiempo máximo de consulta)
SELECT ?iso ?ccaaLabel (COUNT(DISTINCT ?bien) AS ?n_bic) WHERE {
  VALUES ?iso { "ES-AN" "ES-AR" "ES-AS" "ES-IB" }
  ?ccaa wdt:P300 ?iso ;
        wdt:P17 wd:Q29 .
  ?bien wdt:P808 ?codigo_bic ;
        wdt:P131/wdt:P131?/wdt:P131?/wdt:P131? ?ccaa .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "es,en". }
}
GROUP BY ?iso ?ccaaLabel
ORDER BY ?iso
```

**Qué contienen los ficheros de Wikidata.**
- `wikidata_ccaa.csv` (19 filas) es la ficha de identidad de cada territorio: URI de Wikidata, etiqueta, código ISO y coordenadas de un punto representativo. Enriquece `dim_ccaa` y permite enlazar cada CCAA con `owl:sameAs` en el apartado 5.
- `wikidata_bic_por_ccaa.csv` (19 filas) es un recuento agregado: nº de elementos de Wikidata con código BIC en cada CCAA (12.967 en total). Es un indicador, no el listado de bienes, y depende de la cobertura de Wikidata en cada región; por eso se interpreta como indicador relativo entre territorios y no como registro oficial. No se ha encontrado una fuente nacional abierta y homogénea del registro de BIC por CCAA; los portales autonómicos publican cada uno su propio formato.

Las coordenadas llegan en formato WKT, `Point(longitud latitud)`, y se separan en el ETL. Alternativa para el patrimonio: OpenStreetMap con la etiqueta [`ref:bic`](https://wiki.openstreetmap.org/wiki/Key:ref:bic) mediante [Overpass Turbo](https://overpass-turbo.eu/).

**Tabla de códigos de CCAA.** `data/raw/ccaa_codigos.csv` contiene el código INE, el código ISO, el nombre oficial y el nombre tal y como lo escribe el INE en sus tablas (por ejemplo `Madrid, Comunidad de`). Es la tabla de conciliación entre fuentes que usa el ETL.

CCAA con su código INE y su código ISO 3166-2:

| INE | CCAA | ISO | INE | CCAA | ISO |
|---|---|---|---|---|---|
| 01 | Andalucía | ES-AN | 11 | Extremadura | ES-EX |
| 02 | Aragón | ES-AR | 12 | Galicia | ES-GA |
| 03 | Principado de Asturias | ES-AS | 13 | Comunidad de Madrid | ES-MD |
| 04 | Illes Balears | ES-IB | 14 | Región de Murcia | ES-MC |
| 05 | Canarias | ES-CN | 15 | Comunidad Foral de Navarra | ES-NC |
| 06 | Cantabria | ES-CB | 16 | País Vasco | ES-PV |
| 07 | Castilla y León | ES-CL | 17 | La Rioja | ES-RI |
| 08 | Castilla-La Mancha | ES-CM | 18 | Ceuta | ES-CE |
| 09 | Cataluña | ES-CT | 19 | Melilla | ES-ML |
| 10 | Comunitat Valenciana | ES-VC | | | |

### Inventario de datos descargados (`data/raw/` y `data/clean/`)

| Fichero | Contenido | Tamaño |
|---|---|---|
| `ine_67190_eoh_…csv` | EOH: 70 territorios (nacional, 19 CCAA y 50 provincias) × 2 conceptos × 3 tipos de residencia × 333 meses (1999M01–2026M09) | 139.860 filas, 13 MB |
| `ine_67191_eoap_…csv` | EOAP: apartamentos turísticos, misma estructura sin provincias (hasta 2026M08) | 38.400 filas, 3 MB |
| `ine_67192_eoac_…csv`, `ine_67193_eotr_…csv` | EOAC (campings) y EOTR (turismo rural), misma estructura | 3 MB cada uno |
| `ine_56944_ecp_…zip` | Población residente por CCAA, sexo, nacionalidad y país de nacimiento, trimestral | 82 MB sin comprimir |
| `wikidata_ccaa.csv` | Identidad y coordenadas de las 19 CCAA | 19 filas |
| `wikidata_bic_por_ccaa.csv` | Nº de BIC en Wikidata por CCAA | 19 filas |
| `ccaa_codigos.csv` | Códigos INE e ISO y nombre de cada CCAA tal y como lo escribe el INE | 19 filas |
| `cnig/…recintos_autonomicas…` | Shapefiles de CCAA (Península y Baleares, Ceuta y Melilla; Canarias) | pocos MB |
| `data/clean/ccaa.geojson` | Geometría de las 19 CCAA, simplificada | 1,1 MB |

---

## 4. Apartado 3: Diseño del almacén de datos
[Volver al Índice](#índice)

Modelo en **estrella**: una única tabla de hechos (`fact_ocupacion`) que contiene solo claves ajenas y medidas numéricas, rodeada de seis dimensiones con los atributos descriptivos y categóricos.

### Diseño conceptual
- **Hecho:** ocupación turística, observada cada mes para un territorio, un tipo de alojamiento y un origen del viajero.
- **Medidas:** viajeros, pernoctaciones y estancia media.
- **Dimensiones:** Tiempo, Territorio (CCAA), Tipo de alojamiento, Origen del viajero, Nivel de estancia y Calidad del dato.
- **Contexto del territorio:** la población y el patrimonio cultural describen a cada CCAA y forman parte de la dimensión Territorio.

Diagrama editable: [`docs/diseno_conceptual.drawio`](docs/diseno_conceptual.drawio) (draw.io). Exportado como `.drawio.svg` y `.drawio.png`.

![Diseño conceptual](docs/diseno_conceptual.drawio.svg)

### Diseño lógico

Diagrama editable: [`docs/diseno_logico.drawio`](docs/diseno_logico.drawio) (draw.io; exportado como `.drawio.svg` y `.drawio.png`). Muestra las siete tablas con sus tipos, claves primarias (PK), ajenas (FK) y únicas (UK), las medidas resaltadas y el grano.

![Diseño lógico](docs/diseno_logico.drawio.svg)

| Tabla | Grano | Contenido |
|---|---|---|
| `fact_ocupacion` | mes × CCAA × tipo de alojamiento × origen | Claves ajenas a las seis dimensiones y tres medidas: `viajeros`, `pernoctaciones` y `estancia_media` (derivada) |
| `dim_tiempo` | mes | Año, mes, trimestre y temporada |
| `dim_ccaa` | CCAA (19 filas) | Códigos INE e ISO, QID de Wikidata, coordenadas, población de referencia y su categoría, nº de BIC y su categoría |
| `dim_tipo_alojamiento` | tipo | Hotel, Apartamento, Camping, Turismo rural (con su encuesta INE y grupo hotelero/extrahotelero) |
| `dim_origen` | origen | Residentes en España y Residentes en el extranjero |
| `dim_nivel_estancia` | nivel | Corta, Media, Larga y Sin dato, con sus rangos en días |
| `dim_calidad_dato` | combinación de marcas | Dato original, Dato imputado, Valor atípico, Imputado y atípico |

### Las dimensiones «nivel de estancia» y «calidad del dato»

Estas dos dimensiones no vienen del INE: las crea el ETL para describir cada fila de la tabla de hechos. Es posible que causen confusión, así que conviene explicarlas detenidamente:

| | Nivel de estancia | Calidad del dato |
|---|---|---|
| Pregunta que responde | ¿Cómo de larga es la estancia media de esa fila? | ¿Cómo se ha obtenido ese valor? |
| Se calcula a partir de | `estancia_media` (pernoctaciones / viajeros) | Lo que hizo el ETL con el dato: nada, rellenarlo o marcarlo como raro |
| Valores | Corta, Media, Larga, Sin dato | Dato original, Dato imputado, Valor atípico, Imputado y atípico |
| Para qué sirve | Agrupar y comparar (por ejemplo, ¿dónde predominan las estancias cortas?) | Saber qué cifras son originales y poder excluir las que no lo son |

**Nivel de estancia (`dim_nivel_estancia`).** Convierte la estancia media, que es un número, en una etiqueta. Los límites iniciales son: **Corta** (menos de 2 días), **Media** (de 2 a 4) y **Larga** (más de 4). Si la fila no tiene estancia media (por ejemplo, porque no hay viajeros), recibe **Sin dato**, que es el valor por defecto de la clave. Ejemplo: una fila con 1.000 viajeros y 2.500 pernoctaciones tiene una estancia media de 2,5 días, así que su nivel es *Media*. Los límites se guardan una sola vez en la dimensión (`min_dias`, `max_dias`) y se ajustarán cuando se vea la distribución real.

**Calidad del dato (`dim_calidad_dato`).** Registra qué tratamiento ha recibido el valor durante la limpieza. Los valores imputados o atípicos nunca se borran: se marcan. La única depuración que elimina filas es T40, y solo para registros imposibles (véase 5.7).

| Valor | Cuándo se asigna |
|---|---|
| Dato original | El valor es el que publicó el INE, sin cambios |
| Dato imputado | Faltaba y lo ha calculado el ETL: o bien por diferencia (total − el otro componente), o bien como la media de los meses vecinos |
| Valor atípico | Es el que publicó el INE, pero se aleja mucho de lo normal: más de 3 desviaciones respecto a la media de esa CCAA, tipo de alojamiento y origen, o una estancia media superior a 30 días (véase 5.7). No es un error: por ejemplo, los meses de 2020 y 2021 por la pandemia son datos reales |
| Imputado y atípico | Cumple las dos condiciones a la vez |

Hay cuatro filas porque las dos marcas (imputado, atípico) se pueden combinar, y así la tabla de hechos guarda una sola clave en lugar de dos columnas de «sí/no». Para analizar solo con datos originales basta con filtrar por esta dimensión:

```sql
-- Pernoctaciones por año y CCAA sin contar valores imputados
SELECT t.anio, c.nombre AS ccaa, SUM(f.pernoctaciones) AS pernoctaciones
FROM fact_ocupacion f
JOIN dim_tiempo t       ON t.tiempo_key   = f.tiempo_key
JOIN dim_ccaa c         ON c.ccaa_key     = f.ccaa_key
JOIN dim_calidad_dato q ON q.calidad_key  = f.calidad_key
WHERE q.dato_imputado = 0
GROUP BY t.anio, c.nombre;
```

Ambas se asignan en el ETL antes de cargar la fila (`nivel_key` con *Number range* y `calidad_key` según el control, la imputación y la detección de atípicos), por lo que no cambian después.

### Diseño físico
Script de creación: [`sql/01_crear_almacen_turismo.sql`](sql/01_crear_almacen_turismo.sql). Modelo de MySQL Workbench (obtenido por ingeniería inversa del esquema creado): [`docs/almacen_turismo.mwb`](docs/almacen_turismo.mwb). Diagrama EER exportado: `docs/almacen_turismo_fisico_completo.png` (también en `.svg` y `.pdf`).

![Diseño físico (MySQL Workbench)](docs/almacen_turismo_fisico_completo.png)

El diseño conceptual y el lógico muestran solo el esquema en estrella (hechos y dimensiones); las vistas son consultas guardadas sobre ese esquema y solo aparecen en el diseño físico.

**Verificación de la implementación** (MySQL 8, MySQL Workbench):
- El script se ejecuta completo sin errores y crea 7 tablas (`fact_ocupacion` y 6 dimensiones) y 2 vistas. Solo emite avisos informativos: la base de datos no existía antes del `DROP` y la anchura de entero de `TINYINT(1)` está obsoleta en MySQL 8.
- Las dimensiones pequeñas quedan cargadas: 4 tipos de alojamiento, 2 orígenes, 4 niveles de estancia y 4 marcas de calidad.
- `SHOW CREATE TABLE fact_ocupacion` confirma la clave primaria de seis columnas, el `UNIQUE` del grano (cuatro columnas) y las seis claves ajenas.

- Motor InnoDB, codificación `utf8mb4`.
- Clave primaria de la tabla de hechos compuesta por las seis claves de dimensión (cada dimensión conectada aporta una PK/FK, como en la convención de clase), más una restricción `UNIQUE` sobre las cuatro claves que definen el grano (mes, CCAA, tipo y origen). `nivel_key` y `calidad_key` dependen de esas cuatro, así que el `UNIQUE` impide que un mismo grano se cargue dos veces con distinta categoría.
- Claves naturales únicas (`codigo_ine`, `codigo`, `anio + mes`) para que el ETL pueda localizar las claves de cada dimensión.
- Las dimensiones pequeñas (tipo de alojamiento, origen, nivel de estancia y calidad del dato) se cargan en el propio script; `dim_tiempo` y `dim_ccaa` se cargan desde Pentaho.
- Miembro "Sin dato" en `dim_nivel_estancia` (clave 4, valor por defecto) para que la tabla de hechos no tenga claves nulas.
- Vista `v_ocupacion_total`: viajeros y pernoctaciones totales por mes, CCAA y tipo (suma de residentes en España y en el extranjero).
- Vista `v_ocupacion_anual_ccaa`: pernoctaciones por habitante y año.

### Justificación del diseño: por qué una única tabla de hechos

**Idea en una frase.** Solo hay una cosa que se mide todos los meses (la ocupación de los alojamientos), así que hay una sola tabla de hechos. Todo lo demás describe esa medición (cuándo, dónde, qué tipo de alojamiento, de qué origen) y va en tablas de dimensiones.

| Término | Qué significa aquí |
|---|---|
| Tabla de hechos | Guarda las mediciones: una fila por cada observación mensual (`fact_ocupacion`) |
| Dimensión | Tabla que describe el contexto de una medición: cuándo, dónde, qué tipo, de quién |
| Medida | Número que se mide y que cambia cada mes (viajeros, pernoctaciones) |
| Atributo | Dato descriptivo de una dimensión (el nombre de una CCAA, su población, etc.) |
| Grano | Lo que representa exactamente cada fila de la tabla de hechos. Aquí: un mes, una CCAA, un tipo de alojamiento y un origen del viajero |

**1. Cómo decidimos qué es una medida y qué es un atributo.** Es una medida lo que el INE vuelve a medir cada mes y cambia de un mes a otro. Lo que describe a un territorio o es una etiqueta es un atributo y va en una dimensión.

| Dato | ¿Se mide cada mes? | Dónde va |
|---|---|---|
| Viajeros, pernoctaciones, estancia media | Sí: el INE publica un valor nuevo cada mes | Medidas de `fact_ocupacion` |
| Población de la CCAA | No: usamos una sola cifra por CCAA (la del 1 de enero más reciente) | Atributo de `dim_ccaa` |
| Nº de BIC (bienes culturales) | No: es un recuento que sacamos una sola vez de Wikidata | Atributo de `dim_ccaa` |
| Tipo de alojamiento, origen, temporada, nivel de estancia, calidad del dato | No: son etiquetas | Dimensiones |

**2. Por qué la población y el patrimonio no son hechos.** Hay un valor de ocupación por cada mes, CCAA, tipo y origen, pero solo una población y un recuento de BIC por CCAA. Si los pusiéramos en la tabla de hechos, el mismo número se repetiría en cada fila mensual y, al sumar, saldrían resultados sin sentido. Ejemplo: un territorio con 8 millones de habitantes tiene 96 filas al año (12 meses × 4 tipos × 2 orígenes); al sumar un año completo, su población saldría como 768 millones. Como atributos de `dim_ccaa`, cada dato aparece una sola vez.

**3. Las tres preguntas se responden de forma directa.** Cada consulta usa la tabla de hechos y une (`JOIN`) las dimensiones que necesita, sin combinar varias tablas de hechos:

```sql
-- P1: pernoctaciones por año, CCAA y tipo de alojamiento
SELECT t.anio, c.nombre AS ccaa, a.nombre AS tipo, SUM(f.pernoctaciones) AS pernoctaciones
FROM fact_ocupacion f
JOIN dim_tiempo t ON t.tiempo_key = f.tiempo_key
JOIN dim_ccaa c ON c.ccaa_key = f.ccaa_key
JOIN dim_tipo_alojamiento a ON a.tipo_key = f.tipo_key
GROUP BY t.anio, c.nombre, a.nombre;

-- P2: % de pernoctaciones de residentes en el extranjero
SELECT t.anio, c.nombre AS ccaa,
       ROUND(100 * SUM(CASE WHEN o.codigo = 'EXT' THEN f.pernoctaciones END) / SUM(f.pernoctaciones), 1) AS pct_extranjero
FROM fact_ocupacion f
JOIN dim_tiempo t ON t.tiempo_key = f.tiempo_key
JOIN dim_ccaa c ON c.ccaa_key = f.ccaa_key
JOIN dim_origen o ON o.origen_key = f.origen_key
WHERE o.codigo IN ('ESP', 'EXT')
GROUP BY t.anio, c.nombre;

-- P3: patrimonio frente a demanda
SELECT c.nombre, c.n_bic, c.nivel_patrimonio, SUM(v.pernoctaciones) AS pernoctaciones
FROM v_ocupacion_total v
JOIN dim_ccaa c ON c.ccaa_key = v.ccaa_key
GROUP BY c.nombre, c.n_bic, c.nivel_patrimonio;
```

**4. La carga (ETL) es más sencilla.** Hay una sola transformación de hechos, con parámetros, que se reutiliza para las cuatro encuestas. La población (82 MB en origen) y el patrimonio se reducen a 19 filas, una por CCAA, que se cargan en `dim_ccaa` en una única transformación.

**5. La tabla de hechos queda limpia.** Solo guarda claves y números. Las etiquetas que calcula el ETL (el nivel de estancia: corta, media o larga; y la marca de si un dato es original, imputado o atípico) van a dimensiones pequeñas.

**Alternativa descartada: añadir `fact_poblacion` y `fact_patrimonio`.** Tendría sentido si la población y el patrimonio se midieran con su propia frecuencia, pero aquí no es así: el patrimonio es un único recuento por CCAA y la población solo añadiría unas 500 filas. A cambio, habría más tablas, más transformaciones de carga y consultas más complicadas, porque habría que combinar varias tablas de hechos.

**Limitación asumida.** Para calcular las pernoctaciones por habitante usamos siempre la misma población, la más reciente, y no la de cada año. Ventaja: los territorios son comparables y el cambio de población no se mezcla con la evolución del turismo. Inconveniente: no es la población exacta de cada año. Si hiciera falta, se añadiría una tabla de hechos de población anual sin tocar el resto del modelo.

### Decisiones de diseño

- **Clave de tiempo `AAAAMM`** (por ejemplo, `202403` para marzo de 2024): es fácil de leer y se ordena sola.
- **Tipo de alojamiento como dimensión:** cada encuesta del INE trata un solo tipo (hoteles, apartamentos, campings o turismo rural), así que el ETL añade el tipo como una columna más.
- **Origen del viajero:** el INE da tres cifras de residencia: total, residentes en España y residentes en el extranjero. Guardamos solo las dos últimas, porque el total es su suma y guardarlo también haría que al sumar se contara todo dos veces. El total sirve para comprobar el ETL (total = España + extranjero) y para calcular por diferencia una cifra que falte.
- **Patrimonio (BIC):** `n_bic` cuenta los elementos de Wikidata con código BIC que están dentro de cada CCAA. Depende de lo completo que esté Wikidata, así que no coincide con el registro oficial. Sirve para comparar territorios entre sí, no como cifra exacta.
- **Clave primaria de la tabla de hechos:** incluye las seis claves de dimensión, como pide la convención de clase (toda clave ajena forma parte de la clave primaria). Lo que identifica de verdad cada fila son solo cuatro: mes, CCAA, tipo y origen. Por eso hay además una restricción `UNIQUE` sobre esas cuatro, que impide cargar dos veces el mismo mes, CCAA, tipo y origen. `nivel_key` y `calidad_key` se calculan a partir de la propia fila antes de cargarla y no cambian después.
- **Marcar en lugar de borrar:** los datos imputados (rellenados por el ETL) o atípicos (muy distintos de lo normal) no se eliminan, se marcan en dim_calidad_dato. Así se sabe qué valores son originales y cuáles no. Solo se eliminan, en T40 y dejando un CSV de descartes, los registros imposibles (por ejemplo, menos noches que viajeros).
- **Categorías a partir de números:** para facilitar el análisis, tres números se convierten en etiquetas. Los límites son iniciales y se ajustarán cuando veamos los datos reales.
  - `nivel_estancia`: Corta (menos de 2 días), Media (de 2 a 4) o Larga (más de 4).
  - `nivel_poblacion`: Muy grande (5 millones o más), Grande (de 2 a 5), Mediana (de 1 a 2) o Pequeña (menos de 1 millón).
  - `nivel_patrimonio`: Alto, Medio o Bajo. Se reparte las CCAA en tres grupos del mismo tamaño según su nº de BIC.
- **Temporada** (criterio inicial, se puede cambiar): Alta de junio a septiembre, Media de marzo a mayo y octubre, y Baja el resto.

### Uso de cada dimensión

| Dimensión | Por qué existe | Dónde se usa |
|---|---|---|
| `dim_tiempo` | Permite agrupar por año, trimestre y temporada | Consultas P1 y P2; evolución temporal; vista `v_ocupacion_anual_ccaa` |
| `dim_ccaa` | Describe el territorio: códigos, coordenadas, población y BIC | P1, P2 y P3; pernoctaciones por habitante; mapa (`codigo_ine` enlaza con `ccaa.geojson`) |
| `dim_tipo_alojamiento` | Hotel, apartamento, camping o turismo rural | P1 (demanda por tipo) |
| `dim_origen` | Residentes en España o en el extranjero | P2 (composición de la demanda) |
| `dim_nivel_estancia` | Convierte la estancia media en etiqueta (corta, media, larga) | Comparar dónde predominan las estancias cortas o largas (ejemplo más abajo) |
| `dim_calidad_dato` | Registra si el valor es original, imputado o atípico | Excluir imputados o atípicos de un análisis (`WHERE q.dato_imputado = 0`) |

Reparto actual de `calidad_key` en `fact_ocupacion` (18.238 filas): 17.973 datos originales, 99 imputados, 165 atípicos y 1 imputado y atípico.

```sql
-- Ejemplo con dim_nivel_estancia: filas por tipo de alojamiento y nivel de estancia
SELECT a.nombre AS tipo, ne.nombre AS nivel, COUNT(*) AS filas
FROM fact_ocupacion f
JOIN dim_tipo_alojamiento a ON a.tipo_key = f.tipo_key
JOIN dim_nivel_estancia ne ON ne.nivel_key = f.nivel_key
GROUP BY a.nombre, ne.nombre, ne.nivel_key
ORDER BY a.nombre, ne.nivel_key;
```

### Cómo interpretar `estancia_media`

`estancia_media` es una medida **derivada y no aditiva**: no se suma ni se promedia entre filas. Para agregar (por año, CCAA o tipo) se calcula siempre `SUM(pernoctaciones) / SUM(viajeros)`:

```sql
SELECT t.anio, c.nombre AS ccaa,
       ROUND(SUM(f.pernoctaciones) / SUM(f.viajeros), 2) AS estancia_media
FROM fact_ocupacion f
JOIN dim_tiempo t ON t.tiempo_key = f.tiempo_key
JOIN dim_ccaa c ON c.ccaa_key = f.ccaa_key
WHERE f.viajeros > 0 AND f.pernoctaciones IS NOT NULL
GROUP BY t.anio, c.nombre;
```

Además, el INE la presenta como una aproximación: es el cociente entre las noches de todos los alojados en el mes y los viajeros entrados en ese mes, por lo que en una fila puede superar los 30 días cuando hay estancias que cruzan meses. Esas filas se marcan como atípicas y se conservan (apartado 5.7).

### Vistas de apoyo y cómo usarlas

Una vista es una consulta guardada que se usa como si fuera una tabla. Sirven para no repetir uniones largas y para evitar errores de agregación.

| Vista | Qué devuelve | Para qué sirve |
|---|---|---|
| `v_ocupacion_total` | Viajeros y pernoctaciones por mes, CCAA y tipo, sumando residentes en España y en el extranjero | P3 y totales mensuales sin separar el origen |
| `v_ocupacion_anual_ccaa` | Viajeros, pernoctaciones y pernoctaciones por habitante por año y CCAA | Rankings y mapa por habitante |

```sql
-- Ranking de pernoctaciones por habitante en 2024
SELECT nombre, pernoctaciones, pernoctaciones_por_habitante
FROM v_ocupacion_anual_ccaa
WHERE anio = 2024
ORDER BY pernoctaciones_por_habitante DESC;

-- Evolución anual de una CCAA (se identifica por codigo_ine, no por ccaa_key)
SELECT anio, pernoctaciones
FROM v_ocupacion_anual_ccaa
WHERE codigo_ine = '10'
ORDER BY anio;

-- Totales mensuales de una CCAA por tipo de alojamiento
SELECT t.anio, t.mes, a.nombre AS tipo, v.pernoctaciones
FROM v_ocupacion_total v
JOIN dim_tiempo t ON t.tiempo_key = v.tiempo_key
JOIN dim_ccaa c ON c.ccaa_key = v.ccaa_key
JOIN dim_tipo_alojamiento a ON a.tipo_key = v.tipo_key
WHERE c.codigo_ine = '01'
ORDER BY t.anio, t.mes, a.nombre;
```

Precauciones: las vistas incluyen todas las filas, también las imputadas y atípicas; los NULL no se suman, así que las series incompletas (por ejemplo, Ceuta y Melilla en apartamentos, campings y turismo rural) quedan infravaloradas o vacías; y la población por habitante usa siempre la cifra de referencia de `dim_ccaa`.

`ccaa_key` es una clave sustituta autonumérica que cambia cada vez que se recarga `dim_ccaa`; para identificar una CCAA fuera de la base de datos (consultas, RDF, mapas) se usa siempre `codigo_ine`.

### Cumplimiento de las tareas del apartado

| Tarea del enunciado | Entregable |
|---|---|
| Diseño conceptual | `docs/diseno_conceptual.drawio` y exportaciones `.drawio.svg` / `.drawio.png` |
| Diseño lógico: hechos, dimensiones, medidas y granularidad | `docs/diseno_logico.drawio` y exportaciones `.drawio.svg` / `.drawio.png`; tabla de grano de esta sección |
| Diseño físico en el SGBD elegido | `sql/01_crear_almacen_turismo.sql`; `docs/almacen_turismo.mwb` y diagrama EER |
| Implementar el almacén y proporcionar los scripts de creación | Script ejecutado en MySQL 8 (verificación descrita arriba) |
| Justificar las decisiones de diseño | Secciones *Justificación del diseño* y *Decisiones de diseño* |

---

## 5. Apartado 4: Extracción, limpieza y carga (Pentaho)
[Volver al Índice](#índice)

Herramienta: **Pentaho Data Integration (PDI, Kettle) 10.2 Community**. El ETL son seis transformaciones (`.ktr`) y un job (`.kjb`) que las ejecuta en orden y carga las siete tablas de `turismo_dw`. Todo se hace en PDI; no se usa Python en el ETL.

### 5.1 Decisiones de diseño y su motivo

| Decisión | Motivo |
|---|---|
| Todo el ETL en PDI | El enunciado exige PDI y solo admite Python si se justifica; aquí no hace falta |
| **Alcance temporal: 2016 a 2025** | Diez años naturales completos. 2026 se excluye porque el INE publica hasta agosto (septiembre en hoteles) y un año incompleto distorsiona la comparación anual y el porcentaje de extranjeros. Incluye 2020 y 2021 (pandemia) |
| Dimensiones antes que hechos | Cada hecho lleva claves ajenas; MySQL rechaza una fila si la clave no existe. PDI ejecuta en paralelo los pasos de una transformación, así que el orden solo se puede imponer desde el job |
| Una plantilla para las encuestas del INE | Las cuatro tienen la misma estructura (la EOH con una columna más, `Provincias`). Un solo flujo que mantener y justificar |
| Descargas con `scripts/descargar_fuentes.py` y lectura local en PDI | INE y Wikidata son servicios web y se descargan con un script, porque Wikidata limita a una consulta por minuto y la consulta de BIC se hace por lotes reanudables. PDI lee los ficheros descargados (`data/raw/`), con lo que el ETL es reproducible sin depender de la red |
| Rutas relativas (`${Internal.Entry.Current.Directory}/..`) | El repositorio funciona en cualquier ordenador y sistema operativo |
| Credenciales de MySQL en variables | El repositorio es público; usuario y contraseña no se guardan en los `.ktr` |
| Se marca, no se borra (salvo lo imposible) | Los valores imputados o atípicos se señalan en dim_calidad_dato; los datos de 2020 y 2021 son reales. T40 solo elimina registros imposibles y los guarda antes en data/clean/t40_filas_eliminadas.csv |

### 5.2 Preparación del entorno (una sola vez)

1. **Conector JDBC.** Copiar `mysql-connector-j-*.jar` en `data-integration\lib` y reiniciar Spoon.
2. **Variables con las credenciales.** Editar `C:\Users\<usuario>\.kettle\kettle.properties` (se puede abrir desde Spoon, menú *Edit*, o a mano con el Bloc de notas; si no existe, se crea) y añadir al final, sin comillas ni espacios:
   ```
   DB_USER=tu_usuario
   DB_PASSWORD=tu_contraseña
   ```
   Spoon solo lee el fichero al arrancar: hay que cerrarlo y volver a abrirlo.
3. **Conexión `turismo_dw`.** En la pestaña *View*, *Database connections*, nueva conexión: tipo MySQL, acceso Native (JDBC), host `localhost`, puerto `3306`, base `turismo_dw`, usuario `${DB_USER}` y contraseña `${DB_PASSWORD}`. Pulsar *Test*. Clic derecho, *Share*, para que la vean todas las transformaciones.
4. **Carpeta `kettle/`** en la raíz del repositorio. Todas las transformaciones se guardan ahí.

**Cómo se trabaja en Spoon.** Los pasos se arrastran desde la pestaña *Design* (hay buscador). Se unen con un salto: arrastrar de un paso a otro con **Shift** pulsado. El icono del ojo (*Preview*) muestra las filas que salen de un paso sin cargar nada: conviene usarlo tras añadir cada paso.

### 5.3 Visión general

```mermaid
flowchart LR
    A[INE: CSV de ocupación] --> T10[T10 a T13: hechos]
    P[INE: población] --> T02[T02: dim_ccaa]
    W[Wikidata: identidad y BIC] --> T02
    C[ccaa_codigos.csv] --> T02
    C --> T10
    T01[T01: dim_tiempo] --> DB[(MySQL turismo_dw)]
    T02 --> DB
    T10 --> DB
    DB --> T40[T40: validación]
    J[J00_carga.kjb] -. orquesta .-> T01
    J -. orquesta .-> T02
    J -. orquesta .-> T10
    J -. orquesta .-> T40
```

| Fichero | Qué carga | Estado |
|---|---|---|
| `T01_dim_tiempo.ktr` | `dim_tiempo` (120 meses, 2016-2025) | Hecho y verificado |
| `T02_dim_ccaa.ktr` | `dim_ccaa` (19 filas) | Hecho y verificado |
| `T10_eoh.ktr` | `fact_ocupacion`, hoteles | Hecho y verificado |
| `T11_eoap.ktr`, `T12_eoac.ktr`, `T13_eotr.ktr` | `fact_ocupacion`, apartamentos, campings y turismo rural | Hecho y verificado |
| `T40_validacion.ktr` | Valida y depura `fact_ocupacion` (5.7) | Hecho y verificado |
| `J00_carga.kjb` | Orquesta todo (5.8) | Hecho y verificado |

**Orden de ejecución:** J00 limpia las tablas, ejecuta T01 y T02, después T10 a T13, y por último T40, que valida y depura. Si T40 detecta errores residuales, el job falla.

### 5.4 T01_dim_tiempo

**Sale:** 120 filas (`tiempo_key`, `anio`, `mes`, `nombre_mes`, `trimestre`, `temporada`). **Idea:** se genera un contador de 0 a 119 y de él se derivan año y mes.

```
Generate rows → Add sequence → Formula → Formula → Value Mapper ×3 → Select values → Table output
```

| # | Paso (nombre) | Configuración |
|---|---|---|
| 1 | Generate rows (`Generar 120 filas`) | *Limit* = 120, sin campos |
| 2 | Add sequence (`Contador`) | Campo `n`; desmarcar *Use DB* y *Use counter*; inicio 0, incremento 1, máximo 999999 |
| 3 | Formula (`Año y mes`) | `anio` = `2016 + INT([n]/12)` y `mes` = `MOD([n];12) + 1`, ambos Integer |
| 4 | Formula (`Clave AAAAMM`) | `tiempo_key` = `[anio]*100 + [mes]`, Integer. En un paso aparte porque una fórmula no puede usar un campo creado en el mismo paso |
| 5 | Value Mapper (`Nombre mes`) | Campo `mes` a `nombre_mes`: 1 = Enero ... 12 = Diciembre |
| 6 | Value Mapper (`Trimestre`) | Campo `mes` a `trimestre`: 1 a 3 = 1; 4 a 6 = 2; 7 a 9 = 3; 10 a 12 = 4 (una fila por mes) |
| 7 | Value Mapper (`Temporada`) | Campo `mes` a `temporada`, valor por defecto `Baja`: 6, 7, 8, 9 = Alta; 3, 4, 5, 10 = Media |
| 8 | Select values (`Columnas dim_tiempo`) | Pestaña *Select & Alter*: `tiempo_key, anio, mes, nombre_mes, trimestre, temporada` en ese orden. Pestaña *Meta-data*: solo `trimestre` con tipo Integer (no pulsar *Get fields to change*: incluiría `n`, que ya se ha descartado, y da error) |
| 9 | Table output (`Carga dim_tiempo`) | Conexión `turismo_dw`, tabla `dim_tiempo`, *Commit size* 1000, **sin** *Truncate table* (MySQL no permite truncar tablas referenciadas por claves ajenas) |

El Value Mapper compara cada valor con una sola entrada de la tabla: no admite listas como `1,2,3`.

![Transformación T01_dim_tiempo en Spoon](docs/T01_dim_tiempo.png)

**Comprobación:**
```sql
SELECT COUNT(*), MIN(tiempo_key), MAX(tiempo_key) FROM turismo_dw.dim_tiempo;
-- esperado: 120, 201601, 202512
```

Un *Table output* solo inserta: ejecutar dos veces sin vaciar la tabla da `Duplicate entry`. Lo resuelve el job (apartado 5.8).

### 5.5 T02_dim_ccaa

**Sale:** 19 filas, una por CCAA, con las columnas de `dim_ccaa` salvo `ccaa_key`, que es autonumérica y no se informa.

**Idea:** `ccaa_codigos.csv` es la tabla base de 19 filas. Las otras tres fuentes (Wikidata, patrimonio y población) se le pegan por una clave común con un paso *Stream lookup*. Después se crean dos etiquetas con *Number range* y se carga.

| Columna de `dim_ccaa` | Origen |
|---|---|
| `codigo_ine`, `codigo_iso`, `nombre` | `ccaa_codigos.csv` |
| `wikidata_qid`, `latitud`, `longitud` | `wikidata_ccaa.csv` |
| `habitantes_ref`, `poblacion_fecha_ref` | Población INE 56944 (1 de enero más reciente) |
| `n_bic` | `wikidata_bic_por_ccaa.csv` |
| `nivel_poblacion`, `nivel_patrimonio` | Derivadas de `habitantes_ref` y `n_bic` (**Binning**) |

![Transformación T02_dim_ccaa en Spoon](docs/T02_dim_ccaa.png)

**Cómo funciona un *Stream lookup*.** Recibe dos flujos: el **principal** (aquí, el que viene de `ccaa_codigos`) y uno de **consulta**, que se elige en *Lookup step*. Para cada fila del principal busca en el de consulta la fila con la misma clave y le añade las columnas indicadas en *Specify the fields to retrieve*. Si la clave no se encuentra, la fila no se pierde: las columnas añadidas quedan a NULL. Por eso, cuando una columna sale vacía, lo primero que hay que revisar es la clave.

**Rutas.** Todos los ficheros se leen con rutas relativas, por ejemplo `${Internal.Entry.Current.Directory}/../data/raw/ccaa_codigos.csv`, de modo que el repositorio funciona en cualquier ordenador. El botón *Show filename(s)...* comprueba que la ruta se resuelve.

#### Pasos

| # | Paso (nombre) | Configuración |
|---|---|---|
| 1 | Text file input (`Leer ccaa_codigos`) | Separador `;`, UTF-8. `codigo_ine` debe ser **String** de longitud 2 y sin formato numérico: con formato `#` el código `01` se convertiría en `1` y no coincidiría con el prefijo `01 Andalucía` de las tablas del INE |
| 2 | Text file input (`Leer wikidata_ccaa`) | Separador `,`, UTF-8. Campos: URI de Wikidata, etiqueta, `iso` y `coord` (formato WKT `Point(longitud latitud)`) |
| 3 | Replace in string (`Limpiar QID y coordenada`) | Dos reemplazos con expresión regular: de la URI se conserva solo el QID (se elimina todo hasta la última `/`) y de la coordenada se quitan `Point(` y `)`, de modo que queda `longitud latitud` |
| 4 | Split Fields (`Separar longitud y latitud`) | Separador: un espacio. Campos `longitud` y `latitud`, tipo Number, **símbolo decimal `.`** (el WKT usa punto; si se deja vacío PDI usa el del sistema, que en español es la coma) |
| 5 | Text file input (`Leer wikidata_bic_por_ccaa`) | Separador `,`, **codificación UTF-8 indicada explícitamente** (si no, en Windows se usa la del sistema). Campos `iso`, etiqueta y `n_bic` (Integer) |
| 6 | Text file input (`Leer población`) | Fichero `data/raw/ine_56944_*.zip`, pestaña *Content*, *Compression* = Zip. Separador `;`, UTF-8, decimal `,` y agrupación `.`. El primer campo se llama `Sexo` (el nombre lo pone el usuario en *Fields*; la cabecera del fichero se salta) |
| 7 | Filter rows (`Solo totales, 1 de enero`) | `Sexo = Total` y `Nacionalidad = Total` y `País_de_Nacimiento = Total` y `Periodo CONTAINS "1 de enero"`. Reduce 1.015.560 filas a 480 |
| 8 | Select values (`Periodo a fecha, Total a entero`) | Solo pestaña *Meta-data*: `Periodo` pasa a tipo Date con formato `d 'de' MMMM 'de' yyyy` y *Date Locale* `es`, y se renombra `periodo_formateado`; `Total` pasa a Integer y se renombra `habitantes_ref` |
| 9 | Replace in string (`Código INE de la población`) | Campo de entrada `Comunidades_y_ciudades_autónomas` (valores como `01 Andalucía`, `04 Balears, Illes`), campo de salida **`codigo_ine_pob`**, expresión regular `^(\d{2}).*`, reemplazo `$1`. Los dos primeros caracteres son el código INE |
| 10 | Sort rows (`Ordenar CCAA y fechas desc`) | Por `codigo_ine_pob` ascendente y `periodo_formateado` **descendente** |
| 11 | Unique rows (`Última población por CCAA`) | Compara por `codigo_ine_pob`. Al venir ordenado por fecha descendente, conserva la fila del 1 de enero **más reciente** de cada CCAA |
| 12 | Stream lookup (`Stream lookup (Wikidata)`) | *Lookup step*: `Separar longitud y latitud`. Clave: `codigo_iso` = `iso`. Recupera `qid`, `longitud` y `latitud` |
| 13 | Stream lookup (`Stream lookup (BIC)`) | *Lookup step*: `Leer wikidata_bic_por_ccaa`. Clave: `codigo_iso` = `iso`. Recupera `n_bic` |
| 14 | Stream lookup (`Stream lookup (población)`) | *Lookup step*: `Última población por CCAA`. Clave: **`codigo_ine`** = `codigo_ine_pob`. Recupera `habitantes_ref` y `periodo_formateado`. La clave es el código y **no el nombre**: `nombre_ine` (`Balears, Illes`) no coincide con el nombre del fichero de población (`04 Balears, Illes`) |
| 15 | Number range (`Nivel de población`) | Campo `habitantes_ref`, salida `nivel_poblacion` (tabla siguiente) |
| 16 | Number range (`Nivel de patrimonio`) | Campo `n_bic`, salida `nivel_patrimonio` (tabla siguiente) |
| 17 | Select values (`Columnas dim_ccaa`) | Pestaña *Select & Alter*, solo estos 11 campos: `codigo_ine, codigo_iso, nombre, wikidata_qid` (renombrando `qid`), `latitud, longitud, habitantes_ref, poblacion_fecha_ref` (renombrando `periodo_formateado`), `nivel_poblacion, n_bic, nivel_patrimonio`. *Table output* inserta por **nombre de campo**: lo que falte queda a NULL y lo que sobre da error |
| 18 | Table output (`Carga dim_ccaa`) | Conexión `turismo_dw`, tabla `dim_ccaa`, *Commit size* 100, sin *Truncate table* y sin *Specify database fields* |

**Binning** (**Number range**). El límite inferior es inclusivo y el superior exclusivo; un límite vacío significa «sin límite».

| `nivel_poblacion` (`habitantes_ref`) | Inferior | Superior |
|---|---|---|
| Pequeña | (vacío) | 1000000 |
| Mediana | 1000000 | 2000000 |
| Grande | 2000000 | 5000000 |
| Muy grande | 5000000 | (vacío) |

| `nivel_patrimonio` (`n_bic`) | Inferior | Superior | CCAA |
|---|---|---|---|
| Bajo | (vacío) | 240 | 6 |
| Medio | 240 | 600 | 6 |
| Alto | 600 | (vacío) | 7 |

Los cortes de patrimonio reparten las 19 CCAA en 6, 6 y 7, un tercio cada grupo.

#### Verificar la carga

Previsualiza `Columnas dim_ccaa` antes de ejecutar: deben salir 19 filas. Tras ejecutar, en MySQL Workbench:

```sql
-- 1. Filas y nulos: esperado 19, 0, 0, 0, 0
SELECT COUNT(*),
       SUM(n_bic IS NULL),
       SUM(habitantes_ref IS NULL),
       SUM(nivel_poblacion IS NULL),
       SUM(nivel_patrimonio IS NULL)
FROM turismo_dw.dim_ccaa;

-- 2. Contenido completo
SELECT codigo_ine, nombre, habitantes_ref, nivel_poblacion, n_bic, nivel_patrimonio
FROM turismo_dw.dim_ccaa
ORDER BY codigo_ine;

-- 3. Reparto de las etiquetas: patrimonio esperado Bajo 6, Medio 6, Alto 7
SELECT nivel_patrimonio, COUNT(*) FROM turismo_dw.dim_ccaa GROUP BY nivel_patrimonio;
SELECT nivel_poblacion,  COUNT(*) FROM turismo_dw.dim_ccaa GROUP BY nivel_poblacion;
```

Casos de control (población a 1 de enero de 2025, `n_bic` de Wikidata):

| CCAA | `habitantes_ref` | `n_bic` | `nivel_poblacion` | `nivel_patrimonio` |
|---|---|---|---|---|
| Andalucía | 8.676.713 | 2448 | Muy grande | Alto |
| Comunidad de Madrid | 7.113.886 | 375 | Muy grande | Medio |
| Principado de Asturias | 1.015.128 | 236 | Mediana | Bajo |
| Cantabria | 593.623 | 248 | Pequeña | Medio |

Asturias comprueba el corte de 1.000.000 y Cantabria el de `n_bic` en 240.

#### Vaciar las tablas para repetir una carga

Un *Table output* solo inserta: ejecutar dos veces sin vaciar da `Duplicate entry`. Hay que borrar en este orden, primero los hechos y después las dimensiones, porque los hechos referencian a las dimensiones por claves ajenas:

```sql
DELETE FROM turismo_dw.fact_ocupacion WHERE tiempo_key > 0;
DELETE FROM turismo_dw.dim_ccaa       WHERE ccaa_key   > 0;
DELETE FROM turismo_dw.dim_tiempo     WHERE tiempo_key > 0;
```

- El `WHERE` sobre la clave evita el error 1175 del modo seguro de MySQL Workbench (*You are using safe update mode...*). La alternativa es desactivar *Safe Updates* en *Edit → Preferences → SQL Editor* y reconectar.
- No se usa `TRUNCATE`: MySQL no permite truncar tablas referenciadas por claves ajenas.
- Si se borra una dimensión antes de vaciar los hechos, MySQL rechaza el borrado (error 1451).
- `dim_tipo_alojamiento`, `dim_origen`, `dim_nivel_estancia` y `dim_calidad_dato` no se vacían: las carga el script SQL.
- El job `J00_carga.kjb` ejecuta estos borrados antes de cargar, por lo que no hay que hacerlos a mano.

### 5.6 T10 a T13: ocupación (tabla de hechos)

#### Qué hacen y por qué

El INE publica cada encuesta con **una fila por valor**: una CCAA, un mes, un origen del viajero y un concepto (viajeros o pernoctaciones). La tabla `fact_ocupacion` necesita otra forma: **una fila por mes, CCAA y origen**, con `viajeros` y `pernoctaciones` en columnas, más las claves de las dimensiones, la estancia media y la calidad del dato. Estas transformaciones realizan ese cambio.

Las cuatro encuestas tienen la misma estructura, así que se usa un único diseño con dos parámetros:

| Transformación | Encuesta | `ID_TABLA` | `COD_TIPO` |
|---|---|---|---|
| `T10_eoh.ktr` | Hoteles (EOH) | `67190` | `HOT` |
| `T11_eoap.ktr` | Apartamentos turísticos (EOAP) | `67191` | `APT` |
| `T12_eoac.ktr` | Campings (EOAC) | `67192` | `CAM` |
| `T13_eotr.ktr` | Turismo rural (EOTR) | `67193` | `RUR` |

`ID_TABLA` selecciona el fichero (`ine_<ID_TABLA>_*.csv`). `COD_TIPO` es el código de `dim_tipo_alojamiento` que se asigna a todas las filas, porque el CSV no indica el tipo de alojamiento: cada encuesta trata uno solo.

**Diferencia entre T10 y el resto.** La EOH trae una columna más (`Provincias`) y las otras tres no. *Text file input* lee los campos por posición, así que T11 se obtiene duplicando T10, quitando el campo `Provincias` del paso de lectura y su condición en `Solo CCAA`. T12 y T13 son copias de T11 con otros parámetros.

![Transformación T10_eoh en Spoon](docs/T10_eoh.png)

**Cómo cambia el número de filas** (EOH):

| Paso | Filas | Explicación |
|---|---|---|
| Leídas del CSV | 139.860 | 70 territorios × 2 conceptos × 3 residencias × 333 meses |
| `Solo CCAA` | 37.962 | 19 CCAA × 333 meses × 6 combinaciones de concepto y residencia |
| `Alcance 2016-2025` | 13.680 | 19 × 120 meses × 6 |
| `Una fila por CCAA y mes` | 2.280 | 19 × 120 |
| `Una fila por origen` | 4.560 | 2.280 × 2 (ESP y EXT) |
| Cargadas en `fact_ocupacion` | 4.560 | |

**Estructura del fichero de origen.** `Totales Territoriales` vale siempre `Total Nacional`. Las CCAA son las filas con `Comunidades y Ciudades Autónomas` informada (`01 Andalucía`) y, en la EOH, `Provincias` vacía. `Residencia: Nivel 2` vacío significa «total»; si no, vale `Residentes en España` o `Residentes en el Extranjero`. El concepto es `Viajero` o `Pernoctaciones`, y el periodo tiene la forma `2026M08`.

#### Fase 1: leer y quedarse con las CCAA

| Paso | Configuración y motivo |
|---|---|
| `Leer INE` (Text file input) | Fichero: `${Internal.Entry.Current.Directory}/../data/raw`, con la expresión regular `ine_${ID_TABLA}_.*\.csv`. UTF-8, separador `;`, una línea de cabecera. Los 8 campos se nombran a mano (`Totales_Territoriales`, `Comunidades_y_Ciudades_Autónomas`, `Provincias`, `Viajeros_y_pernoctaciones`, `Residencia:_Nivel_1`, `Residencia:_Nivel_2`, `Periodo`, `Total`) y son String; se leen por posición, de modo que no se arrastra la marca BOM de la cabecera. `Total` se lee como **texto**: el INE marca los datos ausentes con `.` y con `..`, y un campo numérico fallaría al convertirlos |
| `Solo CCAA` (Filter rows) | `Comunidades_y_Ciudades_Autónomas` no es nulo **y** `Provincias` es nulo. Descarta `Total Nacional` y las provincias, que son redundantes con su CCAA |

#### Fase 2: preparar los campos

| Paso | Configuración y motivo |
|---|---|
| `Año y mes` (Split Fields) | Campo `Periodo` (`2026M09`), separador `M`, nuevos campos `anio` y `mes` de tipo Integer. Es el **Splitting**: crear nuevas características a partir de un campo compuesto |
| `Alcance 2016-2025` (Filter rows) | `anio >= 2016` y `anio <= 2025`. Son diez años naturales completos y coinciden con los 120 meses de `dim_tiempo`; sin este filtro, los años anteriores darían claves ajenas inexistentes |
| `Nulos del INE` (Replace in string) | Campo `Total`, con expresión regular `^\.+$` reemplazada por una cadena vacía (*Set empty string*: Y). Los marcadores `.` y `..` pasan a NULL |
| `Total a entero` (Select values, pestaña *Meta-data*) | `Total` se renombra `valor` y pasa a Integer, con formato `#,###`, decimal `,` y agrupación `.` (el INE escribe `1.019.782`) |
| `Codigo INE` (Replace in string) | Entrada `Comunidades_y_Ciudades_Autónomas` (`01 Andalucía`), salida `codigo_ine`, expresión regular `^(\d{2}).*` y reemplazo `$1`. Los dos primeros caracteres son el código INE, la clave natural de `dim_ccaa` |
| `Origen` (Value Mapper) | `Residencia:_Nivel_2` a `origen`: `Residentes en España` = `ESP`, `Residentes en el Extranjero` = `EXT` y la fila con valor de origen vacío = `TOT`. El total no se carga, pero se usa para controlar |

#### Fase 3: una fila por CCAA y mes

**Por qué.** Para comprobar que total = ESP + EXT, y para completar un componente que falte, hace falta tener las seis cifras de un mismo mes (viajeros y pernoctaciones de ESP, EXT y TOT) **en la misma fila**.

| Paso | Configuración y motivo |
|---|---|
| `Clave origen-medida` (Formula) | `clave` (String) = `[origen]&"_"&[Viajeros_y_pernoctaciones]`, que da `ESP_Viajero`, `TOT_Pernoctaciones`, etc. Son seis valores distintos |
| `Sort rows` | Por `codigo_ine`, `anio` y `mes` ascendente. El paso siguiente exige que las filas de un mismo grupo vengan seguidas |
| `Una fila por CCAA y mes` (Row denormaliser) | Campo clave: `clave`. Agrupación: `codigo_ine`, `anio`, `mes`. Seis campos destino, todos Integer y con *Value fieldname* `valor`: `v_esp` (`ESP_Viajero`), `p_esp` (`ESP_Pernoctaciones`), `v_ext` (`EXT_Viajero`), `p_ext` (`EXT_Pernoctaciones`), `v_tot` (`TOT_Viajero`) y `p_tot` (`TOT_Pernoctaciones`) |
| `Columnas útiles` (Select values) | Se conservan solo `codigo_ine, anio, mes, v_esp, p_esp, v_ext, p_ext, v_tot, p_tot`. El denormaliser arrastra además los campos de la última fila de cada grupo (por ejemplo, un `origen` que no corresponde) y hay que eliminarlos |

#### Fase 4: completar y controlar el total

`Faltantes y control` (Formula) crea 8 campos, todos de tipo Integer. Por simetría, las fórmulas de EXT son las de ESP intercambiando `esp` y `ext`, y las de pernoctaciones son las de viajeros cambiando `v_` por `p_`.

| Campo | Fórmula | Qué hace |
|---|---|---|
| `viajeros_esp` | `IF(AND(ISBLANK([v_esp]);NOT(ISBLANK([v_ext]));NOT(ISBLANK([v_tot])));[v_tot]-[v_ext];[v_esp])` | Si falta ESP pero existen el total y EXT, lo calcula por diferencia; si no, lo deja como está |
| `pernoctaciones_esp`, `viajeros_ext`, `pernoctaciones_ext` | análogas | Igual para los otros tres valores |
| `imp_esp`, `imp_ext` | `IF(OR(AND(ISBLANK([v_esp]);NOT(ISBLANK([v_ext]));NOT(ISBLANK([v_tot])));AND(ISBLANK([p_esp]);NOT(ISBLANK([p_ext]));NOT(ISBLANK([p_tot]))));1;0)` | Valen 1 si el origen se ha completado por diferencia |
| `dif_viajeros` | `IF(AND(NOT(ISBLANK([v_tot]));NOT(ISBLANK([v_esp]));NOT(ISBLANK([v_ext])));IF(ABS([v_tot]-[v_esp]-[v_ext])>1;1;0);0)` | Vale 1 si el total no coincide con ESP + EXT. Se tolera una diferencia de 1 por redondeo del INE |
| `dif_pernoctaciones` | análoga | Igual para pernoctaciones |

Si falta un valor y no se puede reconstruir (por ejemplo, faltan a la vez el total y un componente), se deja en NULL y **no** se marca como imputado: no se inventa ningún dato. Los huecos aislados se tratan en la fase 5.

El flujo se bifurca en `Faltantes y control` (el paso copia las filas a las dos ramas):

- **Rama de control:** `Hay diferencia` (Filter rows: `dif_viajeros = 1` o `dif_pernoctaciones = 1`) y `Informe de control` (Text file output), que escribe `data/clean/control_totales_${COD_TIPO}.csv` con las filas que no cuadran. En la EOH queda sin filas: en los 2.280 meses el total coincide con ESP + EXT.
- **Rama principal:** continúa hacia la tabla de hechos. Las filas que no cuadran se registran, pero también se cargan.

#### Fase 5: completar huecos, variables derivadas y calidad del dato

| Paso | Configuración y motivo |
|---|---|
| `Una fila por origen` (Row Normaliser) | Deshace el pivotado, ahora solo para ESP y EXT. Campo tipo: `origen`. Correspondencias (*Fieldname*, *Type*, *New field*): `viajeros_esp` = `ESP` = `viajeros`; `pernoctaciones_esp` = `ESP` = `pernoctaciones`; `imp_esp` = `ESP` = `imputado`; y lo mismo con `ext`. El total desaparece: se usó para controlar, no se almacena |
| `Ordenar para imputar` (Sort rows) | Por `codigo_ine`, `origen`, `anio` y `mes` ascendente: cada serie mensual (CCAA y origen) queda en orden cronológico, de modo que el paso siguiente puede consultar el mes anterior y el posterior |
| `Vecinos` (Analytic Query) | Agrupación `codigo_ine` y `origen`. Cuatro campos nuevos con desplazamiento de una fila: `v_ant` (LAG de `viajeros`), `v_sig` (LEAD de `viajeros`), `p_ant` (LAG de `pernoctaciones`) y `p_sig` (LEAD de `pernoctaciones`) |
| `Imputar con vecinos` (Modified JavaScript Value) | Completa un hueco **aislado** con la media de los dos meses vecinos, redondeada, y lo marca con `imputado = 1`. Los campos `viajeros`, `pernoctaciones` e `imputado` son Integer y se sobrescriben (*Replace value*). No se imputa entre marzo y junio de 2020: `var covid = (anio == 2020 && mes >= 3 && mes <= 6); if (!covid) { if (viajeros == null && v_ant != null && v_sig != null) { viajeros = Math.round((v_ant + v_sig) / 2); imputado = 1; } if (pernoctaciones == null && p_ant != null && p_sig != null) { pernoctaciones = Math.round((p_ant + p_sig) / 2); imputado = 1; } }` |
| `Quitar vecinos` (Select values) | Pestaña *Remove*: `v_ant`, `v_sig`, `p_ant` y `p_sig`, que ya no hacen falta |
| `Estancia media` (Modified JavaScript Value) | Campo `estancia_media`, tipo Number: `var estancia_media = null; if (viajeros != null && pernoctaciones != null && viajeros > 0) { estancia_media = Math.round(pernoctaciones / viajeros * 100) / 100; }`. Es NULL si no hay viajeros: así no hay división por cero |
| `Nivel estancia` (Number range) | **Binning**: `estancia_media` a `nivel_key`. Menos de 2 = `1` (Corta); de 2 a menos de 4 = `2` (Media); 4 o más = `3` (Larga); sin dato = `4` (valor por defecto). Los cortes coinciden con `dim_nivel_estancia` |

**Detección de atípicos.** Se calcula, para cada CCAA y origen, la media y la desviación de las pernoctaciones, y se mide cuántas desviaciones se aleja cada mes de la media (el z-score). El flujo se copia en `Nivel estancia` hacia una rama auxiliar:

| Paso | Configuración y motivo |
|---|---|
| `Ordenar para medias` (Sort rows) | Por `codigo_ine` y `origen` (requisito de *Group by*) |
| `Media y desviación` (Group by) | Grupo `codigo_ine`, `origen`. Agregados sobre `pernoctaciones`: `media` (Average) y `desv` (Standard deviation, population). Devuelve 38 filas (19 CCAA × 2 orígenes) |
| `Medias por CCAA y origen` (Stream lookup) | Une la media y la desviación a cada fila de la rama principal. Claves: `codigo_ine` y `origen`. Recupera `media` y `desv` |
| `Marca atipico` (Formula, `atipico` Integer) | `IF(IF(ISBLANK([estancia_media]);0;[estancia_media])>30;1;IF(AND(NOT(ISBLANK([pernoctaciones]));NOT(ISBLANK([desv])));IF([desv]>0;IF(ABS(([pernoctaciones]-[media])/[desv])>3;1;0);0);0))`. Vale 1 si se cumple **uno** de dos criterios: la estancia media supera los 30 días, o las pernoctaciones se alejan más de 3 desviaciones de la media de su serie (se evita dividir por cero y operar con NULL). Los umbrales 30 y 3 son iniciales y revisables |
| `Calidad del dato` (Formula, `calidad_key` Integer) | `IF(AND([imputado]=1;[atipico]=1);4;IF([imputado]=1;2;IF([atipico]=1;3;1)))`: 1 dato original, 2 imputado, 3 atípico, 4 imputado y atípico |

**En T10 a T13 no se elimina ninguna fila**: los atípicos solo se marcan. En la EOH se marcan 11 de 4.560 (todos por z-score: en hoteles ninguna estancia supera los 30 días). En total hay 166 filas atípicas en el almacén: 111 por z-score y 55 por estancia media superior a 30 días (véase la justificación en 5.7). Los meses de 2020 y 2021 son datos reales y se conservan.

#### Fase 6: claves y carga

| Paso | Configuración y motivo |
|---|---|
| `Clave tiempo` (Formula, Integer) | `[anio]*100+[mes]`, la clave `AAAAMM` de `dim_tiempo` |
| `Tipo alojamiento` (Get Variables) | Campo `cod_tipo` (String) con el valor de `${COD_TIPO}` |
| `Buscar tipo_key`, `Buscar origen_key`, `Buscar ccaa_key` (Database lookup, conexión `turismo_dw`) | Tres búsquedas **encadenadas en serie**, cada una con su clave: `dim_tipo_alojamiento` (`codigo` = `cod_tipo`, devuelve `tipo_key`), `dim_origen` (`codigo` = `origen`, devuelve `origen_key`) y `dim_ccaa` (`codigo_ine` = `codigo_ine`, devuelve `ccaa_key`). No se marca *Do not pass the row if the lookup fails*: si falta una clave, la carga debe fallar y no perder filas en silencio |
| `Columnas fact_ocupacion` (Select values) | Se conservan `tiempo_key, ccaa_key, tipo_key, origen_key, nivel_key, calidad_key, viajeros, pernoctaciones, estancia_media`. En *Meta-data*, solo `nivel_key` pasa a Integer (el *Number range* lo entrega como texto) |
| `Carga fact_ocupacion` (Table output) | Conexión `turismo_dw`, tabla `fact_ocupacion`, *Commit size* 1000, sin *Truncate table* y sin *Specify database fields*. La restricción `UNIQUE` del grano impide cargar dos veces el mismo mes, CCAA, tipo y origen |

#### Valores ausentes

El INE marca los datos que no publica con `.` o `..` (según el fichero). `Nulos del INE` los convierte en NULL y el ETL los trata así, del caso más fiable al más débil:

| Caso | Tratamiento | Filas | Marca |
|---|---|---|---|
| Falta un componente (ESP o EXT) y se conocen el total y el otro | Total menos el otro componente (fase 4) | 2 | `calidad_key` 2 |
| Hueco aislado: falta un mes y existen el anterior y el posterior de la misma serie (CCAA y origen) | Media de los dos meses vecinos, redondeada (fase 5) | 98 | `calidad_key` 2 |
| Hueco aislado entre marzo y junio de 2020 (apartamentos en mayo de 2020 y campings) | Se deja en NULL: con el confinamiento, la media de los vecinos no representa el mes | 68 | Sin marca |
| Serie entera vacía: Ceuta y Melilla en apartamentos, campings y turismo rural | Se deja en NULL: el INE no publica datos de esas CCAA para esos tipos. No se inventan ceros | 1.440 | Sin marca |
| Resto: huecos de dos o más meses seguidos (por ejemplo, campings de Baleares) o en los extremos de la serie | Se dejan en NULL: no hay dos vecinos con los que calcular | 318 | Sin marca |

Un NULL que no se puede completar conserva `calidad_key` = 1: es el valor tal y como lo publica el INE y no ha recibido ningún tratamiento. Los valores completados quedan identificados (`calidad_key` 2 o 4) y se pueden excluir con `WHERE q.dato_imputado = 0` (véase el apartado 3). En SQL, los NULL no se suman ni se promedian: no distorsionan los totales, pero sí los subestiman en las series incompletas.

#### Comprobación de la carga

En el panel *Step Metrics* de Spoon, todos los pasos deben acabar en `Finished` con `Errors = 0`; `Medias por CCAA y origen` lee 4.598 filas (4.560 más las 38 de consulta) y `Carga fact_ocupacion` escribe 4.560. T10 tarda unos 2 segundos. En MySQL:

```sql
-- Filas y rango de meses: esperado 4560, 201601 y 202512 (EOH)
SELECT COUNT(*) AS filas, MIN(tiempo_key), MAX(tiempo_key),
       SUM(viajeros IS NULL) AS sin_viajeros,
       SUM(pernoctaciones IS NULL) AS sin_pernoctaciones
FROM turismo_dw.fact_ocupacion;

-- Calidad del dato (1 original, 2 imputado, 3 atípico, 4 imputado y atípico)
SELECT calidad_key, COUNT(*) FROM turismo_dw.fact_ocupacion GROUP BY calidad_key;

-- Reparto de los niveles de estancia
SELECT nivel_key, COUNT(*) FROM turismo_dw.fact_ocupacion GROUP BY nivel_key;

-- Caso de control: Andalucía, enero de 2016
SELECT o.codigo, f.viajeros, f.pernoctaciones, f.estancia_media, f.nivel_key
FROM turismo_dw.fact_ocupacion f
JOIN turismo_dw.dim_origen o ON o.origen_key = f.origen_key
WHERE f.tiempo_key = 201601
  AND f.ccaa_key = (SELECT ccaa_key FROM turismo_dw.dim_ccaa WHERE codigo_ine = '01');
-- ESP: 480886, 1015322, 2.11, nivel 2    EXT: 337184, 979799, 2.91, nivel 2
```

Para repetir una carga hay que vaciar primero la tabla de hechos (véase el apartado 5.5, *Vaciar las tablas para repetir una carga*).

#### Resultado de la carga de las cuatro encuestas

Con T10 a T13 ejecutadas, `fact_ocupacion` contiene **18.240 filas** (4 tipos de alojamiento × 19 CCAA × 120 meses × 2 orígenes), con meses de `201601` a `202512`. Cada transformación carga 4.560 filas.

| Comprobación | Resultado |
|---|---|
| Filas cargadas por T10 a T13 | 18.240 (4.560 por tipo) |
| Filas tras T40 | 18.238 (T40 elimina 2 registros imposibles, véase 5.7) |
| Rango de meses | 201601 a 202512 |
| Valores completados (`calidad_key` 2 o 4) | 100 (2 por diferencia y 98 con la media de los vecinos) |
| Valores atípicos marcados (`calidad_key` 3 o 4) | 166 (111 por z-score y 55 por estancia superior a 30 días) |
| Filas sin viajeros tras el tratamiento | 1.826 (10,0 %) |

**Caso de control** (Andalucía, enero de 2016, hoteles): sin cambios respecto a lo indicado en el apartado anterior.

#### T11 a T13

Siguen exactamente el mismo flujo que T10, con estas diferencias:

- T11 a T13 no tienen la columna `Provincias`, así que el paso de lectura tiene 7 campos y `Solo CCAA` solo exige que la CCAA esté informada.
- Se cambian los parámetros por defecto (`ID_TABLA` y `COD_TIPO`); el job los pasa a cada ejecución.
- Las cuatro cargas escriben en la misma tabla `fact_ocupacion`, cada una con su `tipo_key`, y cada una deja su informe de control (`control_totales_APT.csv`, `_CAM.csv` y `_RUR.csv`).
- Las encuestas extrahoteleras llegan hasta agosto de 2026, pero el alcance 2016-2025 deja ese año fuera.
- Las series de Ceuta y Melilla en apartamentos, campings y turismo rural están vacías en el INE y se dejan en NULL; los huecos aislados se completan igual que en T10 (véase «Valores ausentes»). Los pasos de la fase 5 se copian de T10 a las otras tres transformaciones.

### 5.7 T40_validacion

**Fichero:** `kettle/T40_validacion.ktr` (nombre interno: «T40: validar, registrar, depurar y comprobar»). Trabaja sobre `fact_ocupacion` ya cargada por T10 a T13 y hace cuatro cosas, en este orden: **valida** cada fila, **registra** en un CSV las que no pasan, **depura** (las elimina) y **comprueba** que el almacén queda sin errores. Si queda algún error, aborta y el job falla.

**Criterio de depuración.** T40 elimina solo los registros **imposibles** según la definición de las variables del INE (por ejemplo, menos noches que viajeros). Los valores **extremos pero posibles**, como una estancia media superior a 30 días, no se eliminan: se marcan como atípicos en T10 a T13 (apartado 5.6) y se conservan. La justificación está al final de este apartado.

![Transformación T40_validacion en Spoon, ejecutada](docs/T40_validacion.png)

#### Rama de depuración

| Paso | Tipo | Qué hace |
|---|---|---|
| `Leer hechos y calcular motivos` | Table input | Lee todas las filas de `fact_ocupacion` y las une (`LEFT JOIN`) con las seis dimensiones. Calcula `motivo_eliminacion` (los motivos incumplidos, separados por ` \| `) y `descartar` (1 si hay algún motivo) |
| `Filtrar registros incoherentes` | Filter rows | `descartar = 1`: las filas van a `Exportar filas eliminadas CSV`; el resto, a `Conservar registros válidos` (Dummy) |
| `Exportar filas eliminadas CSV` | Text file output | Escribe `data/clean/t40_filas_eliminadas.csv` (se sobrescribe en cada ejecución) con la fecha de validación, las seis claves, las tres medidas y el motivo |
| `Eliminar inválidas de fact_ocupacion` | Delete | Borra cada fila por las seis claves de la clave primaria. Va **después** del CSV: primero se registra, luego se borra |
| `Esperar fin del borrado y contar` | Group by | Sin campo de grupo; cuenta las filas borradas en `n_eliminadas`. Devuelve una fila aunque no se haya borrado nada y avisa de que el borrado ha terminado |
| `Comprobar BD después del borrado` | Table input | Recibe `n_eliminadas` por el salto informativo (el icono «i» de la captura), que además le obliga a esperar al borrado. Recalcula los controles sobre la tabla ya depurada |

**Reglas de descarte** (una fila se elimina si cumple al menos una):

| Motivo | Condición |
|---|---|
| Falta una clave en alguna dimensión | Alguna de las seis dimensiones no tiene la fila a la que apunta la clave |
| Negativos | `viajeros < 0` o `pernoctaciones < 0` |
| Pernoctaciones menores que viajeros | Ambas informadas y `pernoctaciones < viajeros`. Un viajero entrado realiza una o más pernoctaciones, por lo que no puede haber menos noches que viajeros |
| Pernoctaciones con cero viajeros | `viajeros = 0` y `pernoctaciones > 0` |
| Estancia media inferior a 1 día | `estancia_media < 1`. Equivale a la regla de «pernoctaciones menores que viajeros» y se mantiene como control redundante |
| Nivel de estancia incoherente | `nivel_key` no corresponde a la `estancia_media` (cortes 2 y 4 días; `Sin dato` solo si no hay estancia media) |
| Estancia media incoherente | Informada sin viajeros o pernoctaciones válidos, o distinta de `pernoctaciones / viajeros` en más de 0,02 |

Una estancia media superior a 30 días **no** es motivo de descarte. Los valores NULL tampoco incumplen ninguna regla por sí solos: una fila sin viajeros ni pernoctaciones se conserva (véase «Valores ausentes» en 5.6).

#### Rama de control de totales

`Leer control_totales` (Text file input) lee los ficheros `data/clean/control_totales_*.csv` que escriben T10 a T13 (fichero no obligatorio) y `Contar descuadres INE` (Group by) cuenta sus filas en `n_totales`. Cada fila de esos ficheros es un mes donde el total del INE no coincide con ESP + EXT, así que lo esperado es 0.

#### Cierre

| Paso | Qué hace |
|---|---|
| `Juntar controles finales` (Join rows) | Une en una fila los controles de la BD y `n_totales` |
| `Sumar errores residuales` (Formula) | `n = n_huerfanas + n_negativos + n_coherencia + n_estancia + n_grano + n_totales`. No suma `n_volumen` (informativo) ni `n_eliminadas` (filas ya eliminadas) |
| `Log final T40` (Write to log) | Escribe el resumen en el registro de ejecución |
| `Informe final CSV` | Escribe `data/clean/informe_t40.csv` con los nueve contadores |
| `¿Quedan errores?` (Filter rows) | `n > 0`: va a `Abortar si hay errores residuales` (Abort, el job falla y no llega a *Success*); si no, a `Validación terminada` |

**Controles tras la depuración** (columnas de `informe_t40.csv`):

| Campo | Qué cuenta | Esperado |
|---|---|---|
| `n_huerfanas` | Filas con alguna clave sin dimensión | 0 |
| `n_negativos` | Filas con viajeros o pernoctaciones negativos | 0 |
| `n_coherencia` | Pernoctaciones menores que viajeros, o positivas con cero viajeros | 0 |
| `n_estancia` | Estancia media menor que 1; **mayor que 30 sin marca de atípico** (control cruzado con T10 a T13); nivel de estancia incoherente; o estancia que no cuadra con pernoctaciones/viajeros | 0 |
| `n_grano` | Combinaciones (mes, CCAA, tipo, origen) repetidas | 0 |
| `n_volumen` | `\|filas de dim_tiempo − 120\| + \|filas de dim_ccaa − 19\| + \|filas de fact_ocupacion − 18.240\|`: distancia al grano completo (4 tipos × 19 CCAA × 120 meses × 2 orígenes) | Informativo: coincide con las filas eliminadas |
| `n_totales` | Meses donde total ≠ ESP + EXT | 0 |
| `n` | Suma de errores residuales | 0 |
| `n_eliminadas` | Filas eliminadas en esta ejecución | Informativo |

El control `n_estancia` comprueba también que T10 a T13 han marcado todas las estancias de más de 30 días: si alguna quedara sin marcar, T40 abortaría.

#### Resultado de la ejecución completa

| Dato | Valor |
|---|---|
| Filas leídas de `fact_ocupacion` | 18.240 |
| Filas eliminadas (registradas en `t40_filas_eliminadas.csv`) | 2 |
| Filas que quedan | 18.238 |
| `n_huerfanas`, `n_negativos`, `n_coherencia`, `n_estancia`, `n_grano`, `n_totales`, `n` | 0 |
| `n_volumen`, `n_eliminadas` | 2 (informativos) |

Las dos filas eliminadas son residentes en el extranjero y suman 320 viajeros y 185 pernoctaciones (el 0,011 % de las filas):

| Alojamiento | Mes | Viajeros | Pernoctaciones |
|---|---|---|---|
| Hotel | enero de 2021 | 109 | 101 |
| Camping | enero de 2023 | 211 | 84 |

```sql
-- Filas que quedan: esperado 18238
SELECT COUNT(*) FROM turismo_dw.fact_ocupacion;

-- Estancias de más de 30 días sin marcar como atípicas: esperado 0
SELECT COUNT(*) FROM turismo_dw.fact_ocupacion
WHERE estancia_media > 30 AND calidad_key NOT IN (3, 4);
```

#### Por qué las estancias de más de 30 días se marcan y no se eliminan

**1. Qué mide `estancia_media`.** Es el cociente `pernoctaciones / viajeros` de cada fila, es decir, de un mes, una CCAA, un tipo de alojamiento y un origen. Según la metodología del INE, las pernoctaciones cuentan las noches de **todos** los alojados en el mes, mientras que los viajeros son los **entrados** en ese mes; el propio INE presenta la estancia media como una aproximación. Si un viajero entra en diciembre y se queda hasta febrero, sus noches de enero cuentan como pernoctaciones de enero, pero no como viajero de enero. Por eso el cociente puede superar los 30 días sin que ningún dato sea erróneo: lo que se distorsiona es el indicador derivado, no `viajeros` ni `pernoctaciones`.

**2. Lo que muestran los datos.**

- *Aritmética.* Canarias, camping, julio de 2020, residentes en el extranjero: 4 viajeros y 4.150 pernoctaciones. Cuatro personas generan como mucho unas 124 noches en un mes; el resto son de huéspedes que entraron antes.
- *Estacionalidad* (interpretación, no comprobada con otra fuente). Las estancias largas se concentran en los meses de invierno en la Región de Murcia y la Comunitat Valenciana, lo que encaja con estancias largas que cruzan de un mes a otro.
- *No son outliers.* De las 55 filas con estancia superior a 30 días, 47 son de camping de residentes en el extranjero en tres CCAA. Su z-score (desviaciones respecto a la media de su serie) es:

| CCAA | Filas | z mínimo | z máximo |
|---|---|---|---|
| Canarias | 27 | −1,30 | 0,45 |
| Comunitat Valenciana | 7 | −2,74 | −1,37 |
| Región de Murcia | 13 | −1,40 | 1,56 |

Ninguna supera \|z\| = 3 y solo una supera 2: son meses normales de sus series, en muchos casos por debajo de la media. Las 8 filas restantes (apartamentos y turismo rural) no se han evaluado de este modo.

- *Peso de cada fila.* Cada fila es una CCAA concreta en un mes concreto, no el total de España. Pesa mucho porque esas series son grandes: en los meses de invierno afectados, el camping de la Comunitat Valenciana con residentes en el extranjero suma entre 190.000 y 263.000 pernoctaciones al mes. Y en las CCAA pequeñas, pocas filas bastan para alterar el total anual.

**3. Alternativa descartada: eliminar las filas con estancia media superior a 30 días.** Afectaría a 55 filas, con 62.766 viajeros y 2.620.965 pernoctaciones. Al ser datos válidos del INE, se infravaloraría la demanda, sobre todo la de residentes en el extranjero. Estas son las pernoctaciones de camping (todos los orígenes) que se perderían, calculadas sobre `fact_ocupacion`:

| Año | CCAA | Pernoctaciones | Sin las filas > 30 días | % perdido |
|---|---|---|---|---|
| 2025 | Canarias | 100.426 | 66.687 | 33,6 |
| 2016 | Región de Murcia | 1.144.824 | 816.430 | 28,7 |
| 2021 | Canarias | 86.118 | 63.862 | 25,8 |
| 2017 | Región de Murcia | 1.173.170 | 966.560 | 17,6 |
| 2021 | Comunitat Valenciana | 7.492.907 | 6.579.202 | 12,2 |
| 2020 | Comunitat Valenciana | 5.157.451 | 4.580.158 | 11,2 |

```sql
SELECT t.anio, c.codigo_ine, c.nombre,
       SUM(f.pernoctaciones) AS pern_con_todas,
       SUM(CASE WHEN f.estancia_media > 30 THEN 0 ELSE f.pernoctaciones END) AS pern_sin_largas,
       ROUND(100 * (1 - SUM(CASE WHEN f.estancia_media > 30 THEN 0 ELSE f.pernoctaciones END)
                        / SUM(f.pernoctaciones)), 1) AS pct_perdido
FROM fact_ocupacion f
JOIN dim_tiempo t ON t.tiempo_key = f.tiempo_key
JOIN dim_ccaa c ON c.ccaa_key = f.ccaa_key
JOIN dim_tipo_alojamiento a ON a.tipo_key = f.tipo_key
WHERE a.codigo = 'CAM'
GROUP BY t.anio, c.codigo_ine, c.nombre
HAVING pct_perdido > 0
ORDER BY pct_perdido DESC;
```

**Decisión.** Las estancias de más de 30 días se **marcan** (`calidad_key` 3 o 4) y se conservan; T40 elimina solo lo imposible. Así los análisis pueden incluirlas o excluirlas con `WHERE q.es_atipico = 0`, y las pernoctaciones y los viajeros del INE se mantienen íntegros. Limitación: `dim_calidad_dato` no distingue qué criterio ha marcado un valor como atípico (z-score o estancia superior a 30 días); se puede recuperar con `estancia_media > 30`.

### 5.8 J00_carga.kjb

**Fichero:** `kettle/J00_carga.kjb`. Orquesta todo el ETL: deja el almacén vacío, carga las dimensiones, carga las cuatro encuestas y valida. Como borra antes de cargar, se puede repetir tantas veces como haga falta.

```
START → SQL (limpieza) → T01 → T02 → T10 → T11 → T12 → T13 → T40 → Success
```

![Job J00_carga en Spoon, ejecutado](docs/J00_carga.png)

| Entrada | Qué hace |
|---|---|
| `START` | Inicio manual (sin planificación) |
| `SQL (limpieza)` | Sobre `turismo_dw`: `DELETE FROM fact_ocupacion; DELETE FROM dim_ccaa; DELETE FROM dim_tiempo;`. Primero los hechos y luego las dimensiones, por las claves ajenas. Sin `WHERE`: el modo seguro es un ajuste de MySQL Workbench y no afecta a PDI. Las cuatro dimensiones pequeñas no se vacían |
| `T01_dim_tiempo`, `T02_dim_ccaa` | Cargan las dimensiones. Van antes que los hechos porque estos llevan claves ajenas |
| `T10_eoh` a `T13_eotr` | Cargan los hechos. Reciben `ID_TABLA` y `COD_TIPO` desde el job (67190/HOT, 67191/APT, 67192/CAM, 67193/RUR) |
| `T40_validacion` | Valida y depura (5.7). Si quedan errores, aborta |
| `Success` | Fin correcto |

**Parámetros:** T10 a T13 reciben `COD_TIPO` e `ID_TABLA`; T01 y T02 no tienen. Todas las transformaciones se localizan con `${Internal.Job.Filename.Directory}/<nombre>.ktr`, de modo que el repositorio funciona en cualquier ordenador. Nivel de registro: *Basic*.

**Control de errores:** `START → SQL` es incondicional; el resto de saltos son *Follow when result is true*. Si una transformación falla (o T40 aborta), el job se detiene en ese punto y no llega a *Success*, con lo que nunca se da por buena una carga incompleta.

**Resultado de la ejecución completa:**

| Entrada | Resultado |
|---|---|
| `T01_dim_tiempo` | 120 filas |
| `T02_dim_ccaa` | 19 filas |
| `T10_eoh`, `T11_eoap`, `T12_eoac`, `T13_eotr` | 4.560 filas cada una (18.240 en total), sin errores |
| `T40_validacion` | 2 filas eliminadas, 0 errores residuales (18.238 filas en `fact_ocupacion`) |
| `Success` | Alcanzado |

Ejecución:

```bash
./kitchen.sh -file=kettle/J00_carga.kjb -level:Basic          # Linux
data-integration\Kitchen.bat /file:kettle\J00_carga.kjb /level:Basic   # Windows
```

### 5.9 Cumplimiento de los requisitos del apartado

| Requisito | Cómo se cubre |
|---|---|
| Conectar con fuentes diversas | CSV y ZIP (INE), CSV de Wikidata MySQL (lookups y validación) |
| Fusión de varias fuentes | *Stream lookup* y *Join rows*: códigos, Wikidata y población (T02); ocupación y control de totales (T10 a T13) |
| Seleccionar, filtrar, ordenar | *Select values*, *Filter rows*, *Sort rows* |
| Corregir errores | Eliminación del BOM, conciliación de nombres de CCAA con su código, `..` convertido en NULL, tipos y formatos numéricos |
| Valores que faltan | Componente ausente recuperado por diferencia; hueco aislado imputado con la media de los vecinos; huecos largos en NULL; siempre marcado |
| Reducir redundancia | Se descartan `Total Nacional`, las provincias y el total de residencia (se usa solo como control); *Unique rows*, claves únicas y eliminación en T40 de registros imposibles |
| Ingeniería de características | **Splitting** (periodo a año y mes), variable derivada `estancia_media`, `temporada` y **Binning** (`nivel_estancia`, `nivel_poblacion`, `nivel_patrimonio`) |
| Enriquecer | Wikidata (QID, coordenadas, BIC) y población de referencia INE |
| Outliers | Dos criterios: z-score por CCAA, tipo y origen, y estancia media superior a 30 días. El registro se marca (`calidad_key` 3 o 4) y se conserva |
| Validar | T40 (siete reglas de coherencia con CSV de descartes, controles finales, informe `informe_t40.csv` y aborto si quedan errores) y la rama de control de totales de T10 a T13 |
| Flujo de trabajo completo | `J00_carga.kjb`: limpieza, dimensiones, cuatro encuestas y validación, con control de errores en cada salto |

### 5.10 Reglas de PDI que condicionan el diseño

- Los pasos de una transformación **se ejecutan en paralelo** y sin orden garantizado; el orden lo impone el job.
- Todas las filas que llegan a un mismo paso deben tener la misma estructura (nombres, tipos y orden de campos).
- Una cadena vacía se trata como NULL por defecto.
- *Row denormaliser*, *Unique rows* y *Merge join* necesitan datos **ordenados** por las claves.
- *Text file input* lee los campos **por posición**, por eso la EOH (8 columnas) y el resto (7) tienen transformaciones distintas.
- Un único *Table output* por tabla de destino.

---
## 6. Apartado 5: Transformación y enriquecimiento semántico de datos
[Volver al Índice](#índice)

En esta última fase del proyecto se realiza una transformación de los datos almacenados en el almacén de datos `turismo_dw` a un modelo semántico basado en RDF (*Resource Description Framework*). El objetivo es facilitar la interoperabilidad, reutilización y vinculación de nuestros datos con repositorios externos de conocimiento.

### 6.1. Selección de los datos

Para realizar esta transformación se utiliza la vista `v_ocupacion_anual_ccaa`, junto con la dimensión `dim_ccaa`, obteniendo los datos de ocupación turística anual de cada comunidad y ciudad autónoma durante el periodo 2016–2025.

Mediante una consulta SQL se extraen los siguientes datos y se almacenan en el fichero `turismo.csv`:

- Nombre de la comunidad autónoma.
- Código ISO.
- Identificador de Wikidata.
- Latitud y longitud.
- Año.
- Número de viajeros.
- Número de pernoctaciones.

La consulta SQL utilizada es la siguiente:

```sql
SELECT
    c.nombre,
    c.codigo_iso,
    c.wikidata_qid,
    c.latitud,
    c.longitud,
    v.anio,
    v.viajeros,
    v.pernoctaciones
FROM turismo_dw.v_ocupacion_anual_ccaa v
JOIN turismo_dw.dim_ccaa c
    ON v.ccaa_key = c.ccaa_key
ORDER BY c.nombre, v.anio;
```

Se ha decidido trabajar con los datos agregados anualmente para simplificar el modelado semántico sin renunciar a la posibilidad de estudiar la evolución temporal del turismo en España.

### 6.2. Modelado semántico

Para representar la información se utiliza la ontología [Schema.org](https://schema.org/), seleccionando las clases y propiedades que mejor se adaptan a la naturaleza de nuestros datos.

#### Clases utilizadas

| Clase | Descripción |
|---|---|
| `schema:AdministrativeArea` | Representación de las comunidades y ciudades autónomas. |
| `schema:GeoCoordinates` | Representación de las coordenadas geográficas de cada territorio. |
| `schema:Observation` | Representación de las observaciones estadísticas de viajeros y pernoctaciones. |

#### Propiedades utilizadas

| Propiedad | Finalidad |
|---|---|
| `rdf:type` | Definir la clase de cada recurso. |
| `schema:name` | Almacenar el nombre del territorio. |
| `schema:identifier` | Almacenar el código ISO. |
| `schema:geo` | Relacionar un territorio con sus coordenadas. |
| `schema:latitude` | Representar la latitud. |
| `schema:longitude` | Representar la longitud. |
| `schema:observationAbout` | Relacionar una observación con su territorio. |
| `schema:observationDate` | Indicar la fecha de referencia de la observación. |
| `schema:observationPeriod` | Indicar la duración del periodo observado. |
| `schema:variableMeasured` | Identificar la variable medida. |
| `schema:value` | Almacenar el valor de la observación. |
| `owl:sameAs` | Vincular los recursos propios con Wikidata. |

### 6.3. Transformación a RDF

La transformación se realiza mediante Python en un Jupyter Notebook, utilizando las siguientes bibliotecas:

- **Pandas:** lectura y tratamiento de los datos del fichero CSV.
- **RDFLib:** creación, manipulación y exportación del grafo RDF.

Se recorren los registros del fichero CSV para generar tripletas RDF de la forma sujeto-predicado-objeto. Cada recurso dispone de una URI única que permite identificarlo y relacionarlo con otros recursos del grafo.

El proceso de transformación se divide en las siguientes etapas:

1. Lectura de los datos del fichero `turismo.csv`.
2. Creación del grafo RDF y definición de los espacios de nombres.
3. Generación de los recursos correspondientes a las comunidades y ciudades autónomas.
4. Generación de los recursos correspondientes a las coordenadas geográficas.
5. Vinculación de los territorios con sus correspondientes entidades de Wikidata.
6. Generación de las observaciones estadísticas de viajeros y pernoctaciones.
7. Exportación del grafo RDF a un fichero en formato Turtle.

Por cada territorio se genera un recurso de tipo `AdministrativeArea` y otro de tipo `GeoCoordinates`. Además, por cada combinación de territorio y año se generan dos observaciones estadísticas, correspondientes al número de viajeros y pernoctaciones, siempre que los valores estén disponibles.

Todas las observaciones de un mismo territorio se relacionan con el mismo recurso geográfico, evitando duplicar su descripción.

Para identificar de forma única cada observación, su URI incluye el código ISO del territorio, el año y la variable medida. Por ejemplo:

- `https://example.org/turismo/observacion/ES-AN/2025/viajeros`
- `https://example.org/turismo/observacion/ES-AN/2025/pernoctaciones`

Se utiliza `example.org` como espacio de nombres provisional para identificar los recursos propios del proyecto.

Finalmente, el grafo generado se exporta al fichero `turismo.ttl` en formato Turtle.

### 6.4. Enriquecimiento con Wikidata

Se aprovechan los identificadores de Wikidata obtenidos durante la fase de adquisición de datos para establecer relaciones entre los recursos generados y sus correspondientes entidades externas.

Para ello se utiliza la propiedad `owl:sameAs`, que indica que dos identificadores hacen referencia a la misma entidad.

Por ejemplo, el recurso correspondiente a Andalucía se vincula con la entidad `Q5783` de Wikidata mediante la siguiente tripleta:

```turtle
<https://example.org/turismo/ccaa/ES-AN>
    owl:sameAs <http://www.wikidata.org/entity/Q5783> .
```

De esta forma, los datos de nuestro proyecto dejan de estar aislados y quedan vinculados a un repositorio externo de conocimiento, siguiendo los principios de Linked Data.

Este enriquecimiento permite:

- Facilitar la interoperabilidad con otros conjuntos de datos.
- Identificar inequívocamente las comunidades y ciudades autónomas.
- Facilitar la recuperación de información adicional sobre los territorios.
- Favorecer la reutilización de los datos en otros proyectos.
- Permitir futuras consultas que combinen nuestros datos con información de Wikidata.

No es necesario realizar nuevas peticiones a Wikidata durante esta fase, puesto que los identificadores de los territorios ya fueron recuperados durante la fase de adquisición de datos.

### 6.5. Validación y exploración de los datos

Una vez realizada la transformación, se utiliza el Jupyter Notebook `comprobacion_SPARQL.ipynb` para comprobar y explorar los datos generados.

En primer lugar, se carga el fichero `turismo.ttl` mediante la biblioteca RDFLib, recuperando el grafo RDF generado durante la fase anterior.

Posteriormente, se realizan diversas consultas mediante SPARQL con el objetivo de comprobar la estructura y el contenido del grafo.

#### Comprobaciones realizadas

- **Número de clases:** se obtiene el número de clases distintas utilizadas para representar los recursos del grafo.
- **Clases utilizadas:** se identifican las clases empleadas durante el modelado semántico.
- **Número de propiedades:** se obtiene el número de predicados distintos presentes en las tripletas RDF.
- **Propiedades utilizadas:** se enumeran las propiedades utilizadas para describir y relacionar los recursos.
- **Número de relaciones `owl:sameAs`:** se contabilizan las entidades externas distintas referenciadas mediante esta propiedad.
- **Relaciones `owl:sameAs` utilizadas:** se recuperan los identificadores URI de Wikidata con los que se han vinculado los recursos propios.
- **Número de tripletas:** se contabiliza el número total de tripletas que componen el grafo RDF.
- **Número de áreas administrativas:** se comprueba el número de recursos pertenecientes a la clase `schema:AdministrativeArea`.
- **Áreas administrativas utilizadas:** se recuperan las URI de las comunidades y ciudades autónomas representadas en el grafo.

Por ejemplo, para obtener el número de clases diferentes utilizadas se ejecuta la siguiente consulta SPARQL:

```sparql
SELECT (COUNT(DISTINCT ?class) AS ?classes)
WHERE {
    ?s a ?class .
}
```

#### Resultados de la validación

Tras ejecutar las consultas SPARQL, se han obtenido los siguientes resultados:

| Indicador | Resultado |
|---|---:|
| Número de clases distintas | 3 |
| Número de propiedades distintas | 12 |
| Número de entidades de Wikidata referenciadas mediante `owl:sameAs` | 19 |
| Número de tripletas RDF | 2432 |
| Número de áreas administrativas | 19 |

Las tres clases identificadas coinciden con las seleccionadas durante la fase de modelado semántico:

- `schema:AdministrativeArea`
- `schema:GeoCoordinates`
- `schema:Observation`

Los resultados obtenidos son coherentes con el diseño semántico planteado. Se han representado las 19 comunidades y ciudades autónomas de España y se han obtenido 19 referencias distintas a entidades de Wikidata.

#### Exploración de los datos

Además de las comprobaciones anteriores, se realiza una consulta SPARQL para recuperar las observaciones correspondientes al número de pernoctaciones de las comunidades y ciudades autónomas.

```sparql
PREFIX schema: <https://schema.org/>

SELECT ?comunidad ?pernoctaciones
WHERE {
    ?observacion a schema:Observation ;
        schema:variableMeasured "pernoctaciones" ;
        schema:observationAbout ?ccaa ;
        schema:value ?pernoctaciones .

    ?ccaa schema:name ?comunidad .
}
ORDER BY DESC(?pernoctaciones)
```

Esta consulta recupera las observaciones de tipo `schema:Observation` cuya variable medida es el número de pernoctaciones. Mediante la propiedad `schema:observationAbout`, se relaciona cada observación con su correspondiente área administrativa y se recupera su nombre mediante `schema:name`.

Los resultados se ordenan de forma descendente según el número de pernoctaciones y se almacenan en un DataFrame de Pandas para facilitar su visualización.

Se obtienen un total de 190 registros, correspondientes a las observaciones anuales de pernoctaciones de los 19 territorios durante el periodo 2016–2025. Aunque las observaciones pertenecen a distintos años, la consulta no recupera explícitamente el año de cada una.

Esta consulta permite demostrar la utilidad de la transformación semántica, ya que es posible recuperar y relacionar información turística directamente desde el grafo RDF sin necesidad de acceder al almacén de datos relacional.

En definitiva, esta fase permite comprobar la coherencia estructural del grafo generado, verificar la presencia de las referencias a Wikidata y demostrar la posibilidad de explotar los datos mediante consultas SPARQL.

---

## 7. Apartado 6: Visualizaciones
[Volver al Índice](#índice)

En esta fase se desarrollan las visualizaciones necesarias para responder a las tres preguntas de investigación del proyecto indicadas en [Apartado 1](#2-apartado-1-temática-problema-y-objetivos) a partir de los datos almacenados en `turismo_dw`.

### 7.1. Enfoque visual y arquitectura modular

Para la generación de las visualizaciones, hemos decidido fijar un enfoque de interactividad, principalmente, permitirnos ver la evolución año por año y poder analizar de manera más precisa gracias a incrustar valores exactos a los gráficos sin saturarlos visualmente con una gran cantidad de datos. Además, para evitar tener un script que se encargue de todo, se ha decidido separar todos los archivos necesarios (Consulta SQL, Script Python y HTML final) para cada visualización.

Debido a este enfoque complejo, no es posible usar librerias simples como **Matplotlib** ya que nos daría gráficos estáticos, por tanto hemos decidido utilizar la herramienta **Plotly** (`plotly.express` y `plotly.graph_objects`), que junto a su integración con Python, hemos podido generar archivos `.html` que contienen la arquitectura necesaria para todos nuestros requisitos. En cuanto a la modularidad, cada consulta solicita los datos necesarios para su visualización, cada script tiene sus funciones de cargado y procesado de datos y generación de gráficos.

Esta solución ofrece:

- **Interactividad nativa:** cuadros emergentes (*hover*) con cifras exactas e indicadores derivados al situar el cursor sobre cada territorio o categoría.
- **Dimensión temporal completa (2016-2025):** controles deslizantes (`animation_frame="anio"`) y series históricas con escalas fijas (`range_x`, `range_y`, `range_color`) para evitar distorsiones visuales al cambiar de año.
- **Modularidad y baja complejidad:** cada pregunta se resuelve mediante un flujo especifico compuesto de una consulta SQL (dentro de `sql/`) y un script de Python (dentro de `scripts/`) que desembocan a uno o más archivos `.html` con las visualizaciones buscadas (dentro de `docs/visualizations/`).

| Pregunta | Consulta SQL | Script Python | Tipo de visualización | Salida generada |
|---|---|---|---|---|
| **P1** | `script_p1_alojamientos.sql` | `visualizacion_p1.py` | Barras horizontales apiladas + Áreas apiladas con desplegable por CCAA | `p1_distribucion_ccaa.html` `p1_evolucion_temporal.html` |
| **P2** | `script_mapa_coropletico.sql` | `mapa_coropletico_w.py` | Mapa coroplético interactivo por año | `mapa_totales.html` `mapa_nacionales.html` `mapa_extranjeros.html` |
| **P3**  | `script_p3_patrimonio.sql` | `visualización_p3.py` | Gráfico de burbujas multidimensional | `p3_poblacion_patrimonio.html` |

> **Criterio sobre la calidad de los datos en las visualizaciones:** Las consultas SQL obtienen todos las filas válidas, sin importar `dim_calidad_dato`, por tanto conservamos todos los valores considerados válidos (los inválidos han sido borrados en T40)

---

### 7.2. P1: Distribución y evolución de la demanda por CCAA y tipo de alojamiento

#### Decisiones metodológicas
1. **Elección de `pernoctaciones` como métrica principal:** aunque registramos `viajeros` y `pernoctaciones`, para las barras y áreas apiladas hemos decidido seleccionar `pernoctaciones` ya que si un mismo viajero se aloja en dos tipos de alojamiento diferentes el INE lo contabiliza como dos viajeros, mientras que las pernoscationes son siempre aditivas y reflejan la demanda real turística, aun así, en los _hover_ también se añade `viajeros` y `estancia_media`.
2. **Separación en dos gráficas complementarias:** combinar simultáneamente 19 territorios, 4 tipos de alojamiento y 10 años en un único gráfico provocaría saturación visual, por ello, se ha dividido en dos vistas especializadas:
   - **Gráfico 1 (`p1_distribucion_ccaa.html`):** barras horizontales apiladas (`px.bar`) con las CCAA ordenadas por volumen en 2025 y selector de año (2016–2025), orientado a comparar el ranking territorial y la especialización por alojamiento.
   - **Gráfico 2 (`p1_evolucion_temporal.html`):** áreas apiladas (`go.Scatter` con `stackgroup="one"`) a lo largo de 2016–2025 con un menú desplegable (`updatemenus`) que permite alternar entre **Total España** y cada una de las 19 CCAA, orientado a ver la evolución a lo largo del tiempo del turísmo en una CCAA específica o en todo el territorio español.
3. **Tratamiento de datos sin publicación oficial:** Ceuta (`ccaa_key = 18`) y Melilla (`ccaa_key = 19`) presentan `NULL` en los alojamientos extrahoteleros (`APT`, `CAM`, `RUR`) al no ser publicados por el INE. En Python se asignas a `0` únicamente a efectos de representación gráfica apilada, evitando divisiones por cero al calcular la estancia media.

#### Consulta SQL (`sql/script_p1_alojamientos.sql`)

```sql
SELECT
    tiempo_key DIV 100 AS anio,
    ccaa_key,
    tipo_key,
    SUM(pernoctaciones) AS total_pernoctaciones,
    SUM(viajeros) AS total_viajeros
FROM fact_ocupacion
GROUP BY tiempo_key DIV 100, ccaa_key, tipo_key
ORDER BY anio, ccaa_key, tipo_key;
```
La consulta devuelve **760 filas** (10 años $\times$ 19 territorios $\times$ 4 tipos de alojamiento), a partir de las cuales `visualizacion_p1.py` calcula también el agregado nacional (*Total España*) para el desplegable de evolución temporal.

#### Ejemplo visualización `p1_distribucion_ccaa.html` (2025)

![Pernoctaciones por CCAA en 2025](docs/visualizations/pernoctaciones_por_ccaa_2025.png)

### Ejemplo visualización `p1_evolucion_temporal.html`

![Evolución temporal del turísmo en toda España en 2025](docs/visualizations/evolucion_total_2025.png)


---

### 7.3. P2: Distribución territorial y procedencia de los viajeros

#### Diseño cartográfico

Para analizar el peso de los viajeros residentes en España frente a los residentes en el extranjero por territorio, se ha utilizado un mapa coroplético inicial hacia una versión interactiva con `px.choropleth`:

- **Conciliación geográfica:** las claves `ccaa_key` del almacén y los polígonos administrativos se normalizan a códigos **ISO** (`ES-AN`, `ES-CT`, etc.), agrupando Ceuta y Melilla (`ES-CEML`) cuando la capa cartográfica las representa conjuntamente. Para facilitar la lectura visual en un único encuadre, la geometría de **Canarias (`ES-CN`)** se traslada mediante `shapely.affinity.translate` (`xoff=6.5, yoff=5.5`) a un recuadro próximo a la península.
- **Parametrización por origen (`ORIGEN`):** el script permite generar con la misma estructura mapas independientes para el total de viajeros (`ORIGEN = None`), residentes en España (`ORIGEN = 1`) y residentes en el extranjero (`ORIGEN = 2`).
- **Escala común:** el rango cromático (`YlOrRd`) se fija entre el mínimo y el máximo global de toda la serie 2016–2025 (`range_color=[vmin, vmax]`), permitiendo observar tanto el reparto de turístas como la caída generalizada de 2020–2021.

#### Consulta SQL (`sql/script_mapa_coropletico.sql`)

```sql
SELECT
    tiempo_key DIV 100 AS anio,
    ccaa_key,
    origen_key,
    SUM(viajeros) AS total_viajeros
FROM fact_ocupacion
GROUP BY tiempo_key DIV 100, ccaa_key, origen_key
ORDER BY anio, ccaa_key, origen_key;
```
La consulta devuelve **380 filas** (10 años $\times$ 19 territorios $\times$ 2 tipos de viajero).

#### Ejemplo `mapa_extranjeros.html` (2016 vs 2025) 

![Evolución 2016 vs 2025 turístas extranjeros por CCAA](docs/visualizations/Extranjeros_comparacion_mapa_coropletico.png)

---

### 7.4. P3: Relación entre actividad turística, población y patrimonio cultural

#### Selección del gráfico y codificación visual

Aunque inicialmente las gráficas de P1 intregrarían los datos para responder P3, se ha decidido generar un flujo separado, en primer lugar, para seguir la misma metodología en todos los casos y en segundo lugar, porqué no hemos conseguido encontrar una distribución visual que permita tantos datos sin una saturación visual o muchas subgráficas.

Por tanto, se optó por un **gráfico de burbujas interactivo (`px.scatter`)** por su capacidad para integrar las dimensiones de manera efectiva y visualmente agradable:

- **Eje X:** población de referencia (`habitantes_ref`).
- **Eje Y:** actividad turística medida en `total_pernoctaciones`.
- **Tamaño de burbuja:** número de Bienes de Interés Cultural (`n_bic`).
- **Color:** categoría patrimonial (`nivel_patrimonio`: `Alto`, `Medio`, `Bajo`).
- **Indicador contextual en *hover*:** además de los valores absolutos y `total_viajeros`, se calcula la **presión turística** (`total_pernoctaciones / habitantes_ref`) para normalizar el impacto turístico respecto al tamaño demográfico.

#### Consulta SQL (`sql/script_p3_patrimonio.sql`)

```sql
SELECT
    f.tiempo_key DIV 100 AS anio,
    c.ccaa_key,
    c.codigo_iso,
    c.nombre AS comunidad,
    c.habitantes_ref,
    c.poblacion_fecha_ref,
    c.nivel_poblacion,
    c.n_bic,
    c.nivel_patrimonio,
    SUM(f.pernoctaciones) AS total_pernoctaciones,
    SUM(f.viajeros) AS total_viajeros
FROM fact_ocupacion f
INNER JOIN dim_ccaa c ON f.ccaa_key = c.ccaa_key
GROUP BY
    f.tiempo_key DIV 100,
    c.ccaa_key,
    c.codigo_iso,
    c.nombre,
    c.habitantes_ref,
    c.poblacion_fecha_ref,
    c.nivel_poblacion,
    c.n_bic,
    c.nivel_patrimonio
ORDER BY anio, c.ccaa_key;
```
La consulta devuelve **190 filas** (10 años $\times$ 19 territorios), a partir de las cuales `visualizacion_p3.py` calcula también la presión turística (pernoctaciones por habitante).

#### Ejemplo visualización `p3_poblacion_patrimonio.html` (2025)

![Relación entre actividar turística, población y patrimonio cultural por CCAA en 2025](docs/visualizations/poblacion_patrimonio.png)

---

## 8. Estructura del repositorio
[Volver al Índice](#índice)

```
.
├── README.md
├── LICENSE
├── requirements.txt     # Dependencias para los scripts de Python
├── data/
│   ├── raw/             # descargas originales + ccaa_codigos.csv + registro de descargas
│   └── clean/           # CSV limpios generados por el ETL
├── docs/
│   ├── visualizations/ # mapas y gráficas (apartado 6)
│   ├── diseno_conceptual.drawio · .drawio.svg · .drawio.png
│   ├── diseno_logico.drawio · .drawio.svg · .drawio.png
│   ├── almacen_turismo.mwb                       # modelo de MySQL Workbench
│   └── almacen_turismo_fisico_completo.png · .svg · .pdf  # diagrama EER exportado
├── scripts/
│   ├── descargar_fuentes.py   # descarga INE y Wikidata
│   ├── preparar_geometrias.py # shapefiles CNIG → data/clean/ccaa.geojson
│   ├── mapa_coropletico_w.py  # creación mapa coropletico para P2
│   ├── visualizacion_p1.py    # creación gráficas para P1
│   └── visualización_p3.py    # creación gráficas para P3
├── report/
│   └── memoria.tex · .sty · .pdf
├── sql/
│   ├── 01_crear_almacen_turismo.sql
│   ├── script_p1_alojamientos.sql
│   ├── script_p3_patrimonio.sql
│   └── script_mapa_coropletico.sql
├── kettle/
│   ├── T01_dim_tiempo.ktr
│   ├── T02_dim_ccaa.ktr
│   ├── T10_eoh.ktr · T11_eoap.ktr · T12_eoac.ktr · T13_eotr.ktr
│   ├── T40_validacion.ktr
│   └── J00_carga.kjb
└── rdf/                 # tripletas schema.org (apartado 5)
    ├── transformar_datos.ipynb
    ├── comprobacion_SPARQL.ipynb
    └── turismo.ttl
```

---

## 9. Cómo reproducir el trabajo
[Volver al Índice](#índice)

**Requisitos:**
- [Pentaho Data Integration (Community Edition)](https://pentaho-public.atlassian.net/wiki/spaces/COM/overview?mode=global) y la versión de Java que exija.
- MySQL 8 y MySQL Workbench.
- Python 3.8 o superior. Se necesita descargar las dependencias usando `pip install -r requirements.txt`.
- Conector JDBC de MySQL (`mysql-connector-j-*.jar`) copiado en `data-integration/lib` (reiniciar Spoon).

**Pasos:**

1. **Crear el almacén.** Ejecutar `sql/01_crear_almacen_turismo.sql` en MySQL Workbench.
2. **Configurar la conexión en Pentaho.** *View → Database connections → New*: tipo MySQL, acceso Native (JDBC), host `localhost`, puerto `3306`, base de datos `turismo_dw`, usuario y contraseña. Pulsar **Test**.
3. **Obtener los datos**: ejecutar `python scripts/descargar_fuentes.py`, descargar a mano el shapefile del CNIG (copiando las dos capas autonómicas a `data/raw/cnig/`) y ejecutar `python scripts/preparar_geometrias.py`, según la sección [Cómo obtener los datos](#cómo-obtener-los-datos).
4. **Ejecutar el job completo**, desde Spoon o por línea de comandos:

```bash
./kitchen.sh -file=kettle/J00_carga.kjb -level:Basic
```

5. **Comprobar la carga** con los resultados de `T40_validacion.ktr` o con consultas sobre el almacén, por ejemplo:

```sql
SELECT t.anio, c.nombre, SUM(f.pernoctaciones) AS pernoctaciones
FROM v_ocupacion_total f
JOIN dim_tiempo t ON t.tiempo_key = f.tiempo_key
JOIN dim_ccaa   c ON c.ccaa_key   = f.ccaa_key
GROUP BY t.anio, c.nombre
ORDER BY t.anio, pernoctaciones DESC;
```

---

## 10. Estado del proyecto
[Volver al Índice](#índice)

- [x] **Apartado 1:** temática, problema, 4W, objetivos, casos de uso y métricas
- [x] **Apartado 2:** necesidades de datos, selección y descarga de todos los datasets
- [x] **Apartado 3:** diseño conceptual, lógico (draw.io) y físico (MySQL Workbench), script SQL ejecutado en MySQL 8 y justificación
- [x] **Apartado 4:** transformaciones T01 a T40 y job J00 de Pentaho, ejecutados y verificados
- [x] **Apartado 5:** transformación a tripletas schema.org y enlace con Wikidata
- [ ] **Apartado 6:** Visualizaciones (mapa coroplético y evolución temporal)
- [ ] **Apartado 7:** memoria (máximo 10 páginas)
- [ ] **Apartado 8:** repositorio final, licencia y referencias
- [ ] **Exposición y defensa:** 18 de diciembre de 2026 (fecha prevista, pendiente de confirmar)

---

## 11. Fuentes y referencias
[Volver al Índice](#índice)

**Estadística oficial**
- INE, [Hostelería y turismo (INEbase)](https://www.ine.es/dyngs/INEbase/es/categoria.htm?c=Estadistica_P&cid=1254735576863)
- INE, [Encuesta de Ocupación Hotelera](https://www.ine.es/jaxiT3/Tabla.htm?t=67190) · [Apartamentos](https://www.ine.es/jaxiT3/Tabla.htm?t=67191) · [Campings](https://www.ine.es/jaxiT3/Tabla.htm?t=67192) · [Turismo rural](https://www.ine.es/jaxiT3/Tabla.htm?t=67193)
- INE, [Estadística Continua de Población](https://ine.es/dynt3/metadatos/es/RespuestaDatos.html?oe=30282)
- [datos.gob.es](https://datos.gob.es/): catálogo nacional de datos abiertos
- INE, [Metodología de la Encuesta de Ocupación en Campings](https://ine.es/dynt3/metadatos/es/RespuestaDatos.html?oper=240)

**Cartografía**
- CNIG/IGN, [Centro de Descargas](https://centrodedescargas.cnig.es/CentroDescargas/index.jsp)
- IGN, [WFS INSPIRE de unidades administrativas](https://www.ign.es/wfs-inspire/unidades-administrativas?request=GetCapabilities&service=WFS)

**Datos enlazados y enriquecimiento**
- [Wikidata Query Service](https://query.wikidata.org/)
- [OpenStreetMap, etiqueta `ref:bic`](https://wiki.openstreetmap.org/wiki/Key:ref:bic) y [Overpass Turbo](https://overpass-turbo.eu/)
- [schema.org](https://schema.org/) (vocabulario del apartado 5)

**Herramientas**
- [Pentaho Community Wiki](https://pentaho-public.atlassian.net/wiki/spaces/COM/overview?mode=global)
- [draw.io](https://www.drawio.com/) y [MySQL Workbench](https://www.mysql.com/products/workbench/)
- [Plotly](https://plotly.com)

**Material de la asignatura:** enunciado de la práctica y presentaciones de Pentaho (introducción y extracción de datos), Adquisición y preparación de datos, Universidad de Alicante.

---

## 12. Licencia
[Volver al Índice](#índice)

El código y la documentación del proyecto se distribuyen bajo licencia **MIT** (véase el fichero [`LICENSE`](LICENSE)).

Los datos proceden de las fuentes citadas en la sección anterior y mantienen las condiciones de uso de cada organismo (INE, CNIG/IGN, Wikidata). Se cita siempre la fuente original.

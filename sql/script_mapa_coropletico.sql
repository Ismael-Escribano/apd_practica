SELECT
    tiempo_key DIV 100 AS anio,
    ccaa_key,
    origen_key,
    SUM(viajeros) AS total_viajeros
FROM fact_ocupacion
GROUP BY tiempo_key DIV 100, ccaa_key, origen_key
ORDER BY anio, ccaa_key, origen_key;
SELECT
    tiempo_key DIV 100 AS anio,
    ccaa_key,
    tipo_key,
    SUM(pernoctaciones) AS total_pernoctaciones,
    SUM(viajeros) AS total_viajeros
FROM fact_ocupacion
GROUP BY tiempo_key DIV 100, ccaa_key, tipo_key
ORDER BY anio, ccaa_key, tipo_key;
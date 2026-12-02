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
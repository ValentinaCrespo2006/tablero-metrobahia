-- MetroBahia | Momento 3 | Rol 3: Gustavo Tapias
-- Consulta parametrizada para psycopg2; ejecutar mediante indicadores.py.
-- NULL = todas las rutas. Periodo: mes calendario completo.
WITH parametros AS (
    SELECT %(mes)s::date AS mes, %(ruta)s::text AS ruta
), limites AS (
    SELECT mes AS inicio, (mes + INTERVAL '1 month')::date AS fin,
           (mes - INTERVAL '1 month')::date AS anterior, ruta
    FROM parametros
), v AS (
    SELECT v.*, e.ruta
    FROM public.validaciones v
    JOIN public.estaciones e USING (cod_estacion)
    CROSS JOIN limites p
    WHERE v.fecha_hora >= p.anterior AND v.fecha_hora < p.fin
      AND (p.ruta IS NULL OR e.ruta = p.ruta)
), vm AS (
    SELECT v.* FROM v CROSS JOIN limites p WHERE fecha_hora >= p.inicio
), d AS (
    SELECT d.* FROM public.despachos d CROSS JOIN limites p
    WHERE d.fecha >= p.inicio AND d.fecha < p.fin
      AND (p.ruta IS NULL OR d.cod_ruta = p.ruta)
), resumen_d AS (
    SELECT SUM(despachos_realizados)::numeric AS realizados,
           SUM(despachos_programados)::numeric AS programados FROM d
), resumen_v AS (
    SELECT COUNT(*)::numeric AS total,
           COUNT(*) FILTER (WHERE EXTRACT(ISODOW FROM fecha_hora) <= 5)::numeric AS habiles,
           COUNT(DISTINCT fecha_hora::date) FILTER (WHERE EXTRACT(ISODOW FROM fecha_hora) <= 5)::numeric AS dias_habiles,
           COUNT(*) FILTER (WHERE tipo_tarjeta IN ('Estudiante','Adulto mayor'))::numeric AS reducidas,
           SUM(valor_pasaje) AS ingreso FROM vm
), previo AS (
    SELECT SUM(valor_pasaje) AS ingreso FROM v CROSS JOIN limites p
    WHERE fecha_hora < p.inicio
), demanda AS (
    SELECT f.franja, COUNT(*)::numeric AS cantidad
    FROM vm JOIN public.franjas f
      ON vm.fecha_hora::time >= f.hora_inicio AND vm.fecha_hora::time < f.hora_fin
    WHERE vm.hora_conocida
    GROUP BY f.franja
), oferta AS (
    -- Solo rutas con estaciones en el catalogo; R3 carece de demanda observable.
    SELECT d.franja, SUM(d.despachos_realizados)::numeric AS realizados
    FROM d WHERE EXISTS (SELECT 1 FROM public.estaciones e WHERE e.ruta = d.cod_ruta)
    GROUP BY d.franja
), resultado AS (
    SELECT 1 AS orden, 'Cumplimiento de despachos (%%)' AS indicador,
           realizados AS numerador, programados AS denominador,
           100 * realizados / NULLIF(programados,0) AS valor FROM resumen_d
    UNION ALL
    SELECT 2, 'Validaciones por dia habil', habiles, dias_habiles,
           habiles / NULLIF(dias_habiles,0) FROM resumen_v
    UNION ALL
    SELECT 3, 'Crecimiento mensual de ingresos (%%)', r.ingreso - a.ingreso, a.ingreso,
           100 * (r.ingreso-a.ingreso)/NULLIF(a.ingreso,0) FROM resumen_v r CROSS JOIN previo a
    UNION ALL
    SELECT 4, 'Deficit diario de despachos', programados-realizados, (p.fin-p.inicio)::numeric,
           (programados-realizados)/NULLIF(p.fin-p.inicio,0) FROM resumen_d CROSS JOIN limites p
    UNION ALL
    SELECT 5, 'Participacion de tarifa reducida (%%)', reducidas, total,
           100*reducidas/NULLIF(total,0) FROM resumen_v
    UNION ALL
    SELECT 5 + ROW_NUMBER() OVER (ORDER BY f.hora_inicio)::int,
           'Presion - ' || f.franja, dem.cantidad, o.realizados,
           dem.cantidad/NULLIF(o.realizados,0)
    FROM public.franjas f LEFT JOIN demanda dem USING(franja) LEFT JOIN oferta o USING(franja)
)
SELECT indicador, numerador, denominador, ROUND(valor,2) AS valor
FROM resultado ORDER BY orden;

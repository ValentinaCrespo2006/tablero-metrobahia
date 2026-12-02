"""Consultas de lectura para filtros y gráficas."""
from contextlib import closing
from persistencia import conectar


def consultar(sql, parametros=()):
    with closing(conectar()) as cn:
        cn.set_session(readonly=True)
        with cn, cn.cursor() as cur:
            cur.execute(sql, parametros)
            return cur.fetchall()


def catalogos():
    meses = consultar('''SELECT DISTINCT date_trunc('month', fecha)::date AS mes
      FROM (SELECT fecha_hora::date AS fecha FROM public.validaciones
      UNION ALL SELECT fecha FROM public.despachos) t ORDER BY mes DESC''')
    rutas = consultar('SELECT cod_ruta, nombre FROM public.rutas ORDER BY cod_ruta')
    return [m[0].isoformat() for m in meses], rutas


def ingresos_historicos(mes, ruta=None):
    return consultar('''SELECT date_trunc('month', v.fecha_hora)::date AS mes,
      SUM(v.valor_pasaje) FROM public.validaciones v JOIN public.estaciones e USING(cod_estacion)
      WHERE v.fecha_hora < (%s::date + interval '1 month')
      AND (%s::text IS NULL OR e.ruta = %s::text)
      GROUP BY 1 ORDER BY 1''', (mes, ruta, ruta))


def detalle_ingresos(mes, ruta=None):
    return consultar('''SELECT v.id_validacion, v.fecha_hora, e.ruta, e.estacion,
        v.tipo_tarjeta, v.valor_pasaje
        FROM public.validaciones v JOIN public.estaciones e USING(cod_estacion)
        WHERE v.fecha_hora >= %s::date AND v.fecha_hora < (%s::date + interval '1 month')
        AND (%s::text IS NULL OR e.ruta = %s::text)
        ORDER BY v.fecha_hora, v.id_validacion''', (mes, mes, ruta, ruta))


def detalle_presion(mes, ruta, franja):
    validaciones = consultar('''SELECT v.id_validacion, v.fecha_hora, e.ruta, e.estacion,
        v.tipo_tarjeta, v.valor_pasaje
        FROM public.validaciones v JOIN public.estaciones e USING(cod_estacion)
        JOIN public.franjas f ON v.fecha_hora::time >= f.hora_inicio
        AND v.fecha_hora::time < f.hora_fin
        WHERE v.fecha_hora >= %s::date AND v.fecha_hora < (%s::date + interval '1 month')
        AND v.hora_conocida AND e.ruta = %s AND f.franja = %s
        ORDER BY v.fecha_hora, v.id_validacion''', (mes, mes, ruta, franja))
    despachos = consultar('''SELECT d.id_despacho, d.fecha, d.cod_ruta, d.franja,
        d.despachos_programados, d.despachos_realizados
        FROM public.despachos d WHERE d.fecha >= %s::date
        AND d.fecha < (%s::date + interval '1 month') AND d.cod_ruta = %s AND d.franja = %s
        AND EXISTS (SELECT 1 FROM public.estaciones e WHERE e.ruta = d.cod_ruta)
        ORDER BY d.fecha, d.id_despacho''', (mes, mes, ruta, franja))
    return validaciones, despachos

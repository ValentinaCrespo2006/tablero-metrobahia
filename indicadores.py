"""Consultas de solo lectura del tablero MetroBahia."""
from datetime import date
from pathlib import Path
from contextlib import closing
from psycopg2.extras import RealDictCursor
from persistencia import conectar

SQL = Path(__file__).with_name("indicadores.sql").read_text(encoding="utf-8")

def obtener_indicadores(mes, ruta=None):
    """Devuelve nueve filas con numerador, denominador y valor Decimal o None."""
    if isinstance(mes, str):
        mes = date.fromisoformat(mes)
    if not isinstance(mes, date) or mes.day != 1:
        raise ValueError("El periodo debe ser el primer dia del mes (AAAA-MM-01)")
    ruta = ruta or None
    with closing(conectar()) as cn:
        cn.set_session(readonly=True)
        with cn, cn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(SQL, {"mes": mes, "ruta": ruta})
            return [dict(fila) for fila in cur.fetchall()]

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Consultar indicadores de MetroBahia")
    parser.add_argument("--mes", default="2026-10-01")
    parser.add_argument("--ruta", default=None)
    args = parser.parse_args()
    print(f"Periodo: {args.mes} | Ruta: {args.ruta or 'Todas'}")
    for fila in obtener_indicadores(args.mes, args.ruta):
        valor = fila['valor']
        print(f"{fila['indicador']}: {valor if valor is not None else 'N/D'}")

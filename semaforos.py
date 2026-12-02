"""Semáforo central de MetroBahía, según Momento 1.
Los intervalos amarillos se completan sin huecos decimales.
"""
from decimal import Decimal, InvalidOperation
import unicodedata


def color_semaforo(indicador, valor):
    """Devuelve verde, amarillo, rojo o gris (dato no disponible)."""
    nombre = ''.join(c for c in unicodedata.normalize('NFD', indicador.lower())
                     if not unicodedata.combining(c)).strip()
    try:
        v = Decimal(str(valor))
        if not v.is_finite():
            return 'gris'
    except (InvalidOperation, ValueError, TypeError):
        return 'gris'
    if nombre.startswith('cumplimiento'):
        return 'verde' if v >= 97 else 'amarillo' if v >= 90 else 'rojo'
    if nombre.startswith(('validaciones por dia', 'promedio diario de validaciones')):
        return 'verde' if v >= 200 else 'amarillo' if v >= 150 else 'rojo'
    if nombre.startswith('crecimiento'):
        return 'verde' if v >= 0 else 'amarillo' if v >= -2 else 'rojo'
    if nombre.startswith('deficit'):
        return 'verde' if v <= 3 else 'amarillo' if v <= 11 else 'rojo'
    if nombre.startswith('participacion'):
        diferencia = abs(v - 25)
        return 'verde' if diferencia <= 2 else 'amarillo' if diferencia <= 4 else 'rojo'
    if nombre.startswith(('presion', 'demanda por franja')):
        return 'verde' if v <= 2 else 'amarillo' if v <= Decimal('2.5') else 'rojo'
    raise ValueError(f'Indicador desconocido: {indicador}')


if __name__ == '__main__':
    from indicadores import obtener_indicadores
    import argparse
    parser = argparse.ArgumentParser(description='Verificar semáforos MetroBahía')
    parser.add_argument('--mes', default='2026-10-01')
    parser.add_argument('--ruta', default=None)
    args = parser.parse_args()
    print(f'Periodo: {args.mes} | Ruta: {args.ruta or "Todas"}')
    for fila in obtener_indicadores(args.mes, args.ruta):
        print(f"{fila['indicador']}: {fila['valor']} | {color_semaforo(fila['indicador'], fila['valor']).upper()}")

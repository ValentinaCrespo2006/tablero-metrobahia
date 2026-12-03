"""Pruebas adicionales de carga - Momento 4."""

import datetime as dt
from decimal import Decimal

import pytest
from openpyxl import Workbook

from carga import (
    ARCHIVO_CIERRE,
    Rechazo,
    fecha,
    numero,
    revisar,
    procesar,
    resumen,
)
from persistencia import TABLAS


RUTAS = {"R1", "R2", "R3"}
ESTACIONES = {"E01", "E02", "E03"}


def fila_valida():
    return [
        dt.datetime(2026, 11, 15, 7, 30),
        "E03",
        "T001",
        "General",
        2900,
    ]


def test_archivo_cierre_admitido():
    assert TABLAS[ARCHIVO_CIERRE][0] == "validaciones"


def test_fecha_noviembre():
    resultado = revisar(
        ARCHIVO_CIERRE,
        fila_valida(),
        RUTAS,
        ESTACIONES,
    )
    assert resultado[0].month == 11


def test_fecha_texto_normalizada():
    fila = fila_valida()
    fila[0] = "15/11/2026"
    resultado = revisar(
        ARCHIVO_CIERRE, fila, RUTAS, ESTACIONES
    )
    assert resultado[0] == dt.datetime(2026, 11, 15)
    assert resultado[1] is False


def test_estacion_normalizada():
    fila = fila_valida()
    fila[1] = " e03 "
    resultado = revisar(
        ARCHIVO_CIERRE, fila, RUTAS, ESTACIONES
    )
    assert resultado[2] == "E03"


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        (" GENERAL ", "General"),
        ("estudiante", "Estudiante"),
        ("ADULTO MAYOR", "Adulto mayor"),
    ],
)
def test_tipo_tarjeta_normalizado(entrada, esperado):
    fila = fila_valida()
    fila[3] = entrada
    resultado = revisar(
        ARCHIVO_CIERRE, fila, RUTAS, ESTACIONES
    )
    assert resultado[4] == esperado


def test_pasaje_decimal():
    assert numero("2.900,0", "Pasaje") == Decimal("2900")


@pytest.mark.parametrize(
    "columna,valor,motivo",
    [
        (0, None, "Fecha vacía"),
        (0, "fecha incorrecta", "Fecha inválida"),
        (0, "SUBTOTAL", "Fila SUBTOTAL"),
        (0, "31/10/2026", "Fecha fuera del periodo"),
        (0, "01/12/2026", "Fecha fuera del periodo"),
        (1, "E15", "Estación inexistente"),
        (2, None, "Campo obligatorio vacío"),
        (3, "Desconocida", "Categoría desconocida"),
        (4, "N/A", "Pasaje no numérico"),
        (4, "-", "Pasaje no numérico"),
        (4, -2900, "Pasaje negativo"),
    ],
)
def test_reglas_rechazo(columna, valor, motivo):
    fila = fila_valida()
    fila[columna] = valor

    with pytest.raises(Rechazo) as error:
        revisar(
            ARCHIVO_CIERRE, fila, RUTAS, ESTACIONES
        )

    assert str(error.value) == motivo


def test_periodo_historico_conservado():
    with pytest.raises(Rechazo, match="Fecha fuera del periodo"):
        fecha(dt.datetime(2026, 11, 15))


def test_carga_controlada(tmp_path):
    archivo = tmp_path / ARCHIVO_CIERRE

    libro = Workbook()
    hoja = libro.active

    for _ in range(4):
        hoja.append(["Encabezado de prueba"])

    hoja.append([
        "Fecha", "Estacion", "Tarjeta",
        "Tipo", "Pasaje"
    ])

    original = fila_valida()

    hoja.append(original)

    hoja.append([
        "16/11/2026", "e03", "T002",
        " estudiante ", "1.500,0"
    ])

    hoja.append(original)

    hoja.append([
        None, "E03", "T003", "General", 2900
    ])

    hoja.append([
        "17/11/2026", "E15", "T004",
        "General", 2900
    ])

    hoja.append([
        "18/11/2026", "E03", "T005",
        "General", -100
    ])

    hoja.append([
        "19/11/2026", "E03", "T006",
        "General", "N/A"
    ])

    libro.save(archivo)
    libro.close()

    buenos, malos = procesar(
        archivo, RUTAS, ESTACIONES
    )

    resultado = resumen(archivo, buenos, malos)

    assert resultado["leidas"] == 7
    assert resultado["cargables"] == 2
    assert resultado["rechazadas"] == 5

    assert resultado["leidas"] == (
        resultado["cargables"]
        + resultado["rechazadas"]
    )

    assert resultado["motivos"] == {
        "Fila duplicada / llave repetida": 1,
        "Fecha vacía": 1,
        "Estación inexistente": 1,
        "Pasaje negativo": 1,
        "Pasaje no numérico": 1,
    }


def test_duplicado_preexistente(tmp_path):
    archivo = tmp_path / ARCHIVO_CIERRE
    libro = Workbook()
    hoja = libro.active

    for _ in range(5):
        hoja.append(["Encabezado"])

    fila = fila_valida()
    hoja.append(fila)
    libro.save(archivo)
    libro.close()

    existente = revisar(
        ARCHIVO_CIERRE, fila, RUTAS, ESTACIONES
    )

    buenos, malos = procesar(
        archivo,
        RUTAS,
        ESTACIONES,
        existentes=[existente],
    )

    assert len(buenos) == 0
    assert len(malos) == 1
    assert malos[0][1] == (
        "Fila duplicada / llave repetida"
    )

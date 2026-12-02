
"""Pruebas de indicadores y semaforos de MetroBahia."""

import pytest

from decimal import Decimal
from indicadores import obtener_indicadores
from semaforos import color_semaforo


# ==========================================
# PRUEBAS DE SEMAFOROS
# ==========================================

@pytest.mark.parametrize(
    "indicador,valor,esperado",
    [
        # Cumplimiento de despachos
        ("Cumplimiento", 97, "verde"),
        ("Cumplimiento", 96.99, "amarillo"),
        ("Cumplimiento", 90, "amarillo"),
        ("Cumplimiento", 89.99, "rojo"),

        # Validaciones por dia habil
        ("Validaciones por dia habil", 200, "verde"),
        ("Validaciones por dia habil", 199.99, "amarillo"),
        ("Validaciones por dia habil", 150, "amarillo"),
        ("Validaciones por dia habil", 149.99, "rojo"),

        # Crecimiento mensual de ingresos
        ("Crecimiento", 0, "verde"),
        ("Crecimiento", -0.01, "amarillo"),
        ("Crecimiento", -2, "amarillo"),
        ("Crecimiento", -2.01, "rojo"),

        # Deficit diario de despachos
        ("Deficit", 3, "verde"),
        ("Deficit", 3.01, "amarillo"),
        ("Deficit", 11, "amarillo"),
        ("Deficit", 11.01, "rojo"),

        # Participacion de tarifa reducida
        ("Participacion", 23, "verde"),
        ("Participacion", 25, "verde"),
        ("Participacion", 27, "verde"),
        ("Participacion", 22.99, "amarillo"),
        ("Participacion", 27.01, "amarillo"),
        ("Participacion", 21, "amarillo"),
        ("Participacion", 29, "amarillo"),
        ("Participacion", 20.99, "rojo"),
        ("Participacion", 29.01, "rojo"),

        # Presion de demanda
        ("Presion", 2, "verde"),
        ("Presion", 2.01, "amarillo"),
        ("Presion", 2.5, "amarillo"),
        ("Presion", 2.51, "rojo"),
    ],
)
def test_clasificacion_semaforos(indicador, valor, esperado):
    assert color_semaforo(indicador, valor) == esperado


# ==========================================
# DATOS NO DISPONIBLES O INVALIDOS
# ==========================================

@pytest.mark.parametrize(
    "valor",
    [
        None,
        "",
        "N/D",
        "texto",
        Decimal("NaN"),
        Decimal("Infinity"),
    ],
)
def test_semaforo_sin_datos(valor):
    assert color_semaforo("Presion", valor) == "gris"


def test_indicador_desconocido():
    with pytest.raises(ValueError):
        color_semaforo("Indicador inexistente", 10)


# ==========================================
# VALIDACION DEL PERIODO
# ==========================================

@pytest.mark.parametrize(
    "mes",
    [
        "2026-10-15",
        "2026-13-01",
        "fecha-invalida",
    ],
)
def test_periodo_invalido(mes):
    with pytest.raises(ValueError):
        obtener_indicadores(mes)


# ==========================================
# CONSULTAS REALES A POSTGRESQL
# ==========================================

@pytest.fixture(scope="module")
def indicadores_octubre():
    return obtener_indicadores("2026-10-01")


@pytest.fixture(scope="module")
def indicadores_septiembre_r1():
    return obtener_indicadores("2026-09-01", "R1")


def valores_redondeados(filas):
    return [
        None if fila["valor"] is None
        else round(Decimal(str(fila["valor"])), 2)
        for fila in filas
    ]


def test_cantidad_indicadores(indicadores_octubre):
    assert len(indicadores_octubre) == 9


def test_estructura_indicadores(indicadores_octubre):
    campos = {
        "indicador",
        "numerador",
        "denominador",
        "valor",
    }

    for fila in indicadores_octubre:
        assert campos.issubset(fila.keys())


def test_indicadores_octubre(indicadores_octubre):
    esperados = [
        Decimal("95.56"),
        Decimal("219.91"),
        Decimal("1.25"),
        Decimal("5.00"),
        Decimal("25.06"),
        Decimal("2.65"),
        Decimal("1.82"),
        Decimal("2.43"),
        Decimal("1.01"),
    ]

    assert valores_redondeados(indicadores_octubre) == esperados


def test_indicadores_septiembre_r1(indicadores_septiembre_r1):
    esperados = [
        Decimal("96.18"),
        Decimal("162.27"),
        Decimal("-1.31"),
        Decimal("1.77"),
        Decimal("25.23"),
        Decimal("3.60"),
        Decimal("2.34"),
        Decimal("3.67"),
        Decimal("1.44"),
    ]

    assert valores_redondeados(
        indicadores_septiembre_r1
    ) == esperados


def test_semaforos_octubre(indicadores_octubre):
    esperados = [
        "amarillo",
        "verde",
        "verde",
        "amarillo",
        "verde",
        "rojo",
        "verde",
        "amarillo",
        "verde",
    ]

    obtenidos = [
        color_semaforo(fila["indicador"], fila["valor"])
        for fila in indicadores_octubre
    ]

    assert obtenidos == esperados


def test_periodo_sin_datos():
    filas = obtener_indicadores("1900-01-01")

    assert len(filas) == 9

    for fila in filas:
        if fila["denominador"] == 0:
            assert fila["valor"] is None


def test_ruta_sin_demanda():
    filas = obtener_indicadores("2026-10-01", "R3")

    presiones = [
        fila for fila in filas
        if fila["indicador"].lower().startswith(
            ("presión", "presion", "demanda")
        )
    ]

    assert len(presiones) == 4

    for fila in presiones:
        assert fila["valor"] is None
        assert color_semaforo(
            fila["indicador"], fila["valor"]
        ) == "gris"

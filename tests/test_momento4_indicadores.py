"""Validacion de los datos de cierre de MetroBahia."""

from decimal import Decimal

import pytest

from consultas import catalogos, ingresos_historicos
from indicadores import obtener_indicadores
from semaforos import color_semaforo


@pytest.fixture(scope="module")
def noviembre():
    return obtener_indicadores("2026-11-01")


def test_noviembre_disponible():
    meses, rutas = catalogos()
    assert "2026-11-01" in meses


def test_indicadores_noviembre(noviembre):
    esperados = [
        None,
        Decimal("223.62"),
        Decimal("-3.55"),
        None,
        Decimal("24.04"),
        None,
        None,
        None,
        None,
    ]

    valores = [
        None if f["valor"] is None
        else Decimal(str(f["valor"]))
        for f in noviembre
    ]

    assert valores == esperados


def test_semaforos_noviembre(noviembre):
    esperados = [
        "gris",
        "verde",
        "rojo",
        "gris",
        "verde",
        "gris",
        "gris",
        "gris",
        "gris",
    ]

    obtenidos = [
        color_semaforo(
            fila["indicador"], fila["valor"]
        )
        for fila in noviembre
    ]

    assert obtenidos == esperados


def test_ingresos_noviembre():
    historico = ingresos_historicos("2026-11-01")

    ingresos = {
        str(mes): Decimal(str(valor))
        for mes, valor in historico
    }

    assert ingresos["2026-10-01"] == Decimal("15404700")
    assert ingresos["2026-11-01"] == Decimal("14858100")


def test_variacion_ingresos():
    anterior = Decimal("15404700")
    actual = Decimal("14858100")

    assert actual - anterior == Decimal("-546600")

    crecimiento = round(
        (actual - anterior) / anterior * 100, 2
    )

    assert crecimiento == Decimal("-3.55")


def test_despachos_no_disponibles(noviembre):
    for posicion in (0, 3, 5, 6, 7, 8):
        assert noviembre[posicion]["valor"] is None

        assert color_semaforo(
            noviembre[posicion]["indicador"],
            noviembre[posicion]["valor"],
        ) == "gris"

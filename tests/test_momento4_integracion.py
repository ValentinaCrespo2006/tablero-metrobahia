"""Pruebas de integración de MetroBahía - Momento 4."""

import os
import datetime as dt

from decimal import Decimal
from pathlib import Path
from contextlib import closing

import pytest
import psycopg2

from psycopg2.extensions import make_dsn
from openpyxl import Workbook

from carga import ARCHIVO_CIERRE
from persistencia import cargar
from indicadores import obtener_indicadores


def crear_excel(path, encabezados, filas, preambulo=0):
    libro = Workbook()
    hoja = libro.active

    for _ in range(preambulo):
        hoja.append(["Datos de prueba"])

    hoja.append(encabezados)

    for fila in filas:
        hoja.append(fila)

    libro.save(path)
    libro.close()


@pytest.fixture(scope="module")
def datos_controlados(tmp_path_factory):

    original = os.environ["DATABASE_URL"]

    dsn = make_dsn(
        original,
        dbname="metrobahia_test"
    )

    tablas = [
        "rechazos",
        "validaciones",
        "despachos",
        "estaciones",
        "rutas",
        "cargas",
    ]

    # Verificación para impedir operaciones sobre producción.
    with closing(psycopg2.connect(dsn)) as cn:
        with cn, cn.cursor() as cur:

            cur.execute("SELECT current_database()")

            assert cur.fetchone()[0] == "metrobahia_test"

            for tabla in tablas:
                cur.execute(f"SELECT COUNT(*) FROM {tabla}")
                assert cur.fetchone()[0] == 0, (
                    "La base de pruebas debe estar vacía"
                )

    carpeta = tmp_path_factory.mktemp("metrobahia_m4")

    resultados = []

    with pytest.MonkeyPatch.context() as mp:

        mp.setenv("DATABASE_URL", dsn)

        try:

            crear_excel(
                carpeta / "rutas.xlsx",
                ["Codigo", "Nombre", "Km", "Buses"],
                [["R1", "Ruta de prueba", 10, 4]],
            )

            (carpeta / "estaciones.csv").write_text(
                "Codigo;Estacion;Ruta;Cajero\n"
                "E03;Estacion de prueba;R1;Si\n",
                encoding="utf-8-sig",
            )

            encabezados = [
                "Fecha", "Estacion", "Tarjeta",
                "Tipo", "Pasaje"
            ]

            crear_excel(
                carpeta / "validaciones.xlsx",
                encabezados,
                [
                    [dt.datetime(2026, 9, 30, 7),
                     "E03", "T001", "General", 3000],

                    [dt.datetime(2026, 10, 1, 6),
                     "E03", "T002", "General", 3000],

                    [dt.datetime(2026, 10, 1, 7),
                     "E03", "T003", "Estudiante", 1500],
                ],
                preambulo=4,
            )

            crear_excel(
                carpeta / "despachos.xlsx",
                ["Fecha", "Ruta", "Franja",
                 "Programados", "Realizados"],
                [
                    [dt.datetime(2026, 10, 1),
                     "R1", "Pico mañana", 4, 3]
                ],
            )

            fila = [
                dt.datetime(2026, 11, 2, 6),
                "E03", "T004", "General", 3000
            ]

            crear_excel(
                carpeta / ARCHIVO_CIERRE,
                encabezados,
                [
                    fila,

                    ["02/11/2026", "e03",
                     "T005", " estudiante ", "1.500,0"],

                    fila,

                    [None, "E03",
                     "T006", "General", 3000],

                    [dt.datetime(2026, 11, 2, 7),
                     "E03", "T007", "General", -100],
                ],
                preambulo=4,
            )

            for nombre in [
                "rutas.xlsx",
                "estaciones.csv",
                "validaciones.xlsx",
                "despachos.xlsx",
                ARCHIVO_CIERRE,
            ]:

                resultados.append(
                    cargar(carpeta / nombre)
                )

            yield resultados

        finally:

            # Limpieza exclusivamente en metrobahia_test.
            with closing(psycopg2.connect(dsn)) as cn:
                with cn, cn.cursor() as cur:

                    cur.execute("SELECT current_database()")
                    assert cur.fetchone()[0] == "metrobahia_test"

                    for tabla in tablas:
                        cur.execute(f"DELETE FROM {tabla}")


def test_conciliacion_archivos_postgresql(datos_controlados):

    esperados = [
        (1, 1, 0),
        (1, 1, 0),
        (3, 3, 0),
        (1, 1, 0),
        (5, 2, 3),
    ]

    for resultado, esperado in zip(
        datos_controlados, esperados
    ):

        obtenido = (
            resultado["leidas"],
            resultado["cargables"],
            resultado["rechazadas"],
        )

        assert obtenido == esperado
        assert obtenido[0] == obtenido[1] + obtenido[2]


def test_rechazos_persistidos(datos_controlados):

    resultado = datos_controlados[-1]

    with closing(
        psycopg2.connect(os.environ["DATABASE_URL"])
    ) as cn:

        with cn.cursor() as cur:

            cur.execute(
                """
                SELECT motivo, COUNT(*)
                FROM rechazos
                WHERE id_carga = %s
                GROUP BY motivo
                """,
                (resultado["id_carga"],)
            )

            motivos = dict(cur.fetchall())

            assert motivos == {
                "Fila duplicada / llave repetida": 1,
                "Fecha vacía": 1,
                "Pasaje negativo": 1,
            }

            cur.execute(
                """
                SELECT COUNT(*)
                FROM validaciones
                WHERE id_carga = %s
                """,
                (resultado["id_carga"],)
            )

            assert cur.fetchone()[0] == 2


def test_indicadores_calculados_a_mano(datos_controlados):

    filas = obtener_indicadores("2026-10-01")

    valores = [f["valor"] for f in filas]

    esperados = [
        Decimal("75.00"),
        Decimal("2.00"),
        Decimal("50.00"),
        Decimal("0.03"),
        Decimal("50.00"),
        Decimal("0.67"),
        None,
        None,
        None,
    ]

    assert valores == esperados


def test_noviembre_controlado(datos_controlados):

    filas = obtener_indicadores("2026-11-01")

    valores = [f["valor"] for f in filas]

    esperados = [
        None,
        Decimal("2.00"),
        Decimal("0.00"),
        None,
        Decimal("50.00"),
        None,
        None,
        None,
        None,
    ]

    assert valores == esperados

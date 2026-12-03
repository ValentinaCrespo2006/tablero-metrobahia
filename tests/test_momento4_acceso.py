"""Pruebas de acceso a la aplicación real de MetroBahía."""

import pytest

from produccion import server


@pytest.fixture
def cliente():
    return server.test_client()


def test_inicio_redirige_login(cliente):

    respuesta = cliente.get(
        "/",
        base_url="https://localhost",
        follow_redirects=False
    )

    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/login")


def test_login_disponible(cliente):

    respuesta = cliente.get(
        "/login",
        base_url="https://localhost"
    )

    assert respuesta.status_code == 200


@pytest.mark.parametrize(
    "ruta",
    [
        "/_dash-layout",
        "/_dash-dependencies",
        "/session-status",
    ],
)
def test_recursos_protegidos(cliente, ruta):

    respuesta = cliente.get(
        ruta,
        base_url="https://localhost"
    )

    assert respuesta.status_code == 401


def test_callback_sin_autenticacion(cliente):

    respuesta = cliente.post(
        "/_dash-update-component",
        json={},
        base_url="https://localhost"
    )

    assert respuesta.status_code == 401

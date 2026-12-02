
"""Pruebas automatizadas de seguridad de MetroBahía."""

import pytest

from flask import Flask, session
from flask_login import LoginManager, login_user
from unittest.mock import patch
from werkzeug.exceptions import HTTPException

from auth import Usuario, exigir_admin, sesion_vigente


@pytest.fixture
def app_prueba():
    app = Flask(__name__)
    app.secret_key = "clave-exclusiva-de-pruebas-locales"
    app.config["TESTING"] = True

    manager = LoginManager(app)

    @manager.user_loader
    def cargar_usuario(uid):
        return None

    return app


# ==========================================
# PRUEBAS DE AUTORIZACION POR PERFILES
# ==========================================

@pytest.mark.parametrize(
    "usuario,esperado",
    [
        (None, 401),
        (Usuario(2, "director_operaciones", "consulta", True), 403),
        (Usuario(1, "admin", "administrador", True), 200),
        (Usuario(3, "prueba", "administrador", False), 401),
    ],
    ids=[
        "sin_autenticacion",
        "director_sin_permiso",
        "administrador_activo",
        "administrador_inactivo",
    ],
)
def test_autorizacion(app_prueba, usuario, esperado):

    with app_prueba.test_request_context("/"):

        if usuario is not None:
            login_user(usuario, force=True)

        try:
            exigir_admin()
            obtenido = 200

        except HTTPException as error:
            obtenido = error.code

        assert obtenido == esperado


# ==========================================
# PRUEBAS DE EXPIRACION DE SESIONES
# ==========================================

@pytest.mark.parametrize(
    "duracion,inactividad,esperado",
    [
        (0, 0, True),
        (600, 60, True),
        (840, 840, True),
        (900, 900, False),
        (901, 901, False),
        (28799, 30, True),
        (28800, 30, False),
        (28801, 30, False),
    ],
    ids=[
        "sesion_recien_iniciada",
        "sesion_activa",
        "inactividad_14_minutos",
        "inactividad_15_minutos",
        "inactividad_superior_15_minutos",
        "sesion_cercana_8_horas",
        "duracion_maxima_8_horas",
        "duracion_superior_8_horas",
    ],
)
def test_expiracion_sesion(
    app_prueba, duracion, inactividad, esperado
):
    ahora = 100000.0

    with app_prueba.test_request_context("/"):

        session["mb_inicio"] = ahora - duracion
        session["mb_actividad"] = ahora - inactividad

        with patch("auth.time.time", return_value=ahora):
            obtenido = sesion_vigente()

        assert obtenido == esperado

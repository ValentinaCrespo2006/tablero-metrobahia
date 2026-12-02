"""Pantalla de acceso y cierre de sesión de MetroBahía."""
import secrets
from flask import abort, redirect, render_template_string, request, session
from flask_login import current_user, login_user, logout_user
from auth import autenticar, iniciar_tiempos_sesion, finalizar_sesion

PLANTILLA = '''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>MetroBahía | Acceso</title><link rel="stylesheet" href="/assets/estilos.css"></head><body class="login-body"><main class="login-grid"><section class="login-intro"><div class="brand"><span class="logo">M</span> MetroBahía</div><p class="eyebrow">INTELIGENCIA DE NEGOCIOS</p><h1>Movilidad que se entiende.<br>Decisiones que avanzan.</h1><p>Panel de operaciones para consultar indicadores, detectar oportunidades de mejora y analizar el servicio de transporte.</p><div class="login-tags"><span>Datos centralizados</span><span>Indicadores dinámicos</span><span>Acceso por perfiles</span></div></section><section class="panel login-panel"><p class="eyebrow">ACCESO AL SISTEMA</p><h2>Iniciar sesión</h2><p>Ingresa tus credenciales para continuar.</p>{% if error %}<div class="notice error" role="alert">{{ error }}</div>{% endif %}<form method="post" action="/login"><input type="hidden" name="csrf" value="{{ token }}"><label for="username">Usuario</label><input id="username" name="username" autocomplete="username" required maxlength="80" autofocus><label for="password">Contraseña</label><input id="password" name="password" type="password" autocomplete="current-password" required maxlength="72"><button class="button" type="submit">Ingresar al tablero</button></form><p class="muted">Proyecto académico · Grupo 3</p></section></main></body></html>'''


def token_csrf():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_urlsafe(32)
    return session['csrf']


def comprobar_csrf():
    esperado = session.get('csrf', '')
    recibido = request.form.get('csrf', '')
    if not esperado or not secrets.compare_digest(esperado, recibido):
        abort(400)


def registrar_login(server):
    @server.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect('/')
        error = None
        if request.method == 'POST':
            comprobar_csrf()
            try:
                usuario = autenticar(request.form.get('username', ''), request.form.get('password', ''))
                if usuario:
                    session.clear()
                    login_user(usuario, remember=False)
                    iniciar_tiempos_sesion()
                    return redirect('/')
                error = 'Usuario o contraseña incorrectos.'
            except Exception:
                server.logger.exception('Error de autenticación')
                error = 'No se pudo iniciar sesión. Revisa la conexión a PostgreSQL.'
        return render_template_string(PLANTILLA, error=error, token=token_csrf())

    @server.route('/logout', methods=['GET', 'POST'])
    def logout():
        if request.method == 'GET':
            return render_template_string('''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cerrar sesión</title><link rel="stylesheet" href="/assets/estilos.css"><body class="login-body"><section class="panel login-panel"><h2>Cerrar sesión</h2><p>Confirma que deseas salir de MetroBahía.</p><form method="post"><input type="hidden" name="csrf" value="{{ token }}"><button class="button">Cerrar sesión</button></form><a href="/">Volver al tablero</a></section></body></html>''', token=token_csrf())
        comprobar_csrf()
        finalizar_sesion()
        return redirect('/login')

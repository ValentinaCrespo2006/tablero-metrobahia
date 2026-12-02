from contextlib import closing
from functools import wraps
from getpass import getpass
import argparse
import os
import time
from datetime import timedelta
import bcrypt
from flask import abort, session
from flask_login import LoginManager, UserMixin, current_user, logout_user
from persistencia import conectar

ROLES = ('administrador', 'consulta')
INACTIVIDAD_SEGUNDOS = 15 * 60
DURACION_MAXIMA_SEGUNDOS = 8 * 60 * 60


def iniciar_tiempos_sesion():
    ahora = time.time()
    session.permanent = False
    session['mb_inicio'] = ahora
    session['mb_actividad'] = ahora


def sesion_vigente(actualizar=False):
    ahora = time.time()
    inicio = session.get('mb_inicio')
    actividad = session.get('mb_actividad')
    if not all(type(v) in (int, float) for v in (inicio, actividad)):
        return False
    if not (0 <= inicio <= actividad <= ahora):
        return False
    if ahora - inicio >= DURACION_MAXIMA_SEGUNDOS or ahora - actividad >= INACTIVIDAD_SEGUNDOS:
        return False
    if actualizar:
        session['mb_actividad'] = ahora
    return True


def finalizar_sesion():
    logout_user()
    session.clear()


class Usuario(UserMixin):
    def __init__(self, id_usuario, username, rol, activo):
        self.id = str(id_usuario)
        self.username = username
        self.rol = rol
        self.activo = activo

    @property
    def is_active(self):
        return bool(self.activo)


def hash_password(password):
    if not isinstance(password, str) or len(password) < 12 or len(password.encode('utf-8')) > 72:
        raise ValueError('La clave debe tener al menos 12 caracteres y como maximo 72 bytes UTF-8.')
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12)).decode('ascii')


def autenticar(username, password):
    if not isinstance(username, str) or not isinstance(password, str):
        return None
    if len(password.encode('utf-8')) > 72:
        return None
    with closing(conectar()) as cn, cn.cursor() as cur:
        cur.execute('SELECT id_usuario, username, rol, activo, password_hash FROM public.usuarios WHERE username=%s', (username.strip(),))
        fila = cur.fetchone()
    if not fila or not fila[3]:
        return None
    try:
        valido = bcrypt.checkpw(password.encode('utf-8'), fila[4].encode('ascii'))
    except (ValueError, UnicodeError):
        return None
    return Usuario(*fila[:4]) if valido else None


def cargar_usuario(user_id):
    try:
        uid = int(user_id)
    except (ValueError, TypeError):
        return None
    with closing(conectar()) as cn, cn.cursor() as cur:
        cur.execute('SELECT id_usuario, username, rol, activo FROM public.usuarios WHERE id_usuario=%s AND activo', (uid,))
        fila = cur.fetchone()
    return Usuario(*fila) if fila else None


def iniciar_auth(server):
    secreto = os.environ.get('SECRET_KEY')
    if not secreto or len(secreto) < 32:
        raise RuntimeError('Configure SECRET_KEY privada en .env antes de iniciar la app.')
    server.config.update(SECRET_KEY=secreto, SESSION_COOKIE_HTTPONLY=True,
                         SESSION_COOKIE_SAMESITE='Lax',
                         PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
                         SESSION_REFRESH_EACH_REQUEST=False,
                         SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE') == '1')
    manager = LoginManager()
    manager.init_app(server)
    manager.user_loader(cargar_usuario)
    return manager


def exigir_admin():
    if not current_user.is_authenticated or not current_user.is_active:
        abort(401)
    if current_user.rol != 'administrador':
        abort(403)


def solo_admin(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        exigir_admin()
        return func(*args, **kwargs)
    return wrapper


def _insertar_usuario(username, password, rol):
    username = username.strip()
    if not username or len(username) > 80 or rol not in ROLES:
        raise ValueError('Usuario o rol invalido.')
    clave = hash_password(password)
    with closing(conectar()) as cn, cn, cn.cursor() as cur:
        cur.execute('INSERT INTO public.usuarios(username,password_hash,rol) VALUES (%s,%s,%s) ON CONFLICT (username) DO NOTHING RETURNING id_usuario', (username, clave, rol))
        fila = cur.fetchone()
        if not fila:
            raise ValueError('El usuario ya existe; no se modifico su clave.')
        return fila[0]


@solo_admin
def crear_usuario(username, password, rol):
    return _insertar_usuario(username, password, rol)


@solo_admin
def listar_usuarios():
    with closing(conectar()) as cn, cn.cursor() as cur:
        cur.execute('SELECT id_usuario,username,rol,activo,fecha_creacion FROM public.usuarios ORDER BY id_usuario')
        return cur.fetchall()


@solo_admin
def cambiar_estado_usuario(id_usuario, activo):
    if int(id_usuario) == int(current_user.id) and not activo:
        raise ValueError('No puede desactivar su propia cuenta.')
    with closing(conectar()) as cn, cn, cn.cursor() as cur:
        cur.execute('UPDATE public.usuarios SET activo=%s WHERE id_usuario=%s RETURNING id_usuario', (bool(activo), int(id_usuario)))
        return cur.fetchone() is not None


def main():
    parser = argparse.ArgumentParser(description='Provision local de usuarios de prueba')
    parser.add_argument('accion', choices=['crear', 'verificar'])
    parser.add_argument('--usuario', required=True)
    parser.add_argument('--rol', choices=ROLES)
    args = parser.parse_args()
    if args.accion == 'crear' and not args.rol:
        parser.error('--rol es obligatorio al crear')
    clave = getpass('Contrasena (no se muestra): ')
    if args.accion == 'crear':
        if clave != getpass('Repita la contrasena: '):
            raise SystemExit('Las claves no coinciden.')
        _insertar_usuario(args.usuario, clave, args.rol)
        print('Usuario creado:', args.usuario, '| Perfil:', args.rol)
    else:
        usuario = autenticar(args.usuario, clave)
        if not usuario:
            raise SystemExit('Autenticacion rechazada.')
        print('Autenticacion correcta:', usuario.username, '| Perfil:', usuario.rol)


if __name__ == '__main__':
    main()


"""Administración de usuarios desde Dash. Acceso restringido en servidor."""

from dash import html, dcc, Input, Output, State, ctx, no_update
from auth import exigir_admin, listar_usuarios, crear_usuario, cambiar_estado_usuario


NOMBRES_VISIBLES = {
    'admin': 'Admin',
    'director_operaciones': 'Director de Operaciones'
}


def pantalla_usuarios():
    return html.Div([
        html.H1('Gestión de usuarios'),
        html.P('Administra las cuentas autorizadas para utilizar MetroBahía.'),

        html.Div([
            html.Section([
                html.H2('Crear usuario'),

                html.Label('Usuario'),
                dcc.Input(
                    id='u-nombre',
                    type='text',
                    maxLength=80
                ),

                html.Label('Contraseña (mínimo 12 caracteres)'),
                dcc.Input(
                    id='u-clave',
                    type='password',
                    maxLength=72
                ),

                html.Label('Perfil'),
                dcc.Dropdown(
                    id='u-rol',
                    options=[
                        {
                            'label': 'Administrador',
                            'value': 'administrador'
                        },
                        {
                            'label': 'Consulta',
                            'value': 'consulta'
                        }
                    ],
                    value='consulta',
                    clearable=False
                ),

                html.Button(
                    'Crear usuario',
                    id='u-crear',
                    className='button',
                    n_clicks=0
                )

            ], className='panel user-form'),

            html.Section([
                html.H2('Cambiar estado'),

                html.Label('Cuenta'),
                dcc.Dropdown(
                    id='u-id',
                    options=[],
                    clearable=True
                ),

                html.Div([
                    html.Button(
                        'Activar',
                        id='u-activar',
                        className='button',
                        n_clicks=0
                    ),

                    html.Button(
                        'Desactivar',
                        id='u-desactivar',
                        className='button secondary',
                        n_clicks=0
                    )

                ], className='user-actions'),

                html.Div(id='u-mensaje')

            ], className='panel user-form')

        ], className='bi-charts'),

        html.Section([
            html.H2('Usuarios registrados'),
            html.Div(id='u-tabla')
        ], className='panel')
    ])


def registrar_usuarios(app):

    @app.callback(
        Output('u-tabla', 'children'),
        Output('u-id', 'options'),
        Output('u-mensaje', 'children'),
        Output('u-clave', 'value'),

        Input('u-crear', 'n_clicks'),
        Input('u-activar', 'n_clicks'),
        Input('u-desactivar', 'n_clicks'),

        State('u-nombre', 'value'),
        State('u-clave', 'value'),
        State('u-rol', 'value'),
        State('u-id', 'value')
    )
    def actualizar_usuarios(n, a, b, nombre, clave, rol, uid):

        exigir_admin()
        mensaje = ''

        try:
            if ctx.triggered_id == 'u-crear' and n:

                crear_usuario(
                    nombre or '',
                    clave or '',
                    rol
                )

                mensaje = html.Div(
                    'Usuario creado.',
                    className='notice'
                )

            elif ctx.triggered_id in ('u-activar', 'u-desactivar'):

                if uid is None:
                    raise ValueError('Selecciona una cuenta.')

                if not cambiar_estado_usuario(
                    uid,
                    ctx.triggered_id == 'u-activar'
                ):
                    raise ValueError('La cuenta no existe.')

                mensaje = html.Div(
                    'Estado actualizado.',
                    className='notice'
                )

        except ValueError as e:
            mensaje = html.Div(
                str(e),
                className='notice error'
            )

        except Exception:
            app.logger.exception('Error de gestión de usuarios')

            mensaje = html.Div(
                'No se pudo completar la operación.',
                className='notice error'
            )

        filas = listar_usuarios()

        tabla = html.Div(
            html.Table([
                html.Thead(
                    html.Tr([
                        html.Th(x) for x in [
                            'ID',
                            'Usuario',
                            'Perfil',
                            'Estado',
                            'Creación'
                        ]
                    ])
                ),

                html.Tbody([
                    html.Tr([
                        html.Td(i),
                        html.Td(NOMBRES_VISIBLES.get(u, u)),
                        html.Td(r.title()),
                        html.Td('Activo' if activo else 'Inactivo'),
                        html.Td(f.strftime('%d/%m/%Y'))
                    ])
                    for i, u, r, activo, f in filas
                ])
            ]),
            className='table-wrap'
        )

        opciones = [
            {
                'label': f"{NOMBRES_VISIBLES.get(u, u)} · {r.title()}",
                'value': i
            }
            for i, u, r, _, _ in filas
        ]

        return (
            tabla,
            opciones,
            mensaje,
            '' if ctx.triggered_id == 'u-crear' else no_update
        )

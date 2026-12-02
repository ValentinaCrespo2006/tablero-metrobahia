
"""Interfaz de MetroBahía AI."""

from threading import Lock

from dash import (
    html,
    dcc,
    Input,
    Output,
    State,
    ctx,
    no_update
)

from flask import abort
from flask_login import current_user

from consultas import catalogos
from dashboard import periodo_texto

from contexto_ia import (
    responder_pregunta,
    respuesta_conversacional
)

from alcance_ia import resolver_alcance


_turno = Lock()


def mensaje_bienvenida():

    return html.Div(
        "¡Hola! Soy MetroBahía AI, tu asistente de "
        "inteligencia de negocios. Puedo ayudarte a "
        "consultar ingresos, analizar indicadores, "
        "comparar rutas e identificar oportunidades "
        "de mejora. ¿Qué te gustaría consultar?",

        className="ai-message assistant"
    )


def pantalla_ia():

    return html.Div([

        html.Section([

            html.Div([

                html.Div(
                    "AI",
                    className="logo"
                ),

                html.Div([

                    html.H2("MetroBahía AI"),

                    html.P(
                        "Asistente de operaciones · "
                        "Qwen 2.5 · Ollama · PostgreSQL",
                        className="muted"
                    )

                ])

            ], className="ai-heading"),

          


            dcc.Store(

                id="ai-historial",

                storage_type="memory",

                data=[]

            ),


            html.Div([


                html.Div(

                    id="ai-chat",

                    children=[
                        mensaje_bienvenida()
                    ],

                    className="ai-chat",

                    style={
                        "border": "none",
                        "borderRadius": "0",
                        "background": "transparent",
                        "margin": "0",
                        "padding": "12px",
                        "height": "230px",
                        "minHeight": "150px",
                        "maxHeight": "30vh",
                        "overflowY": "auto",
                        "boxShadow": "none"
                    },

                    **{"aria-live": "polite"}

                ),


                dcc.Loading(

                    html.Div(

                        id="ai-estado",

                        role="status",

                        style={
                            "fontSize": "12px",
                            "color": "#aab7ce",
                            "padding": "0 12px"
                        }

                    ),

                    type="circle"

                ),


                html.Div([

                    dcc.Input(

                        id="ai-pregunta",

                        type="text",

                        placeholder="Escribe tu pregunta...",

                        maxLength=1000,

                        n_submit=0,

                        autoComplete="off",

                        className="ai-input",

                        style={
                            "width": "100%",
                            "height": "44px",
                            "minHeight": "44px",
                            "maxHeight": "44px",
                            "border": "none",
                            "borderRadius": "10px",
                            "background": "#101b2d",
                            "color": "#ffffff",
                            "padding": "10px 12px",
                            "fontSize": "13px",
                            "outline": "none",
                            "boxShadow": "none",
                            "boxSizing": "border-box",
                            "margin": "0"
                        }

                    ),

                    html.Button(

                        "➤",

                        id="ai-enviar",

                        n_clicks=0,

                        title="Enviar pregunta",

                        className="button",

                        style={
                            "width": "44px",
                            "height": "44px",
                            "minWidth": "44px",
                            "padding": "0",
                            "borderRadius": "10px",
                            "fontSize": "20px",
                            "display": "flex",
                            "alignItems": "center",
                            "justifyContent": "center",
                            "background": (
                                "linear-gradient("
                                "135deg, #4263eb, #6741d9)"
                            ),
                            "color": "#ffffff",
                            "border": "none",
                            "cursor": "pointer"
                        },

                        **{"aria-label": "Enviar pregunta"}

                    )

                ],

                    style={
                        "display": "flex",
                        "alignItems": "center",
                        "gap": "8px",
                        "padding": "10px",
                        "borderTop": (
                            "1px solid rgba(255,255,255,0.08)"
                        )
                    }

                )

            ],

                style={
                    "background": "#111b2b",
                    "border": "1px solid #344158",
                    "borderRadius": "15px",
                    "overflow": "hidden",
                    "marginTop": "10px",
                    "width": "100%",
                    "boxSizing": "border-box"
                }

            ),


            html.Div([

                html.Button(

                    "Limpiar conversación",

                    id="ai-limpiar",

                    n_clicks=0,

                    className="button secondary",

                    style={
                        "width": "100%",
                        "fontSize": "12px",
                        "padding": "10px",
                        "borderRadius": "10px"
                    }

                )

            ],

                style={
                    "marginTop": "10px"
                }

            )

        ], className="panel ai-panel")

    ])


def _mensajes(historial):

    return [

        html.Div([

            html.Strong(

                "Tú"
                if mensaje["rol"] == "usuario"
                else "MetroBahía AI"

            ),

            html.Div(

                mensaje["texto"],

                className="ai-text",

                style={
                    "whiteSpace": "pre-wrap",
                    "overflowWrap": "anywhere",
                    "lineHeight": "1.6"
                }

            )

        ],

            className=(

                "ai-message "

                + (

                    "user"
                    if mensaje["rol"] == "usuario"
                    else "assistant"

                )

            )

        )

        for mensaje in historial

    ]


def registrar_ia(app):

    @app.callback(

        Output("ai-historial", "data"),

        Output("ai-chat", "children"),

        Output("ai-pregunta", "value"),

        Output("ai-estado", "children"),


        Input("ai-enviar", "n_clicks"),


        Input("ai-pregunta", "n_submit"),


        Input("ai-limpiar", "n_clicks"),

        State("ai-pregunta", "value"),

        State("ai-historial", "data"),

        prevent_initial_call=True,

        running=[

            (
                Output("ai-enviar", "disabled"),
                True,
                False
            ),

            (
                Output("ai-limpiar", "disabled"),
                True,
                False
            ),

            (
                Output("ai-pregunta", "disabled"),
                True,
                False
            ),

            (
                Output("ai-enviar", "children"),
                "…",
                "➤"
            )

        ]

    )

    def consultar(
        n,
        enter,
        l,
        pregunta,
        historial
    ):


        if (

            not current_user.is_authenticated

            or not current_user.is_active

        ):

            abort(401)


        if ctx.triggered_id == "ai-limpiar":

            return (

                [],

                [
                    mensaje_bienvenida()
                ],

                "",

                ""

            )


        if (

            not isinstance(pregunta, str)

            or not pregunta.strip()

            or len(pregunta) > 1000

        ):

            return (

                no_update,

                no_update,

                no_update,

                "Escribe una pregunta válida."

            )

        pregunta = pregunta.strip()


        texto_respuesta = respuesta_conversacional(
            pregunta
        )


        if texto_respuesta is None:


            if not _turno.acquire(blocking=False):

                return (

                    no_update,

                    no_update,

                    no_update,

                    "El asistente está procesando otra "
                    "consulta. Intenta nuevamente."

                )

            try:


                meses, rutas = catalogos()


                try:

                    consulta, mes, ruta = resolver_alcance(

                        pregunta,

                        meses,

                        rutas

                    )

                except ValueError as error:

                    return (

                        no_update,

                        no_update,

                        no_update,

                        str(error)

                    )


                respuesta = responder_pregunta(

                    consulta,

                    mes,

                    ruta

                )


                respuesta = respuesta.replace(
                    "*", ""
                ).replace(
                    "#", ""
                )

                nombre_ruta = (

                    "Todas las rutas"

                    if ruta is None

                    else ruta

                )

                texto_respuesta = (

                    f"Periodo: {periodo_texto(mes)} | "

                    f"Ruta: {nombre_ruta}\n\n"

                    f"{respuesta}"

                )

            except Exception:

                app.server.logger.exception(
                    "Error en MetroBahía AI"
                )

                return (

                    no_update,

                    no_update,

                    no_update,

                    "No se pudo completar la consulta. "
                    "Verifica Ollama y PostgreSQL."

                )

            finally:

                _turno.release()


        anteriores = [

            mensaje

            for mensaje in (

                historial

                if isinstance(historial, list)

                else []

            )[-18:]

            if (

                isinstance(mensaje, dict)

                and mensaje.get("rol") in (

                    "usuario",

                    "asistente"

                )

                and isinstance(

                    mensaje.get("texto"),

                    str

                )

            )

        ]


        nuevos = anteriores + [

            {

                "rol": "usuario",

                "texto": pregunta

            },

            {

                "rol": "asistente",

                "texto": texto_respuesta

            }

        ]

        return (

            nuevos,

            _mensajes(nuevos),

            "",

            ""

        )

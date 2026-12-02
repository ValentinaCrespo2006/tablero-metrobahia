"""Información del proyecto y créditos del equipo."""
from dash import html


def pantalla_acerca():
    equipo = [
        ('Dionisio Ortega','Líder del proyecto y analista de negocio'),
        ('Erick Mendoza','Ingeniero de datos'),
        ('Gustavo Tapias','Diseñador de la lógica'),
        ('David Ospino','Desarrollador de pantallas'),
        ('Valentina Crespo','Responsable de calidad y despliegue'),
    ]
    tecnologia = [
        ('Plataforma','Python 3.13 · Dash / Plotly'),
        ('Base de datos','PostgreSQL 18'),
        ('Inteligencia artificial','Ollama · Qwen 2.5 3B · reglas Python'),
        ('Integración de datos','ETL de Excel y CSV con validación y trazabilidad'),
        ('Acceso','Flask-Login · bcrypt · perfiles de usuario'),
        ('Control de versiones','Git · GitHub'),
        ('Infraestructura actual', 'AWS EC2 · Ubuntu 24.04 LTS · Nginx · Gunicorn · HTTPS'),
    ]
    def tarjeta(titulo, contenido):
        return html.Section([html.H2(titulo), *contenido],className='panel about-card')
    return html.Div([
        html.P('METROBAHÍA / INFORMACIÓN DEL PROYECTO',className='eyebrow'),
        html.H1('Acerca de'),
        html.Div([
            tarjeta('MetroBahía · Business Intelligence',[
                html.Div('M',className='logo'),html.P('Proyecto académico · Grupo 3'),
                html.P('Universidad Autónoma del Caribe · Inteligencia de Negocios · 2026'),
                html.P('Sistema de análisis de demanda, ingresos por pasajes y cumplimiento de despachos para apoyar la toma de decisiones operativas y financieras.')]),
            tarjeta('Funcionalidades del sistema',[html.Ul([html.Li(x) for x in ['Tablero de operaciones con indicadores y semáforos','Filtros por periodo y ruta, gráficas y detalle de registros','Carga de archivos, validación y reporte de rechazos','Gestión de usuarios y perfiles de acceso','MetroBahía AI: consultas en lenguaje natural y recomendaciones operativas']])]),
            tarjeta('Equipo desarrollador',[html.Div([html.Strong(n),html.Div(r,className='muted')],className='about-person') for n,r in equipo]),
            tarjeta('Aspectos técnicos',[html.Div([html.Span(k,className='muted'),html.Strong(v)],className='about-tech') for k,v in tecnologia]),
        ],className='about-grid'),
        html.P('MetroBahía · Grupo 3 · Universidad Autónoma del Caribe',className='muted about-footer')
    ])

"""Tablero principal: presentación de resultados SQL y filtros."""
from dash import dcc, html, Input, Output, ctx, dash_table
from datetime import date
from flask_login import current_user
from flask import abort
import plotly.graph_objects as go
from indicadores import obtener_indicadores
from analisis_ia import panel_analisis, registrar_analisis
from semaforos import color_semaforo
from consultas import catalogos, ingresos_historicos, detalle_ingresos, detalle_presion

COLORES = {'verde':'#62dfb5','amarillo':'#fbbf24','rojo':'#ff929d','gris':'#94a3b8'}
ESTADOS = {'verde':'Favorable','amarillo':'Alerta','rojo':'Crítico','gris':'Sin datos'}
METAS = [('Cumplimiento de despachos','≥ 97 %','%'),('Validaciones por día hábil','≥ 200',''),('Crecimiento mensual de ingresos','≥ 0 %','%'),('Déficit diario de despachos','≤ 3',''),('Participación de tarifa reducida','23 % – 27 %','%'),('Presión máxima por franja','≤ 2,00','')]
MESES = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']


def periodo_texto(m):
    return f'{MESES[int(m[5:7])-1]} {m[:4]}'


def numero(v):
    return 'N/D' if v is None else f'{v:,.2f}'.replace(',', '_').replace('.', ',').replace('_','.')


def tarjeta(titulo, meta, unidad, valor, nombre):
    estado = color_semaforo(nombre, valor)
    return html.Article([html.Span(titulo),html.Strong(numero(valor)+(' %' if unidad and valor is not None else '')),
        html.Div('Meta: '+meta, className='muted'),html.Div(ESTADOS[estado],className='kpi-status')],
        className='metric kpi',style={'--accent':COLORES[estado]})


def pantalla_dashboard():
    meses, rutas = catalogos()
    return html.Div([
        html.Div([html.Div([html.P('CENTRO DE INTELIGENCIA OPERATIVA',className='eyebrow'),html.H1('Tablero de operaciones'),html.P('Monitorea el desempeño y la demanda del sistema de transporte.')]),
        html.Div([html.Div([html.Label('Periodo'),dcc.Dropdown(id='bi-mes',options=[{'label':periodo_texto(m),'value':m} for m in meses],value=meses[0] if meses else None,clearable=False)],className='filter'),
        html.Div([html.Label('Ruta'),dcc.Dropdown(id='bi-ruta',options=[{'label':'Todas las rutas','value':'__todas__'}]+[{'label':f'{c} · {n}','value':c} for c,n in rutas],value='__todas__',clearable=False)],className='filter')],className='filters')],className='bi-head'),
        dcc.Loading(html.Div(id='bi-resultados'),type='circle')])


def figura_base(fig, ytitle):
    fig.update_layout(template='plotly_dark',paper_bgcolor='#1a2538',plot_bgcolor='#1a2538',font={'family':'Segoe UI, Arial','color':'#dbe5f5'},margin={'l':48,'r':18,'t':22,'b':45},height=330,legend={'orientation':'h','y':1.12},yaxis_title=ytitle,autosize=True)
    fig.update_yaxes(gridcolor='#344158')
    return fig


def contenido(mes, ruta):
    filas = obtener_indicadores(mes,ruta)
    if len(filas)!=9:
        raise ValueError('Se esperaban nueve filas de indicadores')
    valores = [f['valor'] for f in filas[5:] if f['valor'] is not None]
    maximo = max(valores) if valores else None
    tarjetas = [tarjeta(*meta,f['valor'],f['indicador']) for meta,f in zip(METAS[:5],filas[:5])]
    tarjetas.append(tarjeta(*METAS[5],maximo,'Presion maxima por franja'))
    # Comparación por ruta; no mostrar una ruta distinta de la seleccionada.
    _, catalogo = catalogos()
    seleccion = [c for c,_ in catalogo if ruta is None or c==ruta]
    fig = go.Figure()
    for i,c in enumerate(seleccion):
        presion = obtener_indicadores(mes,c)[5:] if ruta is None else filas[5:]
        fig.add_bar(name=c,x=[f['indicador'].split(' - ',1)[-1] for f in presion],y=[float(f['valor']) if f['valor'] is not None else None for f in presion],customdata=[[mes,c,f['indicador'].split(' - ',1)[-1],ruta or '__todas__'] for f in presion],marker_color=['#818cf8','#2dd4bf','#fbbf24'][i%3],hovertemplate='%{x}: %{y:.2f}<extra>%{fullData.name}</extra>')
    fig.update_layout(barmode='group')
    figura_base(fig,'Validaciones / despacho')
    fig.add_hline(y=2,line_dash='dash',line_color='#62dfb5')
    historico = ingresos_historicos(mes,ruta)
    tiempo = figura_base(go.Figure(go.Scatter(x=[d.isoformat() for d,_ in historico],y=[float(v) for _,v in historico],customdata=[[mes,ruta or '__todas__',d.isoformat()] for d,_ in historico],mode='lines+markers',line={'color':'#a5a0ff','width':3},hovertemplate='%{x|%b %Y}<br>$%{y:,.0f}<extra></extra>')),'Ingresos (COP)')
    tiempo.update_xaxes(type='date',tickformat='%b %y')
    return html.Div([html.Div(tarjetas,className='kpi-grid'),panel_analisis(mes,ruta,filas,fig,historico),html.Div([
        html.Section([html.H2('Presión de demanda por ruta y franja'),html.P('Compara las franjas del periodo seleccionado. Rutas sin demanda observable: N/D.'),dcc.Graph(id='bi-presion',figure=fig,config={'displayModeBar':False,'responsive':True},style={'height':'330px','width':'100%'},responsive=True)],className='panel'),
        html.Section([html.H2('Evolución mensual de ingresos'),html.P('Histórico hasta el mes seleccionado, según el filtro de ruta.'),dcc.Graph(id='bi-ingresos',figure=tiempo,config={'displayModeBar':False,'responsive':True},style={'height':'330px','width':'100%'},responsive=True)],className='panel')],className='bi-charts chart-grid'),
        html.Section([html.H2('Detalle de registros'),html.P('Haz clic en una barra de presión o un punto de ingresos para consultar las filas que componen el valor.'),dcc.Loading(html.Div(id='bi-detalle'),type='circle')],className='panel detail-panel'),
        html.P('Presión: solo validaciones con hora conocida dentro de las franjas y rutas con estaciones asociadas. La tarjeta muestra el máximo de las cuatro franjas agregadas del filtro, no el máximo entre rutas. Las metas por ruta usan provisionalmente los mismos límites generales.',className='muted')])


def registrar_dashboard(app):
    registrar_analisis(app)
    @app.callback(Output('bi-resultados','children'),Input('bi-mes','value'),Input('bi-ruta','value'))
    def actualizar_tablero(mes,ruta):
        if not current_user.is_authenticated or not current_user.is_active:
            abort(401)
        if not mes:
            return html.P('No hay periodos disponibles.')
        try:
            return contenido(mes,None if ruta=='__todas__' else ruta)
        except Exception:
            app.server.logger.exception('Error consultando tablero')
            return html.Div('No se pudieron consultar los indicadores. Revisa la terminal.',className='notice error')


    @app.callback(Output('bi-detalle','children'),Input('bi-presion','clickData'),
                  Input('bi-ingresos','clickData'),Input('bi-mes','value'),Input('bi-ruta','value'))
    def mostrar_detalle(presion, ingresos, mes, ruta):
        if not current_user.is_authenticated or not current_user.is_active:
            abort(401)
        if ctx.triggered_id not in ('bi-presion','bi-ingresos'):
            return html.P('Selecciona una gráfica para ver su detalle.')
        try:
            meses, rutas = catalogos()
            ruta = ruta or '__todas__'
            codigos = {c for c,_ in rutas}
            if mes not in meses or (ruta != '__todas__' and ruta not in codigos):
                raise ValueError('Filtro inválido.')
            if ctx.triggered_id == 'bi-presion':
                datos = (presion or {}).get('points', [])
                if not datos: return html.P('Selecciona una barra.')
                m,c,f,r = datos[0]['customdata']
                if m != mes or r != ruta or c not in codigos or (ruta != '__todas__' and c != ruta):
                    return html.P('Selecciona una barra del filtro actual.')
                if f not in ('Pico mañana','Valle','Pico tarde','Noche'):
                    raise ValueError('Franja inválida.')
                v,d = detalle_presion(mes,c,f)
                total = sum(x[5] for x in d)
                razon = numero(len(v)/total) if total and v else 'N/D'
                return html.Div([html.H3(f'{c} · {f} · {periodo_texto(mes)}'),
                    html.P(f'{len(v):,} validaciones / {total:,} despachos realizados = {razon}'),
                    html.H3('Validaciones que forman el numerador'), tabla_detalle(COLUMNAS_V,v),
                    html.H3('Despachos que forman el denominador'), tabla_detalle(COLUMNAS_D,d)])
            datos = (ingresos or {}).get('points', [])
            if not datos: return html.P('Selecciona un punto.')
            m,r,periodo = datos[0]['customdata']
            if m != mes or r != ruta or periodo not in meses or date.fromisoformat(periodo)>date.fromisoformat(mes):
                return html.P('Selecciona un punto del filtro actual.')
            v = detalle_ingresos(periodo,None if ruta=='__todas__' else ruta)
            total = sum(x[5] for x in v)
            return html.Div([html.H3(f'Ingresos · {periodo_texto(periodo)} · {"Todas las rutas" if ruta=="__todas__" else ruta}'),
                html.P(f'{len(v):,} validaciones · Total COP $ {numero(total)}'),tabla_detalle(COLUMNAS_V,v)])
        except Exception:
            app.server.logger.exception('Error consultando detalle')
            return html.Div('No se pudo consultar el detalle. Selecciona nuevamente la gráfica.',className='notice error')


COLUMNAS_V = ['ID validación','Fecha y hora','Ruta','Estación','Tarifa','Valor COP']
COLUMNAS_D = ['ID despacho','Fecha','Ruta','Franja','Programados','Realizados']


def tabla_detalle(columnas, filas):
    if not filas: return html.P('No hay registros observables para esta selección.')
    return dash_table.DataTable(columns=[{'name':c,'id':str(i)} for i,c in enumerate(columnas)],
        data=[{str(i):str(v) if v is not None else '' for i,v in enumerate(fila)} for fila in filas],
        page_action='native',page_size=12,style_table={'overflowX':'auto'},
        style_header={'backgroundColor':'#233149','color':'#dbe5f5','fontWeight':'bold','border':'1px solid #344158'},
        style_cell={'backgroundColor':'#1a2538','color':'#e9eef8','border':'1px solid #344158','textAlign':'left','padding':'9px','minWidth':'100px','fontFamily':'Segoe UI, Arial','fontSize':13})

import base64
import tempfile
from contextlib import closing
from pathlib import Path

from dash import Dash, Input, Output, State, ctx, dcc, html, no_update
from persistencia import conectar, cargar, TABLAS
from flask import abort, has_request_context, request, redirect, session
from flask_login import current_user
from auth import iniciar_auth, exigir_admin, sesion_vigente, finalizar_sesion
from login import registrar_login, token_csrf
from dashboard import pantalla_dashboard, registrar_dashboard
from usuarios import pantalla_usuarios, registrar_usuarios
from pantalla_ia import pantalla_ia, registrar_ia
from acerca_de import pantalla_acerca

app = Dash(__name__, title='MetroBahía', update_title='Procesando…', suppress_callback_exceptions=True, meta_tags=[{'name':'viewport','content':'width=device-width, initial-scale=1'}])
server = app.server
app.index_string = """<!DOCTYPE html><html lang="es"><head>{%metas%}<title>{%title%}</title>{%favicon%}{%css%}</head><body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}<script>
(function () {
    let consultando = false;
    async function comprobarSesion() {
        if (consultando) return;
        consultando = true;
        try {
            const respuesta = await fetch('/session-status', {credentials: 'same-origin', cache: 'no-store'});
            if (respuesta.status === 401) window.location.replace('/login');
        } catch (error) {
            // Un fallo temporal de red no equivale a una sesión expirada.
        } finally {
            consultando = false;
        }
    }
    window.setInterval(comprobarSesion, 30000);
    window.addEventListener('focus', comprobarSesion);
    document.addEventListener('visibilitychange', function () {
        if (!document.hidden) comprobarSesion();
    });
})();
</script></footer></body></html>"""
iniciar_auth(server)
registrar_login(server)
server.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024

@server.before_request
def proteger_acceso():
    if request.method == 'POST':
        origin = request.headers.get('Origin')
        if request.headers.get('Sec-Fetch-Site') == 'cross-site' or (origin and origin != request.host_url.rstrip('/')):
            abort(403)
    if request.path.startswith('/assets/'):
        return None

    autenticado = current_user.is_authenticated and current_user.is_active
    vigente = autenticado and sesion_vigente()
    if not vigente:
        if autenticado or '_user_id' in session:
            finalizar_sesion()
        if request.path == '/login':
            return None
        if request.method == 'GET' and request.path in ('/', '/logout'):
            return redirect('/login')
        abort(401)

    # Las comprobaciones automáticas y los recursos estáticos no prolongan la sesión.
    if request.path == '/' or (request.path == '/_dash-update-component' and request.method == 'POST'):
        sesion_vigente(actualizar=True)


@server.route('/session-status', methods=['GET'])
def estado_sesion():
    return '', 204

@server.after_request
def cabeceras(response):
    if not request.path.startswith('/assets/'):
        response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    return response


def fmt(n):
    return f'{n:,}'.replace(',', '.')


def pct(cargadas, leidas):
    if not leidas:
        return '—'
    return f'{100 * cargadas / leidas:.2f}'.replace('.', ',') + ' %'


def metric(label, value, color):
    texto = value if isinstance(value, str) else fmt(value)
    return html.Div([html.Span(label), html.Strong(texto)], className='metric', style={'--accent': color})


def metrics(l, c, r):
    return html.Div([
        metric('Filas leídas', l, '#91baff'),
        metric('Filas cargadas', c, '#62dfb5'),
        metric('Filas rechazadas', r, '#ff9b9f'),
        metric('Tasa de aceptación', pct(c, l), '#c4b5fd')
    ], className='metrics')


def aviso(text, error=False):
    return html.Div(text, className='notice error' if error else 'notice', role='status')


def historial():
    with closing(conectar()) as cn, cn.cursor() as cur:
        cur.execute("""SELECT id_carga, archivo,
            TO_CHAR(fecha_carga AT TIME ZONE 'America/Bogota','DD/MM/YYYY HH24:MI:SS'),
            filas_leidas, filas_cargadas, filas_rechazadas
            FROM cargas ORDER BY id_carga DESC""")
        return cur.fetchall()


def tabla(headers, rows, numeric=()):
    return html.Div(html.Table([
        html.Thead(html.Tr([html.Th(h, className='num' if i in numeric else '') for i,h in enumerate(headers)])),
        html.Tbody([html.Tr([html.Td(v, className='num' if i in numeric else '') for i,v in enumerate(row)]) for row in rows])
    ]), className='table-wrap')


def vista_historial(rows):
    if not rows:
        return html.P('Todavía no hay cargas registradas.')
    return tabla(['Archivo','Fecha de carga','Leídas','Cargadas','Rechazadas','Balance'], [
        [a, f, fmt(l), fmt(c), fmt(r), html.Span('Correcto' if l == c+r else 'Error', className='status' if l == c+r else 'status bad')]
        for _,a,f,l,c,r in rows], (2,3,4))


def reporte(cid):
    if cid is None:
        return html.P('Selecciona un archivo del historial para consultar su reporte.')
    with closing(conectar()) as cn, cn.cursor() as cur:
        cur.execute('SELECT archivo, filas_leidas, filas_cargadas, filas_rechazadas FROM cargas WHERE id_carga=%s',(cid,))
        row=cur.fetchone()
        if not row:
            return aviso('La carga seleccionada no existe.', True)
        cur.execute('SELECT motivo, COUNT(*) FROM rechazos WHERE id_carga=%s GROUP BY motivo ORDER BY COUNT(*) DESC, motivo',(cid,))
        motivos=cur.fetchall()
        cur.execute('SELECT fila_origen, motivo FROM rechazos WHERE id_carga=%s ORDER BY fila_origen LIMIT 25',(cid,))
        detalle=cur.fetchall()
    a,l,c,r=row
    correcto=l==c+r and sum(n for _,n in motivos)==r
    barras=[html.Div([html.Span(m),html.B(fmt(n)),html.Div(html.Div(className='bar',style={'width':f'{100*n/max(1,r):.2f}%'}),className='track')],className='reason') for m,n in motivos]
    return html.Div([html.H3(a),metrics(l,c,r),aviso('Conciliación correcta: leídas = cargadas + rechazadas.' if correcto else 'Revisar conciliación y motivos.',not correcto),html.H3('Motivos de rechazo'),html.Div(barras) if barras else html.P('Sin filas rechazadas.'),html.Details([html.Summary('Detalle de filas rechazadas (primeras 25)'),tabla(['Fila de origen','Motivo'],detalle,(0,))]) if detalle else None])


def pantalla_carga():
    return html.Main([
    html.Header([html.Div([html.Span('M',className='logo'),html.Span('MetroBahía')],className='brand'),html.H1('Sistema de carga de datos')],className='header'),
    html.Div(id='resumen'),
    html.Div([
        html.Section([html.H2('Carga de archivos'),html.P('Selecciona un archivo original del cliente.'),dcc.Upload(id='archivo',children=html.Div([html.Span('↑',className='upload-icon'),html.Strong('Arrastra o selecciona un archivo'),html.P('Excel (.xlsx) · CSV (.csv)')]),className='drop',multiple=False,accept='.xlsx,.csv'),html.Div(id='seleccion',className='selected'),html.Button('Cargar archivo',id='cargar',n_clicks=0,className='button',disabled=False),html.Div(id='mensaje')],className='panel'),
        html.Section([html.H2('Reporte de carga'),dcc.Dropdown(id='carga_id',options=[],placeholder='Selecciona una carga',clearable=False,className='report-select'),dcc.Loading(html.Div(id='reporte'),type='circle')],className='panel')
    ],className='workspace'),
    html.Section([html.Div([html.H2('Historial de archivos aplicados'),html.Span(id='cantidad',className='muted')],className='history-title'),html.Div(id='historial')],className='panel')
],className='shell')


@app.callback(Output('seleccion','children'),Input('archivo','filename'))
def seleccionar(nombre):
    exigir_admin()
    if not nombre:
        return 'Ningún archivo seleccionado.'
    if nombre not in TABLAS:
        return 'Archivo no admitido: '+nombre
    return 'Seleccionado: '+nombre


@app.callback(Output('resumen','children'),Output('historial','children'),Output('cantidad','children'),Output('carga_id','options'),Output('carga_id','value'),Output('mensaje','children'),Output('archivo','contents'),Output('archivo','filename'),Input('cargar','n_clicks'),State('archivo','contents'),State('archivo','filename'),running=[(Output('cargar','disabled'),True,False),(Output('cargar','children'),'Procesando…','Cargar archivo'),(Output('archivo','disabled'),True,False)])
def actualizar(n,contenido,nombre):
    exigir_admin()
    mensaje=None
    elegido=None
    limpiar=False
    try:
        if ctx.triggered_id=='cargar' and n:
            limpiar=True
            if not contenido or nombre not in TABLAS:
                mensaje=aviso('Selecciona un archivo válido.',True)
            else:
                with tempfile.TemporaryDirectory() as carpeta:
                    ruta=Path(carpeta)/nombre
                    ruta.write_bytes(base64.b64decode(contenido.split(',',1)[1],validate=True))
                    resultado=cargar(ruta, id_usuario=int(current_user.id))
                elegido=resultado['id_carga']
                mensaje=aviso('Archivo procesado correctamente.')
        rows=historial()
        opciones=[{'label':f'{a} · {f}', 'value':i} for i,a,f,*_ in rows]
        if elegido is None and rows:
            elegido=next((r[0] for r in rows if r[1]=='validaciones.xlsx' and r[4]>0),rows[0][0])
        totales=[sum(r[i] for r in rows) for i in (3,4,5)]
        return metrics(*totales),vista_historial(rows),f'{len(rows)} cargas registradas',opciones,elegido,mensaje,None if limpiar else no_update,None if limpiar else no_update
    except Exception:
        app.logger.exception('Error de carga o consulta')
        return no_update,no_update,no_update,no_update,no_update,aviso('No se pudo completar la operación. Revisa la terminal y el historial antes de reintentar.',True),None if limpiar else no_update,None if limpiar else no_update


@app.callback(Output('reporte','children'),Input('carga_id','value'))
def ver_reporte(cid):
    exigir_admin()
    try:
        return reporte(cid)
    except Exception:
        app.logger.exception('Error consultando reporte')
        return aviso('No se pudo consultar el reporte.',True)


def layout():
    if not has_request_context() or not current_user.is_authenticated:
        return html.Div()
    admin = current_user.rol == 'administrador'
    opciones = [{'label':'Tablero de operaciones','value':'dashboard'}]
    if admin:
        opciones += [{'label':'Carga de datos','value':'carga'},{'label':'Gestión de usuarios','value':'usuarios'}]
    opciones += [{'label':'Acerca de','value':'acerca'}]
    iconos = {'dashboard':'tablero','carga':'carga','usuarios':'usuarios','acerca':'acerca'}
    opciones = [{'label':html.Span([html.Span(className='nav-icon nav-'+iconos[o['value']], **{'aria-hidden':'true'}),html.Span(o['label'])],className='nav-label'), 'value':o['value']} for o in opciones]
    paneles = [html.Div([html.Div([html.Button('✦ MetroBahía AI',id='ai-abrir',n_clicks=0,className='button')],className='ai-launch'),pantalla_dashboard(),html.Div([html.Div([html.Button('Cerrar ×',id='ai-cerrar',n_clicks=0,className='button secondary ai-close'),pantalla_ia()],className='ai-dialog',role='dialog', **{'aria-label':'MetroBahía AI'})],id='ai-ventana',className='ai-overlay',style={'display':'none'})],id='vista-dashboard')]
    if admin:
        paneles += [html.Div(pantalla_carga(),id='vista-carga',style={'display':'none'}),html.Div(pantalla_usuarios(),id='vista-usuarios',style={'display':'none'})]
    else:
        paneles += [html.Div(id='vista-carga',style={'display':'none'}),html.Div(id='vista-usuarios',style={'display':'none'})]
    paneles += [html.Div(pantalla_acerca(),id='vista-acerca',style={'display':'none'})]
    return html.Div([html.Aside([html.Div([html.Span('M',className='logo'),html.Span('MetroBahía')],className='brand'),html.Div([html.P('MENÚ PRINCIPAL',className='eyebrow'),dcc.RadioItems(id='bi-menu',options=opciones,value='dashboard',className='navigation')]),html.Div(html.A('Cerrar sesión',href='/logout',className='button secondary logout-link'),className='sidebar-bottom')],className='sidebar'),html.Main([html.Header([html.Div('METROBAHÍA / BUSINESS INTELLIGENCE',className='eyebrow'),html.Div([html.Strong({'admin': 'Admin', 'director_operaciones': 'Director de Operaciones'}.get(current_user.username, current_user.username)),html.Div(current_user.rol.title(),className='muted')],className='user-pill')],className='bi-top'),*paneles],className='bi-main')],className='app-frame')

app.layout = layout

@app.callback(Output('vista-dashboard','style'),Output('vista-carga','style'),Output('vista-usuarios','style'),Output('vista-acerca','style'),Input('bi-menu','value'))
def navegar(vista):
    if vista in ('carga','usuarios'):
        exigir_admin()
    return tuple({'display':'block' if vista==v else 'none'} for v in ('dashboard','carga','usuarios','acerca'))

@app.callback(Output('ai-ventana','style'),Input('ai-abrir','n_clicks'),Input('ai-cerrar','n_clicks'),Input('bi-menu','value'),prevent_initial_call=True)
def mostrar_asistente(abrir,cerrar,vista):
    return {'display':'flex' if ctx.triggered_id=='ai-abrir' and vista=='dashboard' else 'none'}

registrar_dashboard(app)
registrar_usuarios(app)
registrar_ia(app)

if __name__=='__main__':
    app.run(host='127.0.0.1',port=8050,debug=False)

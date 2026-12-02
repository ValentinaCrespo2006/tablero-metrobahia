"""Análisis operativo y exportación PDF de MetroBahía."""
import os
import json
import base64
import math
import re
from io import BytesIO
from html import escape
from decimal import Decimal
from threading import Lock
from urllib.request import Request, urlopen

from dash import html, dcc, Input, Output, State, no_update
from flask import abort, current_app
from flask_login import current_user
from itsdangerous import URLSafeTimedSerializer
from semaforos import color_semaforo
from contexto_ia import valor_texto

_lock = Lock()
MESES = ('enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre')


def nombre_limpio(nombre):
    cambios = {'dia':'día','habil':'hábil','Deficit':'Déficit','Participacion':'Participación','Presion':'Presión'}
    return re.sub(r'\b(?:dia|habil|Deficit|Participacion|Presion)\b', lambda m: cambios[m.group()], nombre)


def periodo(mes):
    return f'{MESES[int(mes[5:7])-1].capitalize()} de {mes[:4]}'


def _firma():
    return URLSafeTimedSerializer(current_app.secret_key, salt='metrobahia-informe-v1')


def _usuario():
    if not current_user.is_authenticated or not current_user.is_active:
        abort(401)
    return str(current_user.get_id())


def _ruta_texto(ruta):
    return 'Todas las rutas' if ruta in (None, '', '__todas__') else ruta


def _cop(v):
    v = Decimal(str(v))
    return ('−' if v < 0 else '') + '$' + f'{abs(v):,.0f}'.replace(',', '.') + ' COP'


def _num(v):
    if v is None or not math.isfinite(float(v)):
        return 'N/D'
    return f'{float(v):.2f}'.replace('.', ',')


def panel_analisis(mes, ruta, filas, figura, historico):
    datos = {'usuario': _usuario(), 'mes': mes, 'ruta': _ruta_texto(ruta),
             'indicadores': [{'nombre': nombre_limpio(f['indicador']), 'valor': valor_texto(f),
                              'estado': color_semaforo(f['indicador'], f['valor'])} for f in filas],
             'presion': [{'ruta': str(t.name), 'franjas': list(t.x),
                          'valores': [float(v) if v is not None and math.isfinite(float(v)) else None for v in t.y]} for t in figura.data],
             'historico': [[d.isoformat(), str(v)] for d,v in historico]}
    return html.Section([
        html.Div([html.H2('✦ Análisis con IA'), html.Div([
            html.Button('Analizar', id='informe-analizar', n_clicks=0, className='button'),
            html.Button('Descargar PDF', id='informe-pdf', n_clicks=0, disabled=True, className='button secondary')], className='informe-acciones')], className='informe-cabecera'),
        html.P(f'Periodo: {periodo(mes)} | Ruta: {datos["ruta"]}', className='muted'),
        dcc.Store(id='informe-fuente', data=_firma().dumps(datos)),
        dcc.Store(id='informe-resultado', storage_type='memory'), dcc.Download(id='informe-descarga'),
        dcc.Loading(html.Div('Pulsa Analizar para generar un informe del tablero.', id='informe-texto', className='informe-texto', style={'whiteSpace':'pre-wrap','lineHeight':'1.7'}), type='circle'),
        html.Div(id='informe-estado-descarga', role='status', className='muted')], className='panel informe-panel')


def alertas(datos):
    return sorted((f for f in datos['indicadores'] if f['estado'] in ('rojo','amarillo')), key=lambda f: f['estado'] != 'rojo')


def recomendaciones_locales(filas):
    salida = []
    for f in filas:
        n = f['nombre'].lower()
        if 'cumplimiento' in n:
            consejo = 'Revisar las causas de incumplimiento y ajustar la programación a los recursos disponibles.'
        elif 'déficit' in n or 'deficit' in n:
            consejo = 'Registrar los despachos no realizados y priorizar su recuperación.'
        elif 'presión' in n or 'presion' in n:
            consejo = f"Evaluar la redistribución de despachos en {f['nombre'].split(' - ')[-1].lower()}, verificando vehículos y personal."
        elif 'crecimiento' in n:
            consejo = 'Revisar la evolución de ingresos y demanda antes de considerar cambios comerciales.'
        else:
            consejo = f"Realizar seguimiento de {f['nombre'].lower()} frente a su meta."
        if consejo not in salida:
            salida.append(consejo)
    return salida or ['Mantener el seguimiento periódico de las metas y verificar los datos faltantes.']



def generar_recomendaciones_ia(filas):

    import time

    if not filas:
        print("[METROBAHÍA IA] No existen alertas.")
        return None

    if not _lock.acquire(blocking=False):
        print("[METROBAHÍA IA] Otra consulta está en proceso.")
        return None

    inicio = time.perf_counter()

    try:

        opciones = recomendaciones_locales(filas)

        prompt = (
            "Prioriza hasta dos acciones operativas "
            "de esta lista, según las alertas. "
            "Devuelve únicamente un objeto JSON "
            "con la clave orden y una lista de índices "
            "enteros, desde 1. "
            "No agregues acciones ni supongas causas. "
            "Alertas: "
            + json.dumps(filas, ensure_ascii=False)
            + "\nAcciones: "
            + "\n".join(
                f"{i}: {a}"
                for i, a in enumerate(opciones, 1)
            )
        )

        url = os.getenv(
            "OLLAMA_URL",
            "http://127.0.0.1:11434"
        ).rstrip("/")

        if not url.endswith("/api/generate"):
            url += "/api/generate"

        modelo = os.getenv(
            "OLLAMA_MODEL",
            "qwen2.5:3b"
        )

        payload = {
            "model": modelo,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "keep_alive": "30m",
            "options": {
                "temperature": 0.0,
                "num_predict": 48,
                "num_ctx": 4096
            }
        }

        print("\n" + "=" * 60)
        print("METROBAHÍA - DIAGNÓSTICO DE OLLAMA")
        print("=" * 60)
        print("Modelo:", modelo)
        print("Servidor:", url)
        print("Alertas encontradas:", len(filas))
        print("Acciones disponibles:", len(opciones))
        print("Consultando inteligencia artificial...")

        req = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        with urlopen(req, timeout=60) as resp:

            resultado = json.loads(
                resp.read().decode("utf-8")
            )

        print(
            "Tiempo de respuesta:",
            round(time.perf_counter() - inicio, 2),
            "segundos"
        )

        print(
            "Motivo de finalización:",
            resultado.get("done_reason")
        )

        print(
            "Tokens generados:",
            resultado.get("eval_count")
        )

        print(
            "Respuesta original de Ollama:",
            repr(resultado.get("response"))
        )

        orden = json.loads(
            resultado["response"]
        )["orden"]

        print("Orden recibido:", orden)

        if (
            not isinstance(orden, list)
            or not 1 <= len(orden) <= 2
            or any(
                type(i) is not int
                or not 1 <= i <= len(opciones)
                for i in orden
            )
        ):

            print(
                "[ERROR] El formato o los índices "
                "generados no son válidos."
            )

            return None

        prioridades = [
            opciones[i - 1]
            for i in dict.fromkeys(orden)
        ]

        print("[CORRECTO] Priorización generada.")
        print("Prioridades:", prioridades)

        return prioridades

    except Exception as error:

        print("\n[ERROR EN OLLAMA]")
        print("Tipo:", type(error).__name__)
        print("Detalle:", str(error))
        print(
            "Tiempo transcurrido:",
            round(time.perf_counter() - inicio, 2),
            "segundos"
        )

        return None

    finally:

        _lock.release()

        print("=" * 60)



def resumen(datos):
    filas = datos['indicadores']
    conteo = {s:sum(f['estado']==s for f in filas) for s in ('verde','amarillo','rojo','gris')}
    hist = datos['historico']
    candidatos = [(float(v),r['ruta'],str(f)) for r in datos['presion'] for f,v in zip(r['franjas'],r['valores']) if v is not None and math.isfinite(float(v))]
    maximo = max(candidatos,key=lambda x:x[0]) if candidatos else None
    variacion = None
    if len(hist)>=2:
        a,b = Decimal(hist[-1][1]), Decimal(hist[-2][1])
        if hist[-1][0][:7] == datos['mes'][:7]:
            variacion = (a-b, (a-b)/b*100 if b else None)
    hallazgos = [f"{conteo['rojo']} críticos, {conteo['amarillo']} en alerta, {conteo['verde']} favorables y {conteo['gris']} sin dato."]
    if maximo:
        hallazgos.append(f'Mayor presión observable: {maximo[1]}, {maximo[2].lower()}, {_num(maximo[0])} validaciones por despacho.')
    if variacion:
        v,p = variacion
        hallazgos.append(f'Variación frente al mes anterior mostrado: {_cop(v)} ({_num(p)} %).' if p is not None else f'Variación monetaria: {_cop(v)}; porcentaje N/D.')
    conclusion = f"En {periodo(datos['mes']).lower()}, para {datos['ruta']}, se registraron {conteo['rojo']} indicadores críticos y {conteo['amarillo']} alertas. "
    if maximo:
        conclusion += f'La mayor presión observable corresponde a {maximo[1]} en {maximo[2].lower()} ({_num(maximo[0])}). '
    if variacion:
        v,p = variacion
        conclusion += f"Los ingresos {'aumentaron' if v>0 else 'disminuyeron' if v<0 else 'no variaron'} frente al mes anterior mostrado" + (f' ({_num(abs(p))} %)' if p is not None else '') + '. '
    conclusion += 'Se recomienda priorizar las alertas y verificar los recursos antes de modificar el servicio.' if conteo['rojo'] or conteo['amarillo'] else 'Se recomienda mantener el seguimiento de las metas y la calidad de los datos.'
    return hallazgos, conclusion


def construir_informe(datos, prioridades=None):
    h,c = resumen(datos)
    lineas = ['INFORME DE OPERACIONES METROBAHÍA',f"Periodo: {periodo(datos['mes'])} | Ruta: {datos['ruta']}",'','1. Lectura de indicadores']
    lineas += [f"{f['nombre']}: {f['valor']} ({f['estado']})." for f in datos['indicadores']]
    lineas += ['', '2. Presión de demanda por ruta y franja']
    for r in datos['presion']:
        lineas.append(r['ruta'] + ': ' + '; '.join(f'{f}: {_num(v)}' for f,v in zip(r['franjas'],r['valores'])))
    lineas += ['', '3. Evolución mensual de ingresos'] + [f'{periodo(m)}: {_cop(v)}' for m,v in datos['historico']]
    lineas += ['', '4. Hallazgos principales'] + h
    lineas += ['', '5. Recomendaciones estratégicas'] + ['• '+a for a in recomendaciones_locales(alertas(datos))]
    lineas += ['', '6. Priorización asistida por IA'] + (prioridades or ['Sin priorización generativa disponible. Se conservan las recomendaciones verificables.'])
    lineas += ['', '7. Conclusión',c,'','Fuente: PostgreSQL y semáforos. N/D no equivale a cero. La presión no mide ocupación física. Las metas por ruta son provisionales.']
    return '\n'.join(lineas)


def pdf_informe(datos, prioridades=None):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak, KeepTogether
    from reportlab.graphics.shapes import Drawing, Rect, Line, String, Circle

    azul = colors.HexColor('#20365F')
    tinta = colors.HexColor('#243449')
    gris = colors.HexColor('#64748B')
    borde = colors.HexColor('#DCE3ED')
    paleta = [colors.HexColor(s) for s in ('#5366CF','#15958B','#8A61C2','#C78225')]
    estados = {'verde':('#E2F5EA','#17683D'), 'amarillo':('#FFF1CF','#8B5C00'), 'rojo':('#FDE5E6','#A72132'), 'gris':('#EEF1F5','#526174')}
    estilos = {
        'titulo':ParagraphStyle('MBTitulo',fontName='Helvetica-Bold',fontSize=22,leading=26,textColor=azul,spaceAfter=5),
        'sub':ParagraphStyle('MBSub',fontName='Helvetica',fontSize=10,leading=13,textColor=gris,spaceAfter=10),
        'seccion':ParagraphStyle('MBSec',fontName='Helvetica-Bold',fontSize=12,leading=15,textColor=azul,spaceBefore=6,spaceAfter=4,keepWithNext=True),
        'cuerpo':ParagraphStyle('MBCuerpo',fontName='Helvetica',fontSize=9.5,leading=12,textColor=tinta,spaceAfter=3),
        'nota':ParagraphStyle('MBNota',fontName='Helvetica',fontSize=8,leading=10,textColor=gris,spaceAfter=3),
        'celda':ParagraphStyle('MBCelda',fontName='Helvetica',fontSize=9,leading=11,textColor=tinta),
        'blanco':ParagraphStyle('MBBlanco',fontName='Helvetica-Bold',fontSize=9,leading=11,textColor=colors.white),
    }
    def p(t, e='cuerpo'):
        return Paragraph(escape(str(t)), estilos[e])
    W = A4[0]-84
    def tabla(encabezados, filas, anchos, semaforo=False, compacto=False):
        contenido = [[p(x,'blanco') for x in encabezados]]+[[p(x,'celda') for x in fila] for fila in filas]
        t = Table(contenido,colWidths=anchos,repeatRows=1,hAlign='LEFT')
        reglas = [('BACKGROUND',(0,0),(-1,0),azul),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),3 if compacto else 5),('BOTTOMPADDING',(0,0),(-1,-1),3 if compacto else 5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7FB')]),('LINEBELOW',(0,1),(-1,-1),0.35,borde)]
        if semaforo:
            for i,f in enumerate(filas,1):
                bg,fg = estados.get(f[-1].lower(), estados['gris'])
                reglas.append(('BACKGROUND',(-1,i),(-1,i),colors.HexColor(bg)))
                estilo = ParagraphStyle('estado'+str(i),parent=estilos['celda'],fontName='Helvetica-Bold',textColor=colors.HexColor(fg))
                contenido[i][-1] = Paragraph(escape(f[-1]),estilo)
            t = Table(contenido,colWidths=anchos,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle(reglas))
        return t
    def grafica_presion():
        rutas = datos['presion']
        franjas = list(dict.fromkeys(str(f) for r in rutas for f in r['franjas']))
        valores = [float(v) for r in rutas for v in r['valores'] if v is not None and math.isfinite(float(v))]
        if not franjas or not valores:
            return p('No hay datos observables de presión para graficar.')
        d = Drawing(W,185)
        x0,y0,x1,y1 = 38,35,W-12,137
        vmax = max(3,math.ceil(max(valores)))
        for i in range(5):
            v=vmax*i/4; y=y0+(y1-y0)*i/4
            d.add(Line(x0,y,x1,y,strokeColor=borde,strokeWidth=.5))
            d.add(String(x0-6,y-3,f'{v:g}',fontName='Helvetica',fontSize=8,fillColor=gris,textAnchor='end'))
        grupo=(x1-x0)/len(franjas); bw=min(21,grupo*.7/max(1,len(rutas)))
        for j,f in enumerate(franjas):
            cx=x0+grupo*(j+.5)
            d.add(String(cx,18,f,fontName='Helvetica',fontSize=8,fillColor=tinta,textAnchor='middle'))
            for k,r in enumerate(rutas):
                v=dict(zip(map(str,r['franjas']),r['valores'])).get(f)
                if v is None or not math.isfinite(float(v)): continue
                h=max(0,float(v))/vmax*(y1-y0); x=cx+(k-len(rutas)/2)*bw
                d.add(Rect(x,y0,bw-2,h,fillColor=paleta[k%len(paleta)],strokeColor=None))
                d.add(String(x+(bw-2)/2,y0+h+3,_num(v),fontName='Helvetica',fontSize=7,fillColor=tinta,textAnchor='middle'))
        for j,r in enumerate(rutas):
            x=40+j*95
            d.add(Rect(x,164,8,8,fillColor=paleta[j%len(paleta)],strokeColor=None))
            etiqueta=r['ruta'] + (' (N/D)' if all(v is None for v in r['valores']) else '')
            d.add(String(x+12,165,etiqueta,fontName='Helvetica',fontSize=8,fillColor=tinta))
        return d
    def grafica_ingresos():
        h=datos['historico']
        if not h: return p('No hay ingresos observables.')
        vals=[float(Decimal(v))/1e6 for _,v in h]
        d=Drawing(W,130); x0,y0,x1,y1=42,27,W-18,108
        lo=min(0,min(vals)); hi=max(1,math.ceil(max(vals))); escala=hi-lo
        for i in range(5):
            v=lo+escala*i/4; y=y0+(y1-y0)*i/4
            d.add(Line(x0,y,x1,y,strokeColor=borde,strokeWidth=.5))
            d.add(String(x0-5,y-3,f'{v:g}',fontName='Helvetica',fontSize=8,fillColor=gris,textAnchor='end'))
        d.add(String(x0,119,'Millones de COP',fontName='Helvetica',fontSize=8,fillColor=gris))
        pts=[(x0+(x1-x0)*i/max(1,len(vals)-1),y0+(v-lo)/escala*(y1-y0)) for i,v in enumerate(vals)]
        for (x,y),(xx,yy) in zip(pts,pts[1:]): d.add(Line(x,y,xx,yy,strokeColor=paleta[0],strokeWidth=2))
        for i,((x,y),(m,v)) in enumerate(zip(pts,h)):
            d.add(Circle(x,y,3,fillColor=paleta[0],strokeColor=colors.white,strokeWidth=.5))
            if i%max(1,math.ceil(len(h)/12))==0 or i==len(h)-1:
                d.add(String(x,16,f'{m[5:7]}/{m[2:4]}',fontName='Helvetica',fontSize=7,fillColor=gris,textAnchor='middle'))
        return d
    hallazgos,conclusion=resumen(datos)
    e=[p('Informe de operaciones','titulo'),p(f"{periodo(datos['mes'])}  |  {datos['ruta']}",'sub'),p('1. Lectura de indicadores','seccion')]
    e.append(tabla(['Indicador','Resultado','Semáforo'],[[f['nombre'],f['valor'],f['estado'].capitalize()] for f in datos['indicadores']],[W*.61,W*.19,W*.20],True))
    e += [p('2. Presión de demanda por ruta y franja','seccion'),grafica_presion()]
    franjas=list(dict.fromkeys(str(f) for r in datos['presion'] for f in r['franjas']))
    if franjas and datos['presion']:
        e.append(tabla(['Ruta']+franjas,[[r['ruta']]+[_num(dict(zip(map(str,r['franjas']),r['valores'])).get(f)) for f in franjas] for r in datos['presion']],[65]+[(W-65)/len(franjas)]*len(franjas)))
    e += [Spacer(1,5),p('Presión = validaciones por despacho realizado, no ocupación física. N/D no equivale a cero.','nota'),PageBreak(),p('Evolución y decisiones','titulo'),p(f"{periodo(datos['mes'])}  |  {datos['ruta']}",'sub'),p('3. Evolución mensual de ingresos','seccion'),grafica_ingresos()]
    hist=datos['historico']
    if hist:
        # Dos pares mes/importe por fila; conserva todos los valores del histórico.
        items=[[m[:7],_cop(v)] for m,v in hist]; filas=[items[i]+(items[i+1] if i+1<len(items) else ['','']) for i in range(0,len(items),2)]
        e.append(tabla(['Mes','Ingresos','Mes','Ingresos'],filas,[W*.15,W*.35,W*.15,W*.35],compacto=True))
    e += [p('4. Hallazgos principales','seccion')]+[p(x) for x in hallazgos]
    e += [p('5. Recomendaciones estratégicas','seccion')]+[p('• '+x) for x in recomendaciones_locales(alertas(datos))]
    e += [p('6. Priorización asistida por IA','seccion')]
    if prioridades: e += [p('• '+x) for x in prioridades]+[p('Prioridades seleccionadas por Qwen 2.5 de acciones operativas verificables.','nota')]
    else: e += [p('Sin priorización generativa disponible; se conservan las recomendaciones verificables.','nota')]
    e += [KeepTogether([p('7. Conclusión','seccion'),p(conclusion),p('Fuente: PostgreSQL y semáforos. Metas por ruta provisionales. Las decisiones requieren validación de recursos.','nota')])]
    def pie(c,doc):
        ancho,alto=A4
        c.setFillColor(azul); c.rect(0,alto-42,ancho,42,fill=1,stroke=0)
        c.setFillColor(colors.white); c.setFont('Helvetica-Bold',11); c.drawString(42,alto-26,'METROBAHÍA  |  BUSINESS INTELLIGENCE')
        c.setStrokeColor(borde); c.line(42,37,ancho-42,37)
        c.setFillColor(gris); c.setFont('Helvetica',8); c.drawString(42,23,'Universidad Autónoma del Caribe · Grupo 3'); c.drawRightString(ancho-42,23,f'Página {doc.page}')
    buf=BytesIO()
    SimpleDocTemplate(buf,pagesize=A4,rightMargin=36,leftMargin=36,topMargin=55,bottomMargin=46,title='Informe de operaciones MetroBahía',author='MetroBahía - Grupo 3').build(e,onFirstPage=pie,onLaterPages=pie)
    return buf.getvalue()


def registrar_analisis(app):
    @app.callback(Output('informe-texto','children'),Output('informe-resultado','data'),Output('informe-pdf','disabled'),Input('informe-analizar','n_clicks'),State('informe-fuente','data'),State('bi-mes','value'),State('bi-ruta','value'),prevent_initial_call=True,running=[(Output('informe-analizar','disabled'),True,False),(Output('informe-analizar','children'),'Analizando...','Analizar')])
    def analizar(n,token,mes,ruta):
        usuario=_usuario()
        if not n or not token: return no_update,no_update,no_update
        try:
            datos=_firma().loads(token,max_age=86400)
            if (datos['usuario'],datos['mes'],datos['ruta'])!=(usuario,mes,_ruta_texto(ruta)):
                return 'Actualiza el tablero antes de generar el informe.',None,True
            prioridades=generar_recomendaciones_ia(alertas(datos))
            texto=construir_informe(datos,prioridades)
            return texto,_firma().dumps({'datos':datos,'prioridades':prioridades}),False
        except Exception:
            app.server.logger.exception('Error generando informe IA')
            return 'No se pudo generar el informe. Revisa la terminal.',None,True
    @app.callback(Output('informe-descarga','data'),Output('informe-estado-descarga','children'),Input('informe-pdf','n_clicks'),State('informe-resultado','data'),State('bi-mes','value'),State('bi-ruta','value'),prevent_initial_call=True)
    def descargar(n,token,mes,ruta):
        usuario=_usuario()
        if not n: return no_update,no_update
        if not token: return no_update,'Primero debes generar el informe.'
        try:
            resultado=_firma().loads(token,max_age=86400); datos=resultado['datos']
            if (datos['usuario'],datos['mes'],datos['ruta'])!=(usuario,mes,_ruta_texto(ruta)):
                return no_update,'El filtro cambió. Genera nuevamente el informe.'
            pdf=pdf_informe(datos,resultado['prioridades'])
            nombre=re.sub(r'[^\w-]','_',datos['ruta'])
            return {'content':base64.b64encode(pdf).decode('ascii'),'filename':f'MetroBahia_Informe_{mes[:7]}_{nombre}.pdf','type':'application/pdf','base64':True},'PDF generado correctamente.'
        except Exception:
            app.server.logger.exception('Error descargando informe PDF')
            return no_update,'No se pudo descargar el PDF. Revisa la terminal.'

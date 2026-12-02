"""Identificación local de periodo y ruta en preguntas del asistente."""
import re
import unicodedata
from datetime import date

MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()


def normalizar(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto.lower()) if unicodedata.category(c) != 'Mn')


def resolver_alcance(pregunta, meses, rutas):
    if not meses:
        raise ValueError('No hay periodos disponibles en PostgreSQL.')
    meses = sorted(meses, reverse=True)
    texto = normalizar(pregunta)
    mes = meses[0]
    encontrados = set()
    for m in re.finditer(r'\b(\d{4})-(0[1-9]|1[0-2])(?:-\d{2})?\b', texto):
        encontrados.add(f'{m[1]}-{m[2]}-01')
    for m in re.finditer(r'\b('+'|'.join(MESES)+r'|setiembre)\b(?:\s+(?:de\s+)?(\d{4}))?', texto):
        numero = MESES.index(m[1].replace('setiembre','septiembre')) + 1
        opciones = [x for x in meses if int(x[5:7]) == numero]
        if m[2]:
            encontrados.add(f'{m[2]}-{numero:02d}-01')
        elif len(opciones)==1:
            encontrados.add(opciones[0])
        elif len(opciones)>1:
            raise ValueError('Indica el año del mes solicitado en tu pregunta.')
        else:
            raise ValueError('No hay datos para el mes solicitado.')
    if len(encontrados)>1:
        raise ValueError('Por ahora se analiza un mes por consulta. Escribe un solo mes; la comparación con el mes anterior sí está disponible.')
    if encontrados:
        mes = next(iter(encontrados))
    elif re.search(r'\b(?:mes anterior|mes pasado)\b', texto) and not re.search(r'\b(?:frente|respecto|compar|variacion|crecimiento|comport)', texto):
        d = date.fromisoformat(mes)
        mes = f'{d.year - (d.month == 1):04d}-{(d.month-2)%12+1:02d}-01'
    elif re.search(r'\b(?:hoy|ayer|este mes|mes actual|ano actual|este ano|anual|trimestre|semestre|todo el periodo|todo el ano|ultimos\s+\d+\s+meses)\b', texto):
        raise ValueError('El asistente analiza meses registrados. Escribe el mes y año que deseas consultar.')
    elif re.search(r'\b20\d{2}\b', texto):
        raise ValueError('Indica también el mes; las consultas anuales no están habilitadas en el asistente.')
    if mes not in meses:
        raise ValueError('No hay datos registrados para el periodo solicitado.')
    codigos = {normalizar(c): c for c,_ in rutas}
    mencionadas = set(re.findall(r'\br\s*\d+\b', texto))
    mencionadas = {x.replace(' ','') for x in mencionadas}
    if mencionadas - codigos.keys():
        raise ValueError('Una de las rutas solicitadas no existe en el catálogo.')
    for c,n in rutas:
        nombre = normalizar(n or '').strip()
        if nombre and re.search(r'\b'+re.escape(nombre)+r'\b', texto):
            mencionadas.add(normalizar(c))
    seleccion = [codigos[c] for c in sorted(mencionadas)]
    if len(seleccion)>1 and 'compar' not in texto:
        raise ValueError('Indica una ruta o pide una comparación de rutas.')
    if len(seleccion)>1:
        pregunta += ' Comparación de rutas ' + ' y '.join(seleccion) + '.'
    elif seleccion and 'compar' in texto and 'ruta' in texto:
        raise ValueError('Indica las dos rutas que deseas comparar.')
    ruta = seleccion[0] if len(seleccion)==1 else None
    return pregunta, mes, ruta

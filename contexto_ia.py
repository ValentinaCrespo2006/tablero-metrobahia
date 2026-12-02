
"""Contexto de datos reales para MetroBahía AI."""

import json
import logging
import re
import unicodedata
from datetime import date
from decimal import Decimal
from contextlib import closing

from persistencia import conectar
from indicadores import obtener_indicadores
from ollama_cliente import consultar_ollama, ModeloOcupado
from semaforos import color_semaforo


def formato_cop(valor):
    return f"${valor:,.0f}".replace(",", ".") + " COP"


def formato_numero(valor):
    return f"{valor:,}".replace(",", ".")


def formato_porcentaje(valor):
    if valor is None:
        return "N/D"

    return f"{valor:.2f}".replace(".", ",") + " %"


def normalizar(texto):
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower())
        if unicodedata.category(c) != "Mn"
    )


def respuesta_conversacional(pregunta):

    texto = normalizar(pregunta).strip()

    for signo in ("¿", "?", "¡", "!", ".", ","):
        texto = texto.replace(signo, "")

    texto = " ".join(texto.split())

    saludos = {
        "hola",
        "buenas",
        "buenos dias",
        "buenas tardes",
        "buenas noches",
        "hola como estas",
        "como estas",
        "hola metrobahia",
        "hola metrobahia ai",
        "hey",
        "saludos"
    }

    identidad = {
        "que eres",
        "quien eres",
        "como te llamas",
        "cual es tu nombre",
        "presentate",
        "hablame de ti",
        "eres una inteligencia artificial",
        "que es metrobahia ai",
        "quien es metrobahia ai"
    }

    capacidades = {
        "que puedes hacer",
        "para que sirves",
        "que haces",
        "como me puedes ayudar",
        "en que me puedes ayudar",
        "cuales son tus funciones",
        "cuales son tus capacidades",
        "ayuda",
        "como funcionas"
    }

    agradecimientos = {
        "gracias",
        "muchas gracias",
        "excelente",
        "perfecto",
        "muy bien",
        "genial",
        "gracias por tu ayuda"
    }

    despedidas = {
        "adios",
        "hasta luego",
        "hasta pronto",
        "nos vemos",
        "chao"
    }

    if texto in saludos:
        return (
            "¡Hola! Bienvenido a MetroBahía AI.\n\n"
            "Soy el asistente virtual de inteligencia de "
            "negocios de MetroBahía. Puedo ayudarte a comprender "
            "los datos operativos y financieros del sistema.\n\n"
            "¿Qué te gustaría analizar hoy?"
        )

    if texto in identidad:
        return (
            "Soy MetroBahía AI, el asistente virtual de "
            "inteligencia de negocios de MetroBahía.\n\n"

            "Mi propósito es transformar los datos operativos "
            "y financieros en información útil para facilitar "
            "la toma de decisiones.\n\n"

            "¿En qué puedo ayudarte?\n\n"

            "• Consultar ingresos y analizar su evolución.\n"
            "• Evaluar el cumplimiento de los despachos.\n"
            "• Identificar rutas y franjas de mayor demanda.\n"
            "• Detectar indicadores críticos y alertas.\n"
            "• Comparar el desempeño operativo de las rutas.\n"
            "• Formular recomendaciones estratégicas.\n\n"

            "Utilizo información registrada en PostgreSQL, "
            "procesamiento de datos mediante Python y tecnología "
            "de inteligencia artificial Qwen 2.5 a través "
            "de Ollama.\n\n"

            "Estoy diseñado para ayudarte a comprender mejor "
            "las operaciones de MetroBahía.\n\n"

            "¿Qué te gustaría consultar?"
        )

    if texto in capacidades:
        return (
            "Puedo ayudarte a analizar la información operativa "
            "y financiera de MetroBahía.\n\n"

            "Mis principales capacidades son:\n\n"

            "• Análisis financiero y evolución de ingresos.\n"
            "• Evaluación del cumplimiento de despachos.\n"
            "• Análisis de presión de demanda.\n"
            "• Identificación de indicadores críticos.\n"
            "• Comparación del desempeño entre rutas.\n"
            "• Interpretación de indicadores de gestión.\n"
            "• Recomendaciones para mejorar las operaciones.\n\n"

            "Puedes realizar preguntas en lenguaje natural, "
            "indicando el mes o la ruta que deseas consultar, "
            "sin necesidad de seleccionar filtros manualmente.\n\n"

            "Mis respuestas se fundamentan en los datos "
            "disponibles en el sistema. Las interpretaciones "
            "generadas por IA deben verificarse con el tablero."
        )

    if texto in agradecimientos:
        return (
            "¡Con mucho gusto! Espero que la información "
            "te resulte útil para el análisis de las "
            "operaciones de MetroBahía."
        )

    if texto in despedidas:
        return (
            "¡Hasta pronto! Gracias por utilizar MetroBahía AI."
        )

    return None


def obtener_contexto(
    mes="2026-10-01",
    ruta=None,
    incluir_rutas=True
):

    mes = date.fromisoformat(str(mes))

    if mes.day != 1:
        raise ValueError(
            "El periodo debe comenzar el primer día del mes."
        )

    indicadores = obtener_indicadores(mes.isoformat(), ruta)

    parametros = {
        "mes": mes,
        "ruta": ruta
    }

    with closing(conectar()) as conn:

        conn.set_session(readonly=True)

        with conn.cursor() as cur:

            # Ingresos y validaciones del periodo.
            cur.execute("""
                SELECT
                    COUNT(*),
                    COALESCE(SUM(v.valor_pasaje), 0)
                FROM public.validaciones v
                JOIN public.estaciones e USING (cod_estacion)
                WHERE v.fecha_hora >= %(mes)s
                  AND v.fecha_hora < %(mes)s + INTERVAL '1 month'
                  AND (
                      %(ruta)s::text IS NULL
                      OR e.ruta = %(ruta)s
                  )
            """, parametros)

            validaciones, ingresos = cur.fetchone()

            # Ingresos del mes anterior.
            cur.execute("""
                SELECT COALESCE(SUM(v.valor_pasaje), 0)
                FROM public.validaciones v
                JOIN public.estaciones e USING (cod_estacion)
                WHERE v.fecha_hora >= %(mes)s - INTERVAL '1 month'
                  AND v.fecha_hora < %(mes)s
                  AND (
                      %(ruta)s::text IS NULL
                      OR e.ruta = %(ruta)s
                  )
            """, parametros)

            ingresos_anteriores = cur.fetchone()[0]

            # Catálogo de rutas.
            cur.execute("""
                SELECT cod_ruta
                FROM public.rutas
                ORDER BY cod_ruta
            """)

            rutas = [fila[0] for fila in cur.fetchall()]

    ingresos = Decimal(str(ingresos))
    ingresos_anteriores = Decimal(str(ingresos_anteriores))

    variacion = ingresos - ingresos_anteriores

    crecimiento = (
        variacion / ingresos_anteriores * 100
        if ingresos_anteriores != 0
        else None
    )

    indicadores_por_ruta = {}

    for codigo in rutas if incluir_rutas else []:

        indicadores_por_ruta[codigo] = (
            indicadores
            if codigo == ruta
            else obtener_indicadores(mes.isoformat(), codigo)
        )

    contexto = {
        "empresa": "MetroBahía",
        "periodo": mes.isoformat(),
        "ruta_seleccionada": ruta or "Todas las rutas",
        "moneda": "COP",
        "validaciones": validaciones,

        "ingresos_actuales": ingresos,
        "ingresos_mes_anterior": ingresos_anteriores,
        "variacion_ingresos_cop": variacion,
        "crecimiento_ingresos_pct": crecimiento,

        "cifras_verificadas": {
            "ingresos_actuales": formato_cop(ingresos),

            "ingresos_mes_anterior": formato_cop(
                ingresos_anteriores
            ),

            "variacion_ingresos": formato_cop(variacion),

            "crecimiento_mensual": formato_porcentaje(
                crecimiento
            ),

            "validaciones": formato_numero(validaciones)
        },

        "indicadores": indicadores,
        "indicadores_por_ruta": indicadores_por_ruta,

        "metas_operativas": {
            "cumplimiento_despachos": "Mayor o igual al 97%",
            "validaciones_dia_habil": "Mayor o igual a 200",
            "crecimiento_ingresos": "Mayor o igual al 0%",
            "deficit_diario": "Menor o igual a 3",
            "tarifa_reducida": "Entre 23% y 27%",
            "presion_demanda": "Menor o igual a 2"
        },

        "notas": [
            "R3 no tiene estaciones asociadas en el catálogo.",
            "La ausencia de demanda observable no equivale a cero demanda.",
            "La presión utiliza validaciones con hora conocida.",
            "Las metas por ruta utilizan provisionalmente los límites generales."
        ]
    }

    return contexto


def respuesta_financiera(datos):

    actual = datos["ingresos_actuales"]
    anterior = datos["ingresos_mes_anterior"]
    variacion = datos["variacion_ingresos_cop"]
    crecimiento = datos["crecimiento_ingresos_pct"]

    meses = [
        "enero", "febrero", "marzo", "abril",
        "mayo", "junio", "julio", "agosto",
        "septiembre", "octubre", "noviembre",
        "diciembre"
    ]

    periodo = date.fromisoformat(datos["periodo"])

    nombre_periodo = (
        f"{meses[periodo.month - 1]} de {periodo.year}"
    )

    if variacion > 0:
        comportamiento = "un incremento"

    elif variacion < 0:
        comportamiento = "una disminución"

    else:
        comportamiento = "ninguna variación"

    respuesta = (
        f"Análisis de ingresos\n\n"
        f"Durante {nombre_periodo}, MetroBahía registró "
        f"ingresos por {formato_cop(actual)}.\n\n"

        f"Ruta: {datos['ruta_seleccionada']}\n"
        f"Ingresos del periodo: {formato_cop(actual)}\n"
        f"Ingresos del mes anterior: {formato_cop(anterior)}\n"
        f"Variación monetaria: {formato_cop(variacion)}\n"
        f"Crecimiento mensual: "
        f"{formato_porcentaje(crecimiento)}\n"
        f"Validaciones registradas: "
        f"{formato_numero(datos['validaciones'])}\n\n"

        f"Interpretación\n\n"
        f"Los ingresos presentaron {comportamiento} "
        f"respecto al mes anterior."
    )

    if crecimiento is None:
        respuesta += (
            " No es posible calcular el crecimiento "
            "porcentual porque los ingresos del periodo "
            "anterior son cero."
        )

    respuesta += (
        "\n\nFuente: Datos consultados directamente "
        "en PostgreSQL."
    )

    return respuesta


def valor_texto(fila):

    valor = fila["valor"]

    if valor is None:
        return "N/D"

    nombre = normalizar(fila["indicador"])

    sufijo = (
        " %"
        if nombre.startswith(
            ("cumplimiento", "crecimiento", "participacion")
        )
        else ""
    )

    return f"{valor:.2f}".replace(".", ",") + sufijo


def estado(fila):

    return color_semaforo(
        fila["indicador"],
        fila["valor"]
    )


def es_presion(fila):

    return normalizar(
        fila["indicador"]
    ).startswith("presion")


def responder_operativo(texto, datos):

    filas = datos["indicadores"]
    por_ruta = datos["indicadores_por_ruta"]

    fuente = (
        "\n\nFuente: PostgreSQL y semáforos del tablero."
    )

    # Comparación de rutas.

    if "compar" in texto and "ruta" in texto:

        codigos = list(
            dict.fromkeys(
                re.findall(r"\br\d+\b", texto)
            )
        )

        codigos = (
            [c.upper() for c in codigos]
            or list(por_ruta)
        )

        if any(c not in por_ruta for c in codigos):
            return (
                "Una de las rutas solicitadas "
                "no existe en el catálogo."
            )

        salida = [
            "Comparación de rutas — " + datos["periodo"]
        ]

        for codigo in codigos:

            salida.append("\n" + codigo)

            salida.extend(
                f"{f['indicador']}: "
                f"{valor_texto(f)} ({estado(f)})"
                for f in por_ruta[codigo]
            )

        if len(codigos) == 2:

            a, b = codigos

            criterios = [
                ("cumplimiento", "cumplimiento", False),
                ("deficit", "déficit diario", True)
            ]

            for prefijo, etiqueta, menor in criterios:

                valores = [
                    next(
                        (
                            f["valor"]
                            for f in por_ruta[c]
                            if normalizar(
                                f["indicador"]
                            ).startswith(prefijo)
                        ),
                        None
                    )
                    for c in (a, b)
                ]

                x, y = valores

                if x is not None and y is not None:

                    if x == y:

                        salida.append(
                            f"\nAmbas rutas tienen "
                            f"el mismo {etiqueta}."
                        )

                    else:

                        mejor = (
                            a
                            if (x < y if menor else x > y)
                            else b
                        )

                        salida.append(
                            f"\n{mejor} presenta "
                            f"{'menor' if menor else 'mayor'} "
                            f"{etiqueta}."
                        )

        return "\n".join(salida) + fuente

    # Mayor presión de demanda.

    if "presion" in texto and any(
        w in texto
        for w in ("mayor", "maxim", "mas alta")
    ):

        candidatos = [
            (f["valor"], codigo, f)
            for codigo, lista in por_ruta.items()

            if datos["ruta_seleccionada"] in (
                "Todas las rutas",
                codigo
            )

            for f in lista
            if es_presion(f) and f["valor"] is not None
        ]

        if not candidatos:
            return (
                "No hay datos de presión disponibles."
                + fuente
            )

        maximo = max(
            valor
            for valor, codigo, fila in candidatos
        )

        salida = [
            "Mayor presión de demanda por ruta y franja:"
        ]

        salida.extend(
            f"{codigo}: {f['indicador']} — "
            f"{valor_texto(f)} ({estado(f)})"

            for valor, codigo, f in candidatos
            if valor == maximo
        )

        return (
            "\n".join(salida)
            + "\nLa presión mide validaciones por despacho "
              "realizado, no ocupación física."
            + fuente
        )

    # Indicadores críticos.

    if any(
        w in texto
        for w in ("critic", "semaforo", "estado rojo")
    ):

        rojos = [
            f for f in filas
            if estado(f) == "rojo"
        ]

        salida = [
            "Indicadores en estado crítico — "
            + datos["ruta_seleccionada"]
        ]

        salida.extend(
            f"{f['indicador']}: {valor_texto(f)} (rojo)"
            for f in rojos
        )

        if not rojos:

            salida.append(
                "No hay indicadores en rojo para este filtro."
            )

        salida.append("\nOtros estados:")

        salida.extend(
            f"{f['indicador']}: "
            f"{valor_texto(f)} ({estado(f)})"

            for f in filas
            if estado(f) != "rojo"
        )

        return "\n".join(salida) + fuente

    # Recomendaciones para mejorar los despachos.

    if "despacho" in texto and any(
        w in texto
        for w in ("recomend", "mejor", "optim")
    ):

        salida = [
            "Recomendaciones para mejorar los despachos — "
            + datos["ruta_seleccionada"]
        ]

        for f in filas:

            nombre = normalizar(f["indicador"])
            color = estado(f)

            if color not in ("amarillo", "rojo"):
                continue

            if nombre.startswith("cumplimiento"):

                consejo = (
                    "Revisar las causas de incumplimiento "
                    "y ajustar la programación a los "
                    "recursos disponibles."
                )

            elif nombre.startswith("deficit"):

                consejo = (
                    "Registrar las causas de despachos "
                    "no realizados y priorizar su recuperación."
                )

            elif es_presion(f):

                consejo = (
                    "Evaluar la redistribución de despachos "
                    "hacia esta franja según la demanda "
                    "y los recursos disponibles."
                )

            else:
                continue

            salida.append(
                f"\n{f['indicador']}: "
                f"{valor_texto(f)} ({color}).\n"
                f"{consejo}"
            )

        if len(salida) == 1:

            salida.append(
                "Mantener el seguimiento de los indicadores "
                "y verificar los datos faltantes."
            )

        salida.append(
            "\nVerificar disponibilidad de vehículos y "
            "personal antes de modificar el servicio. "
            "No se infiere ocupación física a partir "
            "de la presión."
        )

        return "\n".join(salida) + fuente

    return None


def respuesta_indicador_directa(texto, datos):
    filas = datos["indicadores"]
    fuente = "\n\nFuente: PostgreSQL y semáforos del tablero."
    if any(w in texto for w in ("compar", "recomend", "optim", "mejor", "diagnostic", "interpreta", "analiza")):
        return None
    prefijos = []
    for palabra, prefijo in (("cumplimiento", "cumplimiento"),
                            ("deficit", "deficit"),
                            ("tarifa reducida", "participacion"),
                            ("dia habil", "validaciones"),
                            ("dias habiles", "validaciones"),
                            ("crecimiento", "crecimiento")):
        if palabra in texto:
            prefijos.append(prefijo)
    if "presion" in texto and not any(w in texto for w in ("mayor", "mas alta", "ruta presenta", "por ruta")):
        presiones = [f for f in filas if es_presion(f)]
        if "maxim" in texto:
            disponibles = [f for f in presiones if f["valor"] is not None]
            if not disponibles:
                return "Presión máxima: N/D." + fuente
            f = max(disponibles, key=lambda x: x["valor"])
            return f"Presión máxima: {valor_texto(f)} validaciones por despacho ({estado(f)}). {f['indicador']}." + fuente
        return "\n".join(f"{f['indicador']}: {valor_texto(f)} ({estado(f)})" for f in presiones) + fuente
    if prefijos:
        seleccion = [f for f in filas if normalizar(f["indicador"]).startswith(tuple(prefijos))]
        if seleccion:
            return "\n".join(f"{f['indicador']}: {valor_texto(f)} ({estado(f)})" for f in seleccion) + fuente
    if "despacho" in texto:
        f = next((f for f in filas if normalizar(f["indicador"]).startswith("cumplimiento")), None)
        if f and any(w in texto for w in ("cuant", "numero", "total")):
            realizados, programados = f.get("numerador"), f.get("denominador")
            if realizados is not None and programados is not None:
                return (f"Despachos programados: {formato_numero(int(programados))}\n"
                        f"Despachos realizados: {formato_numero(int(realizados))}\n"
                        f"Despachos no realizados: {formato_numero(int(programados-realizados))}" + fuente)
    if "validacion" in texto and any(w in texto for w in ("cuant", "total", "numero")):
        return f"Validaciones registradas: {formato_numero(datos['validaciones'])}." + fuente
    return None


def resumen_verificado(datos):
    return "\n".join(f"{f['indicador']}: {valor_texto(f)} ({estado(f)})" for f in datos["indicadores"])


def responder_pregunta(
    pregunta,
    mes="2026-10-01",
    ruta=None
):

    if not pregunta or not pregunta.strip():
        raise ValueError("Escribe una pregunta.")

    # Respuestas inmediatas de presentación y cortesía.

    conversacional = respuesta_conversacional(pregunta)

    if conversacional is not None:
        return conversacional

    texto = normalizar(pregunta)

    comparar = (
        "compar" in texto
        and "ruta" in texto
    )

    max_presion = (
        "presion" in texto
        and any(
            w in texto
            for w in ("mayor", "maxim", "mas alta")
        )
    )

    financiero = any(
        w in texto
        for w in (
            "ingreso",
            "recaudo",
            "recaudacion",
            "facturacion"
        )
    )

    datos = obtener_contexto(
        mes,
        ruta,
        incluir_rutas=(
            comparar
            or max_presion
            or ("ruta" in texto and "presion" in texto)
        )
    )

    respuesta = respuesta_indicador_directa(texto, datos)
    if respuesta is not None:
        return respuesta

    respuesta = responder_operativo(texto, datos)

    if respuesta is not None:
        return respuesta

    if financiero:
        return respuesta_financiera(datos)

    # Consultas abiertas mediante Ollama.

    # Contexto compacto: valores formateados, sin duplicar filas SQL.
    contexto = (
        f"Periodo: {datos['periodo']} | Ruta: {datos['ruta_seleccionada']}\n"
        + resumen_verificado(datos)
        + "\nCifras: " + json.dumps(datos["cifras_verificadas"], ensure_ascii=False)
        + "\nMetas: " + json.dumps(datos["metas_operativas"], ensure_ascii=False)
        + "\nN/D no significa cero. Presión no mide ocupación física. Metas por ruta provisionales."
        + ("\nIndicadores por ruta:\n" + "\n".join(
            codigo + ": " + "; ".join(f"{f['indicador']}: {valor_texto(f)} ({estado(f)})" for f in filas)
            for codigo, filas in datos["indicadores_por_ruta"].items()
        ) if datos["indicadores_por_ruta"] else "")
    )
    try:
        return consultar_ollama(pregunta, contexto).replace("*", "").replace("#", "")
    except ModeloOcupado:
        return ("El modelo está ocupado. Puedes consultar indicadores e ingresos directamente. "
                "Intenta nuevamente para obtener un análisis generativo.")
    except RuntimeError as error:
        logging.getLogger(__name__).warning("Ollama no disponible: %s", error)
        return ("No fue posible generar el análisis con Ollama. "
                "Los indicadores verificados siguen disponibles:\n" + resumen_verificado(datos))


if __name__ == "__main__":

    print("=" * 60)
    print("METROBAHÍA AI - INTEGRACIÓN CON POSTGRESQL")
    print("=" * 60)

    datos = obtener_contexto()

    print("\nPeriodo:", datos["periodo"])

    print(
        "Validaciones:",
        formato_numero(datos["validaciones"])
    )

    print(
        "Ingresos actuales:",
        formato_cop(datos["ingresos_actuales"])
    )

    print(
        "Ingresos anteriores:",
        formato_cop(datos["ingresos_mes_anterior"])
    )

    print(
        "Variación monetaria:",
        formato_cop(datos["variacion_ingresos_cop"])
    )

    print(
        "Crecimiento mensual:",
        formato_porcentaje(
            datos["crecimiento_ingresos_pct"]
        )
    )

    pregunta = (
        "¿Cuánto ingresó MetroBahía en octubre de 2026 "
        "y cómo se comportaron sus ingresos frente "
        "al mes anterior?"
    )

    print("\nPregunta:", pregunta)

    print("\nRespuesta de MetroBahía AI:\n")

    print(responder_pregunta(pregunta))

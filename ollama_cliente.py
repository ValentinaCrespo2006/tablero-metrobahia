
"""MetroBahía AI - Cliente local de Ollama."""

import os
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv(
    "OLLAMA_URL", "http://127.0.0.1:11434"
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL", "qwen2.5:3b"
)

OLLAMA_TIMEOUT = int(
    os.getenv("OLLAMA_TIMEOUT", "180")
)


def consultar_ollama(pregunta, contexto=""):
    datos = {
        "model": OLLAMA_MODEL,
        "system": (
            "Eres MetroBahía AI, un asistente especializado "
            "en inteligencia de negocios y transporte público. "
            "Responde en español, de forma clara y profesional. "
            "Utiliza únicamente los datos proporcionados para "
            "afirmaciones específicas sobre MetroBahía. "
            "No inventes cifras ni indicadores. "
            "Si faltan datos, indícalo claramente. "
            "Distingue los resultados de las recomendaciones."
        ),
        "prompt": (
            f"Contexto disponible:\n{contexto}\n\n"
            f"Pregunta del usuario:\n{pregunta}"
        ),
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 512,
            "num_thread": 4
        }
    }

    solicitud = Request(
        f"{OLLAMA_URL}/api/generate",
        data=json.dumps(datos).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(
            solicitud, timeout=OLLAMA_TIMEOUT
        ) as respuesta:
            resultado = json.loads(
                respuesta.read().decode("utf-8")
            )

        texto = resultado.get("response", "").strip()

        if not texto:
            raise RuntimeError(
                "Ollama devolvió una respuesta vacía."
            )

        return texto

    except HTTPError as error:
        raise RuntimeError(
            f"Error de la API de Ollama: {error.code}"
        ) from error

    except (URLError, TimeoutError) as error:
        raise RuntimeError(
            "No fue posible conectar con Ollama. "
            "Verifica que el servicio esté ejecutándose."
        ) from error


if __name__ == "__main__":
    print("=" * 55)
    print("METROBAHÍA AI - PRUEBA DE CONEXIÓN")
    print("=" * 55)
    print(f"Modelo: {OLLAMA_MODEL}")
    print(f"Servidor: {OLLAMA_URL}")
    print()

    contexto = (
        "Periodo: octubre de 2026. "
        "Ingresos registrados: 15404700 COP. "
        "Validaciones registradas: 5842. "
        "Crecimiento mensual de ingresos: 1.25%."
    )

    pregunta = (
        "¿Cuánto ingresó MetroBahía en octubre de 2026 "
        "y cómo se comportaron sus ingresos "
        "frente al mes anterior?"
    )

    print(f"Pregunta: {pregunta}")
    print()

    try:
        print("Respuesta de MetroBahía AI:")
        print(consultar_ollama(pregunta, contexto))
    except RuntimeError as error:
        print(f"Error: {error}")

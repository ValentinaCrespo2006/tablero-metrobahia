"""Pruebas sin red ni escrituras en PostgreSQL para la corrección IA."""
from decimal import Decimal
import pytest
import contexto_ia as contexto
import ollama_cliente as cliente


def fila(nombre, valor, numerador=None, denominador=None):
    return {'indicador': nombre, 'valor': Decimal(str(valor)) if valor is not None else None,
            'numerador': numerador, 'denominador': denominador}


@pytest.fixture
def datos(monkeypatch):
    filas = [fila('Cumplimiento de despachos (%)', '95.56', 3333, 3488),
             fila('Validaciones por dia habil', '219.91'),
             fila('Crecimiento mensual de ingresos (%)', '1.25'),
             fila('Deficit diario de despachos', '5.00'),
             fila('Participacion de tarifa reducida (%)', '25.06'),
             fila('Presion - Pico mañana', '2.65'), fila('Presion - Valle', '1.82'),
             fila('Presion - Pico tarde', '2.43'), fila('Presion - Noche', '1.01')]
    data = {'indicadores': filas, 'indicadores_por_ruta': {}, 'periodo': '2026-10-01',
            'ruta_seleccionada': 'Todas las rutas', 'validaciones': 5842,
            'ingresos_actuales': Decimal(15404700), 'ingresos_mes_anterior': Decimal(15214200),
            'variacion_ingresos_cop': Decimal(190500), 'crecimiento_ingresos_pct': Decimal('1.25'),
            'cifras_verificadas': {'ingresos_actuales': '$15.404.700 COP'}, 'metas_operativas': {}}
    monkeypatch.setattr(contexto, 'obtener_contexto', lambda *a, **kw: data)
    return data


@pytest.mark.parametrize('pregunta, esperado', [
    ('¿Cuál fue el cumplimiento de despachos en octubre de 2026?', '95,56 %'),
    ('¿Cuál fue el promedio de validaciones por día hábil?', '219,91'),
    ('¿Cuál fue el déficit diario de despachos?', '5,00'),
    ('¿Cuál fue la participación de tarifa reducida?', '25,06 %'),
    ('¿Cuál fue la presión máxima por franja?', '2,65'),
    ('¿Cuántos despachos se programaron?', '3.488'),
    ('¿Cuántos despachos se realizaron?', '3.333'),
    ('¿Cuántas validaciones se registraron?', '5.842'),
    ('¿Cuáles fueron los ingresos de octubre?', '$15.404.700'),
    ('¿Cuál fue el crecimiento mensual de ingresos?', '1,25 %'),
])
def test_consulta_directa_con_modelo_ocupado(datos, pregunta, esperado, monkeypatch):
    def no_generar(*a, **kw):
        pytest.fail('Una consulta directa no debe llamar a Ollama')
    monkeypatch.setattr(contexto, 'consultar_ollama', no_generar)
    assert cliente._modelo_lock.acquire(blocking=False)
    try:
        assert esperado in contexto.responder_pregunta(pregunta)
    finally:
        cliente._modelo_lock.release()


def test_modelo_ocupado_no_intenta_http(monkeypatch):
    monkeypatch.setattr(cliente, 'urlopen', lambda *a, **kw: pytest.fail('No debe acceder a HTTP'))
    assert cliente._modelo_lock.acquire(blocking=False)
    try:
        with pytest.raises(cliente.ModeloOcupado):
            cliente.generar_ollama({'model': 'prueba'})
    finally:
        cliente._modelo_lock.release()


def test_timeout_libera_bloqueo(monkeypatch):
    def timeout(*a, **kw):
        raise TimeoutError('simulado')
    monkeypatch.setattr(cliente, 'urlopen', timeout)
    with pytest.raises(RuntimeError):
        cliente.consultar_ollama('Prueba')
    assert cliente._modelo_lock.acquire(blocking=False)
    cliente._modelo_lock.release()


def test_fallback_modelo_ocupado(datos):
    assert cliente._modelo_lock.acquire(blocking=False)
    try:
        assert 'modelo está ocupado' in contexto.responder_pregunta('¿Qué estrategia propones?')
    finally:
        cliente._modelo_lock.release()


def test_fallback_timeout(datos, monkeypatch):
    def error(*a, **kw):
        raise RuntimeError('timeout simulado')
    monkeypatch.setattr(contexto, 'consultar_ollama', error)
    assert '95,56 %' in contexto.responder_pregunta('¿Qué estrategia propones?')


def test_contexto_compacto(datos, monkeypatch):
    def generar(pregunta, ctx):
        assert '95,56 %' in ctx
        assert '15.404.700' in ctx
        assert 'numerador' not in ctx
        return 'Análisis de prueba'
    monkeypatch.setattr(contexto, 'consultar_ollama', generar)
    assert contexto.responder_pregunta('¿Qué estrategia propones?') == 'Análisis de prueba'


def test_presion_sin_datos(datos):
    datos['indicadores'] = [fila('Presion - Pico mañana', None)]
    assert 'N/D' in contexto.responder_pregunta('¿Cuál fue la presión máxima?')

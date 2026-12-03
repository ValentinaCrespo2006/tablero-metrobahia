# Registro de decisiones — MetroBahía

Universidad Autónoma del Caribe · Inteligencia de Negocios · Grupo 3 · 2026-II

Registro retrospectivo elaborado el 3 de diciembre de 2026 a partir de las actividades y evidencias disponibles. Las fechas indican la etapa documentada, no una firma o aprobación del cliente. Los roles asignados no sustituyen el registro de contribuciones efectivas.

| ID | Etapa | Decisión | Justificación | Estado / evidencia |
|---|---|---|---|---|
| D01 | M1 | Centralizar seis indicadores principales y cuatro franjas de presión. | Apoyar decisiones operativas y financieras del Cliente 2. | Implementado; metas por ruta provisionales. |
| D02 | M2 | PostgreSQL y ETL en Python para Excel/CSV; normalizar valores recuperables y rechazar inconsistencias. | Integridad y trazabilidad sin alterar originales. | Implementado; historial de cargas y rechazos. |
| D03 | M2 | Conservar tablas cargas/rechazos y vistas archivo_carga/fila_rechazada. | Facilitar consultas de trazabilidad. | Implementado. |
| D04 | M2 | Documentar dos recargas accidentales retiradas manualmente del historial local. | Transparencia sobre la intervención; se conservaron registros válidos. | Sujeto a revisión docente; no repetir este procedimiento. |
| D05 | M3 | Dash/Plotly y cálculo SQL con semáforos y N/D. | Interactividad, consistencia y distinción entre ausencia de datos y cero. | Implementado. |
| D06 | M3 | Flask-Login, hash bcrypt, perfiles y expiración de sesión. | Restringir funciones administrativas y proteger credenciales. | Implementado; evidencias de seguridad. |
| D07 | M3 | Arquitectura híbrida SQL/Python y Ollama Qwen 2.5 3B. | Respuestas numéricas determinísticas y apoyo generativo para preguntas abiertas. | Implementado; recomendaciones requieren revisión humana. |
| D08 | 02/12/2026 | Publicar en AWS EC2 con Nginx, Gunicorn y HTTPS; servicios internos no públicos. | Permitir evaluación remota sin depender del computador local. | Desplegado; acceso móvil LTE comprobado. |
| D09 | 02/12/2026 | Control compartido de generación de Ollama y consultas numéricas directas. | Reducir esperas y permitir consultas mientras se genera un análisis. | 78 pruebas aprobadas; commit fc71dfe; no equivale a prueba de carga masiva. |
| D10 | 03/12/2026 | Respaldar código y PostgreSQL antes de actualizar fechas. | Preservar datos históricos y facilitar recuperación. | Respaldo creado y catálogo legible; no publicado. |
| D11 | 03/12/2026 | Ampliar restricciones SQL hasta noviembre; aceptar específicamente el archivo de cierre en ETL conservando reglas históricas. | Procesar el archivo original del docente sin editarlo ni cambiar su nombre. | Commit 49eeaae; 5.686 leídas, 5.600 cargadas, 86 rechazadas. |
| D12 | 03/12/2026 | Mostrar N/D para indicadores dependientes de despachos de noviembre. | El cierre contiene validaciones, no despachos; evitar inferencias sin soporte. | Tablero e informe PDF verificados. |
| D13 | 03/12/2026 | Crear metrobahia_test y ampliar pruebas en 38 casos. | Verificar ETL, persistencia, cálculos manuales y acceso sin contaminar producción. | Commit 6d60d8a; 116 aprobadas en 3,90 s. |
| D14 | 03/12/2026 | Crear docente administrador y verificar acceso desde incógnito; conservar perfil consulta restringido. | Permitir evaluación de módulos administrativos y validación externa con permisos limitados. | Acceso, rechazo de contraseña incorrecta, redirección y formato bcrypt comprobados. |
| D15 | 03/12/2026 | Priorizar revisión de caída de ingresos y solicitar datos de despachos faltantes. | Ingresos -3,55 %; validaciones por día hábil 223,62 y tarifa reducida 24,04 % favorables. | Propuesta de negocio, no aprobada por el cliente. |
| D16 | 03/12/2026 | Mantener revisión humana de recomendaciones generativas. | Se observaron metas repetidas pese a estar alcanzadas y recomendaciones sobre indicadores N/D. | Limitación documentada; cifras verificadas. |
| D17 | 03/12/2026 | Registrar evidencias del cierre en docs/11_Momento4. | Facilitar la verificación académica y reproducibilidad. | Commit 70c1e74 según confirmación del integrante. |

## Referencias

- [README](../README.md)
- [Instrucciones](../INSTRUCCIONES.txt)
- [Evidencias del Momento 4](11_Momento4/)
- [Carga de noviembre](11_Momento4/captura_m4_carga_noviembre.png)
- [Pruebas finales](11_Momento4/captura_m4_pytest_116_pruebas.png)
- [Informe de IA](11_Momento4/informe_m4_ia_noviembre.pdf)

No incluir contraseñas, claves privadas ni respaldos de producción. La entrega final y la revisión integral de secretos permanecen pendientes.

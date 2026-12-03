# MetroBahía | Business Intelligence

**Universidad Autónoma del Caribe**  
**Asignatura:** Inteligencia de Negocios  
**Grupo:** 3  
**Periodo académico:** 2026-II  
**Estado:** Momento 4 — Implementación técnica y pruebas completadas; validación formal con el cliente y entrega final pendientes

![Python](https://img.shields.io/badge/Python-3.13-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue)
![Dash](https://img.shields.io/badge/Dash-4.5.2-purple)
![Ollama](https://img.shields.io/badge/Ollama-Qwen_2.5_3B-black)
![Pytest](https://img.shields.io/badge/Pruebas-116%2F116-green)
![Estado](https://img.shields.io/badge/Entorno-AWS-green)

**Acceso web:** [MetroBahía](https://3.81.174.244/) — credenciales autorizadas por canal privado.

## 1. Descripción del proyecto

MetroBahía corresponde al Cliente 2 (transporte), asignado al Grupo 3. MetroBahía es un sistema de inteligencia de negocios desarrollado para analizar la demanda, los ingresos por pasajes y el cumplimiento de despachos de un servicio de transporte.

Integra una base de datos PostgreSQL, procesos ETL, indicadores de gestión, visualizaciones interactivas, autenticación por perfiles e inteligencia artificial local para apoyar la toma de decisiones operativas y financieras.

## 2. Propósito

Centralizar la información del cliente, garantizar su calidad, facilitar la consulta de indicadores y proporcionar herramientas de análisis que permitan identificar oportunidades de mejora en la prestación del servicio de transporte.

## 3. Equipo desarrollador

| Integrante       | Rol                                      | GitHub                                                        |
| ---------------- | ---------------------------------------- | ------------------------------------------------------------- |
| Dionisio Ortega  | Líder del proyecto y analista de negocio | [dionisioortega00](https://github.com/dionisioortega00)       |
| Erick Mendoza    | Ingeniero de datos                       | [Erick0078](https://github.com/Erick0078)                     |
| Gustavo Tapias   | Diseñador de la lógica                   | [gustavo031876](https://github.com/gustavo031876)             |
| David Ospino     | Desarrollador de pantallas               | [DavidOspino2005](https://github.com/DavidOspino2005)         |
| Valentina Crespo | Responsable de calidad y despliegue      | [ValentinaCrespo2006](https://github.com/ValentinaCrespo2006) |

### Responsabilidades asignadas

Los siguientes roles corresponden a la distribución prevista del trabajo. Las contribuciones efectivas deben documentarse de acuerdo con las actividades realmente realizadas; los commits acreditan publicaciones y no necesariamente la autoría del desarrollo.

- **Dionisio Ortega:** análisis del negocio, representación del cliente, definición de indicadores, metas y documentación acumulativa.
- **Erick Mendoza:** diseño de la base de datos, procesos ETL, validación, almacenamiento y trazabilidad.
- **Gustavo Tapias:** lógica de indicadores, semáforos, filtros, autenticación y perfiles.
- **David Ospino:** diseño de interfaces, tablero, gráficas interactivas, detalle de registros y adaptación móvil.
- **Valentina Crespo:** pruebas automatizadas, calidad, control de versiones, documentación de decisiones y despliegue.

## 4. Estado del proyecto

| Momento | Alcance                                                             | Estado                                                                    |
| ------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| 1       | Análisis del cliente, indicadores, modelo de datos y boceto         | Documentado                                                               |
| 2       | Base de datos, ETL, validaciones, consultas y pruebas               | Implementado y validado localmente                                        |
| 3       | Tablero, filtros, semáforos, seguridad, IA y compatibilidad móvil   | Implementado y validado en AWS                                            |
| 4       | Pruebas, archivo de cierre, acceso docente y validación con cliente | Implementación técnica comprobada; validación formal y entrega pendientes |

La aplicación fue desplegada en AWS el 2 de diciembre de 2026. Se verificaron el acceso HTTPS, los indicadores, los perfiles, el informe PDF y el acceso móvil LTE. El cierre documental del Momento 3 y las comprobaciones adicionales de seguridad se realizaron el 2 de diciembre de 2026. El documento acumulativo fue entregado en EXIA a las 16:52 (hora colombiana). Posteriormente se publicó una mejora de rendimiento y concurrencia de MetroBahía AI, validada con 78 pruebas automatizadas en AWS. Los requerimientos académicos adicionales se mantienen sujetos a las indicaciones del docente.

## 5. Funcionalidades

- Inicio y cierre seguro de sesión.
- Acceso diferenciado por perfiles.
- Tablero de operaciones con seis indicadores principales.
- Semáforos de desempeño y metas.
- Filtros dinámicos por periodo y ruta.
- Gráfica de presión de demanda por ruta y franja.
- Gráfica de evolución mensual de ingresos.
- Consulta de registros mediante interacción con las gráficas.
- Carga de archivos Excel y CSV.
- Validación, normalización y rechazo de registros inconsistentes.
- Historial y conciliación de cargas.
- Creación, activación y desactivación de usuarios.
- Asistente conversacional MetroBahía AI.
- Análisis de indicadores con inteligencia artificial.
- Generación y descarga de informes PDF.
- Diseño adaptable a dispositivos móviles.
- Apartado de información del proyecto.
- Pruebas automatizadas con pytest.

## 6. Tecnologías utilizadas

| Tecnología         | Aplicación                                 |
| ------------------ | ------------------------------------------ |
| Python 3.13.7      | Procesamiento y lógica del sistema         |
| PostgreSQL 18      | Almacenamiento y consultas                 |
| Dash 4.5.2         | Aplicación web                             |
| Plotly             | Visualizaciones interactivas               |
| Openpyxl           | Procesamiento de Excel                     |
| Psycopg2           | Conexión con PostgreSQL                    |
| Python-dotenv      | Variables de entorno                       |
| Flask-Login 0.6.3  | Autenticación y sesiones                   |
| bcrypt 5.0.0       | Hash de contraseñas                        |
| Ollama             | Ejecución local de inteligencia artificial |
| Qwen 2.5 3B        | Modelo de lenguaje                         |
| ReportLab          | Generación de informes PDF                 |
| pytest 9.2.0       | Pruebas automatizadas                      |
| Git y GitHub       | Control de versiones                       |
| Visual Studio Code | Entorno de desarrollo                      |
| pgAdmin 4          | Administración de PostgreSQL               |

## 7. Arquitectura del sistema

```mermaid
flowchart TD
    A[Archivos Excel y CSV] --> B[Proceso ETL]
    B --> C[Validacion y normalizacion]
    C --> D[(PostgreSQL)]
    C --> E[Registro de rechazos]
    E --> D
    U[Usuario] --> F[Autenticacion Flask-Login]
    F --> G[Aplicacion Dash]
    D --> H[Consultas SQL e indicadores]
    H --> G
    G --> I[Tablero y graficas]
    G --> J[MetroBahia AI]
    G --> K[Analisis con IA]
    H --> J
    H --> K
    J --> N{Tipo de consulta}
    N -->|Numerica| O[Respuesta directa SQL y Python]
    N -->|Abierta| P[Control compartido del modelo]
    K --> P
    P --> L[Ollama - Qwen 2.5]
    K --> M[Informe PDF]
```

La arquitectura separa el almacenamiento, la lógica de negocio, la presentación, la seguridad y los componentes de inteligencia artificial.

## 8. Estructura del proyecto

```text
MetroBahia/
├── assets/
├── datos_cliente/
│   ├── rutas.xlsx
│   ├── estaciones.csv
│   ├── validaciones.xlsx
│   └── despachos.xlsx
├── docs/
│   ├── 01_Indicadores_y_semaforos/
│   ├── 02_Tablero_de_operaciones/
│   ├── 03_Inteligencia_artificial/
│   ├── 04_Seguridad/
│   ├── 05_Compatibilidad_movil/
│   ├── 06_Pruebas_automatizadas/
│   ├── 07_Modulos_administrativos/
│   ├── 08_Informacion_del_proyecto/
│   ├── 09_Documentacion/
│   ├── 10_Despliegue_AWS/
│   ├── 11_Momento4/
│   └── decisiones.md
├── deploy/
├── tests/
│   ├── test_carga.py
│   ├── test_indicadores.py
│   ├── test_seguridad.py
│   ├── test_momento4_carga.py
│   ├── test_momento4_indicadores.py
│   ├── test_momento4_integracion.py
│   └── test_momento4_acceso.py
├── .env.ejemplo
├── .gitignore
├── acerca_de.py
├── alcance_ia.py
├── analisis_ia.py
├── app.py
├── auth.py
├── carga.py
├── consultas.py
├── contexto_ia.py
├── dashboard.py
├── diagnostico_indicadores_momento3.sql
├── esquema.sql
├── indicadores.py
├── indicadores.sql
├── INSTRUCCIONES.txt
├── login.py
├── migracion_momento3.sql
├── migracion_momento4.sql
├── ollama_cliente.py
├── pantalla_ia.py
├── persistencia.py
├── pruebas_locales.txt
├── README.md
├── produccion.py
├── requirements-produccion.txt
├── requirements.txt
├── resultado_prevalidacion.json
├── semaforos.py
├── test_ia_concurrencia.py
└── usuarios.py
```

Los archivos `.env`, los entornos virtuales y los respaldos privados se mantienen fuera del repositorio.

## 9. Componentes principales

| Archivo                              | Responsabilidad                                                     |
| ------------------------------------ | ------------------------------------------------------------------- |
| app.py                               | Aplicación principal y navegación                                   |
| auth.py                              | Autenticación, autorización y sesiones                              |
| login.py                             | Interfaz y flujo de inicio y cierre de sesión                       |
| carga.py                             | Validación y normalización de datos                                 |
| persistencia.py                      | Conexión, almacenamiento y registro de cargas                       |
| consultas.py                         | Consultas de información                                            |
| dashboard.py                         | Tablero, filtros y visualizaciones                                  |
| indicadores.py                       | Ejecución de consultas de indicadores                               |
| indicadores.sql                      | Cálculos de negocio en PostgreSQL                                   |
| semaforos.py                         | Clasificación de indicadores                                        |
| usuarios.py                          | Administración de usuarios                                          |
| alcance_ia.py                        | Identificación del periodo y ruta de una consulta                   |
| contexto_ia.py                       | Clasificación de consultas, respuestas directas y contexto compacto |
| ollama_cliente.py                    | Comunicación con Ollama y control compartido de concurrencia        |
| pantalla_ia.py                       | Interfaz del asistente conversacional                               |
| analisis_ia.py                       | Análisis, recomendaciones e informes PDF                            |
| acerca_de.py                         | Información del proyecto                                            |
| esquema.sql                          | Estructura inicial de la base de datos                              |
| migracion_momento3.sql               | Actualización de la estructura para el Momento 3                    |
| migracion_momento4.sql               | Ampliación del periodo de almacenamiento a noviembre de 2026        |
| diagnostico_indicadores_momento3.sql | Comprobación de los indicadores                                     |

## 10. Base de datos

La base de datos se denomina `metrobahia` y se encuentra implementada en PostgreSQL 18.

### Tablas principales

| Tabla        | Función                            |
| ------------ | ---------------------------------- |
| rutas        | Catálogo de rutas                  |
| estaciones   | Catálogo de estaciones             |
| franjas      | Franjas horarias                   |
| validaciones | Registros de validación de pasajes |
| despachos    | Despachos programados y realizados |
| usuarios     | Usuarios y perfiles                |
| cargas       | Historial de archivos procesados   |
| rechazos     | Registros rechazados y motivos     |

Se conservan las vistas `archivo_carga` y `fila_rechazada` para consultar la información de trazabilidad.

Durante el Momento 3 se incorporaron mejoras en la estructura de usuarios e índices de consulta, preservando los registros previamente cargados.

## 11. Archivos originales del cliente

Los archivos originales se conservan sin modificaciones.

| Archivo                                              | Descripción                        |
| ---------------------------------------------------- | ---------------------------------- |
| [rutas.xlsx](datos_cliente/rutas.xlsx)               | Catálogo de rutas                  |
| [estaciones.csv](datos_cliente/estaciones.csv)       | Catálogo de estaciones             |
| [validaciones.xlsx](datos_cliente/validaciones.xlsx) | Validaciones y valores de pasajes  |
| [despachos.xlsx](datos_cliente/despachos.xlsx)       | Despachos programados y realizados |

Periodo de los cuatro archivos iniciales: noviembre de 2025 a octubre de 2026. El archivo de cierre `Cliente2_validaciones_noviembre.xlsx`, suministrado por el docente en EXIA, añade validaciones de noviembre de 2026. Se conserva su nombre y contenido original. No incluye despachos de noviembre.

## 12. Resultados del proceso ETL

| Archivo           |     Leídas |   Cargadas | Rechazadas |
| ----------------- | ---------: | ---------: | ---------: |
| rutas.xlsx        |          3 |          3 |          0 |
| estaciones.csv    |         14 |         14 |          0 |
| validaciones.xlsx |     69.930 |     68.871 |      1.059 |
| despachos.xlsx    |      4.404 |      4.345 |         59 |
| **Total**         | **74.351** | **73.233** |  **1.118** |

**Tasa de aceptación: 98,50 %.**

### Motivos de rechazo históricos (Momento 2)

| Archivo      | Motivo                 |     Filas |
| ------------ | ---------------------- | --------: |
| Validaciones | Fila duplicada         |       343 |
| Validaciones | Pasaje no numérico     |       253 |
| Validaciones | Fecha vacía            |       176 |
| Validaciones | Pasaje negativo        |       174 |
| Validaciones | Estación inexistente   |       113 |
| Despachos    | Fila duplicada         |        21 |
| Despachos    | Realizados no numérico |        15 |
| Despachos    | Fecha vacía            |        10 |
| Despachos    | Realizados negativo    |        10 |
| Despachos    | Fila SUBTOTAL          |         3 |
| **Total**    |                        | **1.118** |

La conciliación de las cuatro cargas conservadas cumple la igualdad:

Filas leídas = filas cargadas + filas rechazadas.

Durante el desarrollo se realizaron dos recargas accidentales de estaciones y validaciones, sin inserciones nuevas. Estos intentos y sus rechazos fueron retirados manualmente del historial local. Esta intervención queda documentada y sujeta a revisión del docente por las reglas de trazabilidad.

Los archivos originales y registros válidos se conservaron.

### Evidencia de carga

![Sistema de carga de datos](docs/07_Modulos_administrativos/captura_admin_carga_datos.png)

### Cierre del Momento 4 (3 de diciembre de 2026)

| Archivo                              |     Leídas |   Cargadas | Rechazadas |
| ------------------------------------ | ---------: | ---------: | ---------: |
| Cliente2_validaciones_noviembre.xlsx |      5.686 |      5.600 |         86 |
| **Acumulado de cinco cargas**        | **80.037** | **78.833** |  **1.204** |

Aceptación del cierre: 98,49 %. Aceptación acumulada: 98,50 %. Conciliación: 5.686 = 5.600 + 86. Carga desde la interfaz publicada a las 15:13:37 (Colombia), sin modificar el archivo original.

| Motivo de rechazo del cierre    |  Filas |
| ------------------------------- | -----: |
| Fila duplicada / llave repetida |     28 |
| Pasaje no numérico              |     20 |
| Fecha vacía                     |     14 |
| Pasaje negativo                 |     14 |
| Estación inexistente            |     10 |
| **Total**                       | **86** |

Evidencias: [reporte de carga](docs/11_Momento4/captura_m4_carga_noviembre.png), [rechazos](docs/11_Momento4/captura_m4_motivos_rechazo_noviembre.png) y [historial](docs/11_Momento4/captura_m4_historial_cargas.png).

## 13. Indicadores de negocio

El sistema presenta seis indicadores principales. La presión de demanda se desagrega adicionalmente en cuatro franjas horarias.

| Indicador                        | Cálculo                                                        |
| -------------------------------- | -------------------------------------------------------------- |
| Cumplimiento de despachos        | Realizados / programados × 100                                 |
| Validaciones por día hábil       | Validaciones en días hábiles / días hábiles con registros      |
| Crecimiento mensual de ingresos  | Variación respecto al mes anterior / ingresos anteriores × 100 |
| Déficit diario de despachos      | Déficit de despachos / días calendario                         |
| Participación de tarifa reducida | Validaciones con tarifa reducida / validaciones totales × 100  |
| Presión de demanda               | Validaciones / despachos realizados por franja                 |

Los cálculos se ejecutan directamente en PostgreSQL. Los filtros permiten consultar diferentes periodos y rutas.

La presión de demanda es una relación entre validaciones y despachos, no una medición directa de ocupación vehicular. Para su cálculo se consideran horas conocidas y rutas con estaciones asociadas.

La ruta R3 presenta N/D en presión por ausencia de demanda observable asociada.

### Resultados acumulados del Momento 2

| Indicador                                  | Resultado |
| ------------------------------------------ | --------: |
| Cumplimiento de despachos                  |   94,73 % |
| Validaciones por día hábil                 |    222,22 |
| Crecimiento de ingresos en octubre de 2026 |    1,25 % |
| Déficit diario                             |      5,95 |
| Participación de tarifa reducida           |   25,03 % |
| Presión pico mañana                        |      2,66 |
| Presión valle                              |      1,70 |
| Presión pico tarde                         |      2,48 |
| Presión noche                              |      1,01 |

### Resultados del Momento 3

Periodo: octubre de 2026. Todas las rutas.

| Indicador                        | Resultado | Estado    |
| -------------------------------- | --------: | --------- |
| Cumplimiento de despachos        |   95,56 % | Alerta    |
| Validaciones por día hábil       |    219,91 | Favorable |
| Crecimiento mensual de ingresos  |    1,25 % | Favorable |
| Déficit diario                   |      5,00 | Alerta    |
| Participación de tarifa reducida |   25,06 % | Favorable |
| Presión máxima por franja        |      2,65 | Crítico   |

### Presión por franja

| Franja      | Resultado |
| ----------- | --------: |
| Pico mañana |      2,65 |
| Valle       |      1,82 |
| Pico tarde  |      2,43 |
| Noche       |      1,01 |

### Resultados financieros de octubre de 2026

| Concepto                  |           Valor |
| ------------------------- | --------------: |
| Ingresos del periodo      | $15.404.700 COP |
| Ingresos del mes anterior | $15.214.200 COP |
| Variación                 |    $190.500 COP |
| Crecimiento mensual       |          1,25 % |
| Validaciones              |           5.842 |

Evidencia: [Comprobación de indicadores en Excel](docs/01_Indicadores_y_semaforos/comprobacion_indicadores.xlsx).

### Resultados del Momento 4 — noviembre de 2026, todas las rutas

| Indicador                        | Resultado | Estado    |
| -------------------------------- | --------: | --------- |
| Cumplimiento de despachos        |       N/D | Gris      |
| Validaciones por día hábil       |    223,62 | Favorable |
| Crecimiento mensual de ingresos  |   -3,55 % | Crítico   |
| Déficit diario de despachos      |       N/D | Gris      |
| Participación de tarifa reducida |   24,04 % | Favorable |
| Presión máxima por franja        |       N/D | Gris      |

5.600 validaciones; ingresos de $14.858.100 COP frente a $15.404.700 COP en octubre; variación de -$546.600 COP. No hay despachos suministrados para noviembre: N/D no equivale a cero. La serie histórica de ingresos comprende 13 meses.

[Tablero](docs/11_Momento4/captura_m4_tablero_noviembre.png) · [Gráficas](docs/11_Momento4/captura_m4_graficas_noviembre.png).

## 14. Semáforos de desempeño

| Indicador                  | Favorable   | Alerta                                  | Crítico              |
| -------------------------- | ----------- | --------------------------------------- | -------------------- |
| Cumplimiento               | ≥ 97 %      | ≥ 90 % y < 97 %                         | < 90 %               |
| Validaciones por día hábil | ≥ 200       | ≥ 150 y < 200                           | < 150                |
| Crecimiento de ingresos    | ≥ 0 %       | ≥ -2 % y < 0 %                          | < -2 %               |
| Déficit diario             | ≤ 3         | > 3 y ≤ 11                              | > 11                 |
| Tarifa reducida            | 23 % a 27 % | 21 % a 29 %, excluyendo rango favorable | Fuera de 21 % a 29 % |
| Presión de demanda         | ≤ 2         | > 2 y ≤ 2,5                             | > 2,5                |

Los datos no disponibles se identifican mediante el estado gris o N/D.

Los límites se aplican sin dejar intervalos decimales sin clasificación. Las metas generales se utilizan también en las consultas por ruta como criterio provisional de comparación.

## 15. Tablero de operaciones

El tablero integra indicadores, semáforos, filtros, gráficas y herramientas de análisis.

![Tablero de operaciones](docs/04_Seguridad/captura_perfil_admin.png)

### Gráficas interactivas

![Graficas de MetroBahia](docs/02_Tablero_de_operaciones/captura_graficas_momento3.png)

### Detalle de registros

El usuario puede seleccionar una barra de presión o un punto de ingresos para consultar los registros asociados.

- [Detalle de validaciones](docs/02_Tablero_de_operaciones/captura_detalle_validaciones.png)
- [Detalle de despachos](docs/02_Tablero_de_operaciones/captura_detalle_despachos.png)
- [Detalle de ingresos](docs/02_Tablero_de_operaciones/captura_detalle_ingresos.png)

## 16. MetroBahía AI

MetroBahía AI es un asistente conversacional integrado al tablero de operaciones.

Utiliza Ollama y el modelo Qwen 2.5 3B para complementar las consultas de negocio mediante lenguaje natural.

### Arquitectura híbrida

- PostgreSQL proporciona los datos.
- Python calcula y presenta respuestas determinísticas cuando la consulta exige cifras exactas.
- Las reglas de negocio identifican alertas y recomendaciones.
- Qwen complementa consultas abiertas y la priorización de recomendaciones.
- El usuario puede indicar el periodo y la ruta mediante lenguaje natural.

Cuando no se especifica un periodo, el sistema utiliza el último mes disponible. Si no se indica una ruta, consulta todas las rutas.

### Optimización y concurrencia (2 de diciembre de 2026)

- Las consultas numéricas reconocidas se resuelven directamente con PostgreSQL y Python, sin esperar a Ollama.
- El chat y el generador de informes comparten el control de acceso al modelo dentro del proceso de aplicación; la generación se limita a una solicitud a la vez por proceso.
- Se reduce el contexto enviado al modelo y se unifican las opciones de generación.
- Se contemplan respuestas de respaldo cuando el modelo está ocupado o supera el tiempo de espera.
- Se comprobó con usuarios simultáneos que una consulta numérica puede responder mientras otro usuario genera un análisis.
- Las preguntas abiertas siguen utilizando el modelo cuando corresponde. Se observó una respuesta en aproximadamente 30 segundos en AWS; este tiempo no es una garantía de latencia.

| Consulta comprobada                      |       Resultado |
| ---------------------------------------- | --------------: |
| Cumplimiento de octubre, todas las rutas |         95,56 % |
| Ingresos de octubre                      | $15.404.700 COP |
| Despachos programados                    |           3.488 |
| Despachos realizados                     |           3.333 |
| Presión máxima                           |            2,65 |
| Cumplimiento de octubre, R1              |         97,04 % |

La prueba de concurrencia corresponde al escenario descrito, no a una prueba de carga masiva. Las recomendaciones generadas deben contrastarse con los indicadores y metas vigentes; por ejemplo, las validaciones diarias de octubre ya superan la meta de 200.

### Ejemplos de consultas

- ¿Cuánto ingresó MetroBahía en octubre de 2026?
- ¿Cuáles son los indicadores críticos?
- ¿Qué ruta presenta mayor presión de demanda?
- Compara la ruta R1 con la ruta R2.
- ¿Qué acciones operativas se recomiendan?

### Evidencias

- [API local de Ollama](docs/03_Inteligencia_artificial/captura_api_ollama.png)
- [Integración de Ollama con Python](docs/03_Inteligencia_artificial/captura_prueba_ollama_python.png)
- [Asistente conversacional](docs/05_Compatibilidad_movil/captura_movil_ia_consulta.png)
- [Respuesta del asistente](docs/05_Compatibilidad_movil/captura_movil_ia_respuesta.png)

## 17. Análisis con inteligencia artificial

El tablero incorpora un módulo que analiza los indicadores correspondientes al periodo y ruta seleccionados.

El informe presenta:

- Resumen ejecutivo.
- Indicadores y semáforos.
- Análisis de presión de demanda.
- Evolución de ingresos.
- Hallazgos operativos.
- Recomendaciones verificables.
- Priorización de acciones mediante Qwen.
- Conclusiones y fuentes.

La aplicación utiliza ReportLab para generar informes PDF.

### Informes de ejemplo

- [Informe de inteligencia artificial](docs/03_Inteligencia_artificial/Informe_IA_MetroBahia_Evidencia_Final.pdf)
- [Informe generado desde el simulador móvil](docs/05_Compatibilidad_movil/MetroBahia_Informe_2026-09_R1-Iphone.pdf)

La inteligencia artificial se ejecuta mediante Ollama en el mismo servidor AWS en producción y en el equipo del usuario en el entorno de desarrollo local. Su tiempo de respuesta depende del equipo, la disponibilidad del modelo en memoria y la complejidad de la consulta.

Las recomendaciones constituyen apoyo a la decisión y deben ser revisadas por el responsable de operaciones.

### Validación de IA del Momento 4

El asistente reconoció noviembre sin reentrenamiento: validaciones, ingresos, variación, crecimiento, promedio hábil y tarifa reducida coincidieron con el tablero. Respondió N/D para cumplimiento y presión. En consultas abiertas se observaron recomendaciones que repiten metas ya alcanzadas o aluden a indicadores sin datos; deben revisarse antes de decidir. El informe PDF distingue N/D de cero; su conclusión menciona priorizar alertas aunque registra cero alertas y un indicador crítico.

[Análisis](docs/11_Momento4/captura_m4_ia_analisis_noviembre.png) · [Informe PDF original](docs/11_Momento4/informe_m4_ia_noviembre.pdf).

## 18. Autenticación y seguridad

La autenticación se implementa mediante Flask-Login y bcrypt.

### Perfiles

| Funcionalidad           | Administrador | Consulta |
| ----------------------- | ------------- | -------- |
| Tablero de operaciones  | Sí            | Sí       |
| Indicadores y filtros   | Sí            | Sí       |
| Gráficas y detalle      | Sí            | Sí       |
| MetroBahía AI           | Sí            | Sí       |
| Análisis e informes PDF | Sí            | Sí       |
| Carga de datos          | Sí            | No       |
| Gestión de usuarios     | Sí            | No       |
| Acerca de               | Sí            | Sí       |

### Controles implementados

- Contraseñas almacenadas mediante hash bcrypt.
- Longitud mínima de contraseña de 12 caracteres.
- Validación de usuarios activos.
- Autorización por perfiles en el servidor.
- Protección CSRF en los flujos implementados.
- Cookies de sesión HttpOnly.
- Cierre de sesión.
- Expiración por inactividad de 15 minutos.
- Duración máxima de sesión de ocho horas.
- Comprobación periódica de vigencia de sesión.
- Rechazo de acceso a usuarios desactivados.
- Variables de entorno para credenciales y claves privadas.

### Evidencias

![Inicio de sesion](docs/04_Seguridad/captura_acceso_sin_autenticacion.png)

![Perfil administrador](docs/04_Seguridad/captura_perfil_admin.png)

![Perfil consulta](docs/04_Seguridad/captura_perfil_consulta.png)

- [Pruebas de autorización](docs/04_Seguridad/captura_pruebas_autorizacion.png)
- [Pruebas de expiración](docs/04_Seguridad/captura_pruebas_expiracion_sesion.png)
- [Registro de expiración automática](docs/04_Seguridad/prueba_expiracion_automatica_sesion.txt)
- [Rechazo de usuario inactivo](docs/04_Seguridad/captura_acceso_usuario_inactivo.png)

Los controles automatizados también fueron comprobados en AWS. Se verificaron los atributos Secure, HttpOnly y SameSite=Lax de las cookies de sesión, la redirección HTTP a HTTPS y el cierre de sesión con recarga posterior. Nginx limita las solicitudes POST a `/login` a una tasa de cinco por minuto por IP, con una ráfaga de cinco solicitudes adicionales; la prueba observó HTTP 429 en las solicitudes séptima y octava. Este control complementa la autenticación y no constituye una auditoría integral de seguridad.

### Comprobaciones del Momento 4 (3 de diciembre)

Se creó `docente` con perfil administrador y se comprobó su inicio de sesión desde incógnito. Se verificaron redirección desde la raíz sin sesión, rechazo de credenciales incorrectas y ausencia de módulos administrativos para el perfil consulta. La consulta de PostgreSQL confirmó cinco registros con formato bcrypt de 60 caracteres, sin mostrar hashes ni contraseñas. Las credenciales del docente se entregan exclusivamente por el campo privado indicado en EXIA.

[Acceso docente](docs/11_Momento4/captura_m4_acceso_docente_incognito.png) · [Redirección](docs/11_Momento4/captura_m4_redireccion_sin_autenticacion.png) · [Perfil consulta](docs/11_Momento4/captura_m4_restriccion_perfil_consulta.png) · [bcrypt](docs/11_Momento4/captura_m4_verificacion_bcrypt.png).

## 19. Compatibilidad móvil

El sistema cuenta con diseño adaptable a pantallas de escritorio y dispositivos móviles.

Las pruebas del Momento 3 se realizaron mediante la emulación del iPhone 16 Pro Max en Chrome DevTools, con dimensiones lógicas de 440 × 956 píxeles.

Se verificaron diez aspectos funcionales y visuales:

1. Inicio de sesión.
2. Tablero de operaciones.
3. Indicadores y semáforos.
4. Filtros dinámicos.
5. Gráficas interactivas y detalle.
6. MetroBahía AI.
7. Análisis y descarga PDF.
8. Visualización del módulo de carga.
9. Visualización de gestión de usuarios.
10. Apartado Acerca de.

| Inicio de sesión                                                              | Tablero                                                            | Asistente                                                         |
| ----------------------------------------------------------------------------- | ------------------------------------------------------------------ | ----------------------------------------------------------------- |
| ![Login](docs/05_Compatibilidad_movil/captura_movil_login_iphone16promax.png) | ![Tablero](docs/05_Compatibilidad_movil/captura_movil_tablero.png) | ![IA](docs/05_Compatibilidad_movil/captura_movil_ia_consulta.png) |

Además de la emulación, el 2 de diciembre de 2026 se verificó el acceso desde un iPhone físico mediante LTE al servidor AWS, incluyendo el tablero. También se comprobó la generación del informe de análisis desde el iPhone. Las diez verificaciones enumeradas corresponden al alcance de la emulación; no se afirma que todas se repitieran en el dispositivo físico.

[Evidencias de compatibilidad móvil](docs/05_Compatibilidad_movil/).

## 20. Instalación y ejecución local

### Requisitos previos

- Python 3.13.
- PostgreSQL.
- pgAdmin 4.
- Visual Studio Code o editor equivalente.
- Ollama.
- Git, si se utilizará el repositorio.
- Espacio disponible para dependencias, modelo de IA y base de datos.

### 20.1. Obtener el proyecto

```powershell
git clone https://github.com/ValentinaCrespo2006/tablero-metrobahia.git
cd tablero-metrobahia
```

También se puede descargar el proyecto en ZIP y abrir su carpeta en Visual Studio Code.

### 20.2. Crear el entorno virtual

```powershell
python -m venv .venv
```

Instalar dependencias:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Verificar:

```powershell
.\.venv\Scripts\python.exe -m pip check
```

### 20.3. Configurar variables de entorno

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.ejemplo .env }
code .env
```

Configurar las credenciales propias de PostgreSQL y una clave privada de sesión.

Ejemplo ficticio:

```dotenv
DATABASE_URL=postgresql://postgres:CAMBIAR_CONTRASENA@localhost:5433/metrobahia
SECRET_KEY=CAMBIAR_POR_UNA_CLAVE_SEGURA
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_TIMEOUT=180
```

Generar una clave segura de sesión:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Copiar la clave generada en `SECRET_KEY` dentro del archivo `.env`.

El puerto debe coincidir con la configuración local de PostgreSQL.

No publicar ni compartir el archivo `.env`.

### 20.4. Preparar PostgreSQL

Existen dos alternativas.

#### Alternativa A: restaurar un respaldo actualizado

1. Crear una base de datos vacía denominada `metrobahia`.
2. Utilizar la función Restore de pgAdmin.
3. Seleccionar el respaldo privado actualizado del proyecto.
4. Verificar que las tablas, registros, índices y usuarios estén disponibles.

No ejecutar nuevamente la carga de los archivos si el respaldo ya contiene los datos.

#### Alternativa B: instalación desde cero

1. Crear una base vacía denominada `metrobahia`.
2. Abrir Query Tool en pgAdmin.
3. Ejecutar `esquema.sql`.
4. Ejecutar `migracion_momento3.sql` cuando corresponda al esquema inicial.
5. Crear el usuario administrador mediante el procedimiento de inicialización del proyecto. El esquema actualizado ya admite noviembre; para una base histórica existente, respaldar y aplicar `migracion_momento4.sql` una sola vez si conserva las restricciones antiguas.
6. Cargar los archivos originales una sola vez.

### Creación de usuarios iniciales

Este procedimiento se utiliza cuando la base de datos
no contiene los usuarios iniciales del sistema.

Crear el administrador:

```powershell
.\.venv\Scripts\python.exe auth.py crear --usuario admin --rol administrador
```

Crear el Director de Operaciones:

```powershell
.\.venv\Scripts\python.exe auth.py crear --usuario director_operaciones --rol consulta
```

El sistema solicitará la contraseña y su confirmación
sin mostrar los caracteres en la terminal.

Las contraseñas deben tener un mínimo de 12 caracteres.

Verificar las credenciales del administrador:

```powershell
.\.venv\Scripts\python.exe auth.py verificar --usuario admin
```

Verificar las credenciales del Director de Operaciones:

```powershell
.\.venv\Scripts\python.exe auth.py verificar --usuario director_operaciones
```

Si los usuarios ya existen en la base de datos restaurada,
no es necesario crearlos nuevamente.

Las contraseñas se almacenan mediante hash bcrypt y no
deben incluirse en la documentación ni en el repositorio.

Orden de carga:

1. rutas.xlsx
2. estaciones.csv
3. validaciones.xlsx
4. despachos.xlsx
5. Cliente2_validaciones_noviembre.xlsx (archivo original de EXIA, desde la interfaz web).

No combinar dos métodos de carga sobre los mismos archivos.

### 20.5. Verificar conexión

```powershell
.\.venv\Scripts\python.exe -c "from persistencia import conectar; c=conectar(); print('Conexion exitosa a PostgreSQL'); c.close()"
```

### 20.6. Configurar Ollama

Instalar Ollama desde:

https://ollama.com/download

Descargar el modelo:

```powershell
ollama pull qwen2.5:3b
```

Verificar modelos instalados:

```powershell
ollama list
```

Consultar el estado del servicio:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -Method Get
```

### 20.7. Iniciar MetroBahía

```powershell
.\.venv\Scripts\python.exe app.py
```

Abrir en el navegador:

http://127.0.0.1:8050/

Ingresar con las credenciales locales autorizadas.

El servidor de desarrollo es exclusivo para las pruebas locales y no debe utilizarse directamente como servidor de producción.

## 21. Pruebas automatizadas

El proyecto utiliza pytest para verificar los procesos de validación de datos, autorización, expiración de sesiones, semáforos, integración con PostgreSQL y concurrencia y respuestas del asistente de IA.

| Archivo                      | Pruebas aprobadas |
| ---------------------------- | ----------------: |
| test_carga.py                |                 4 |
| test_seguridad.py            |                12 |
| test_indicadores.py          |                46 |
| test_ia_concurrencia.py      |                16 |
| test_momento4_carga.py       |                22 |
| test_momento4_indicadores.py |                 6 |
| test_momento4_integracion.py |                 4 |
| test_momento4_acceso.py      |                 6 |
| **Total**                    |           **116** |

### Resultados detallados

| Categoría                                       | Aprobadas |
| ----------------------------------------------- | --------: |
| Validación de datos                             |         4 |
| Autorización por perfiles                       |         4 |
| Expiración de sesiones                          |         8 |
| Clasificación de semáforos                      |        29 |
| Datos no disponibles o inválidos                |         6 |
| Indicador desconocido                           |         1 |
| Validación de periodos                          |         3 |
| Integración con PostgreSQL                      |         7 |
| IA: consultas directas, concurrencia y respaldo |        16 |
| Carga y reglas del Momento 4                    |        22 |
| Indicadores de noviembre                        |         6 |
| Integración controlada PostgreSQL               |         4 |
| Acceso HTTP mediante cliente Flask              |         6 |
| **Total**                                       |   **116** |

Ejecución local inicial (1 de diciembre de 2026):

```text
62 passed in 9.26s
```

Ejecución inicial en AWS (2 de diciembre de 2026): 62 pruebas en 5,56 segundos.

Ejecución en AWS tras la optimización (2 de diciembre de 2026):

```text
78 passed in 3.70s
```

Las 16 pruebas nuevas comprueban consultas directas con el modelo ocupado, manejo del bloqueo y del timeout, respuestas de respaldo, contexto compacto y presión sin datos. Incluyen simulaciones y se complementaron con comprobaciones funcionales desde la web.

El 3 de diciembre de 2026 se aprobaron 106 pruebas en 3,66 s, luego 10 pruebas de integración y acceso en 0,41 s y finalmente **116 pruebas en 3,90 s**. Se añadieron 38 casos respecto al Momento 3.

El 100 % de aprobación corresponde a las pruebas ejecutadas y no implica cobertura total del código.

### Ejecutar las pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Las pruebas de referencia requieren PostgreSQL activo y los cinco archivos cargados en la base de referencia. Las pruebas controladas requieren adicionalmente una base independiente `metrobahia_test` con el esquema actualizado, permisos para el rol de conexión y tablas de negocio vacías. No usar datos reales en esa base; la prueba verifica su nombre y limpia sus datos temporales. Ver INSTRUCCIONES.txt para la preparación y ejecución. El comando explícito en AWS es `.venv/bin/python -m pytest tests test_ia_concurrencia.py -v`.

### Guardar resultados

```powershell
.\.venv\Scripts\python.exe -m pytest -v --color=no | Tee-Object -FilePath .\docs\06_Pruebas_automatizadas\pruebas_automatizadas_momento3.txt
```

### Evidencias

![62 pruebas originales aprobadas](docs/06_Pruebas_automatizadas/captura_pytest_62_pruebas.png)

[Registro histórico de pytest: 62 pruebas](docs/06_Pruebas_automatizadas/pruebas_automatizadas_momento3.txt).

La actualización de 78 pruebas corresponde al commit [fc71dfe](https://github.com/ValentinaCrespo2006/tablero-metrobahia/commit/fc71dfeae98baacd7f35d6ad770451f1228f7e24).

[116 pruebas aprobadas](docs/11_Momento4/captura_m4_pytest_116_pruebas.png) · [Integración](docs/11_Momento4/captura_m4_pruebas_integracion.png) · [Base de pruebas](docs/11_Momento4/captura_m4_base_datos_pruebas.png).

## 22. Hallazgos y decisiones de negocio

### Cumplimiento de despachos

En octubre de 2026 se obtuvo un cumplimiento del 95,56 %, inferior a la meta del 97 %.

**Decisión propuesta:** revisar las causas de incumplimiento y fortalecer el seguimiento de los despachos programados.

### Demanda en franjas de mayor presión

La presión agregada en pico mañana alcanzó 2,65, superando la meta de 2,00.

**Decisión propuesta:** evaluar la redistribución de despachos, verificando la disponibilidad de vehículos y personal.

### Ingresos

En octubre de 2026 los ingresos aumentaron 1,25 % respecto al mes anterior.

**Decisión propuesta:** mantener el seguimiento mensual y relacionar los cambios financieros con la demanda y la oferta del servicio.

### Déficit diario

El déficit diario de octubre fue de cinco despachos, por encima de la meta de tres.

**Decisión propuesta:** evaluar medidas para disminuir las diferencias entre despachos programados y realizados.

### Tarifa reducida

La participación de tarifa reducida fue de 25,06 %, dentro del rango favorable.

**Decisión propuesta:** continuar el seguimiento de la composición tarifaria y su comportamiento por periodo.

### Noviembre de 2026

Priorizar la investigación de la caída de ingresos (-3,55 %), mantener los indicadores favorables y solicitar los despachos faltantes antes de recomendar cambios de oferta. Las decisiones propuestas no equivalen a decisiones aprobadas por el cliente. Consultar [registro de decisiones](docs/decisiones.md).

## 23. Evidencias del proyecto

Las evidencias se encuentran organizadas por categorías en la carpeta `docs`.

| Carpeta                                                          | Contenido                                                    |
| ---------------------------------------------------------------- | ------------------------------------------------------------ |
| [01_Indicadores_y_semaforos](docs/01_Indicadores_y_semaforos/)   | Comprobación de indicadores                                  |
| [02_Tablero_de_operaciones](docs/02_Tablero_de_operaciones/)     | Gráficas y registros                                         |
| [03_Inteligencia_artificial](docs/03_Inteligencia_artificial/)   | Ollama e informes PDF                                        |
| [04_Seguridad](docs/04_Seguridad/)                               | Autenticación, permisos y sesiones                           |
| [05_Compatibilidad_movil](docs/05_Compatibilidad_movil/)         | Verificaciones responsive                                    |
| [06_Pruebas_automatizadas](docs/06_Pruebas_automatizadas/)       | Código y resultados de pytest                                |
| [07_Modulos_administrativos](docs/07_Modulos_administrativos/)   | Carga y gestión de usuarios                                  |
| [08_Informacion_del_proyecto](docs/08_Informacion_del_proyecto/) | Información del sistema                                      |
| [09_Documentacion](docs/09_Documentacion/)                       | Organización y documentación                                 |
| [10_Despliegue_AWS](docs/10_Despliegue_AWS/)                     | Evidencias del despliegue, seguridad y funcionamiento en AWS |

| [11_Momento4](docs/11_Momento4/) | Cierre, pruebas, indicadores y seguridad |

Se organizaron 56 archivos originales de evidencia y se verificó su integridad mediante SHA-256, sin encontrar diferencias respecto al respaldo previo a la reorganización.

## 24. Seguridad y buenas prácticas del repositorio

- No publicar credenciales reales.
- Excluir archivos `.env`, entornos virtuales y respaldos privados.
- Conservar `.env.ejemplo` con valores ficticios.
- Revisar capturas y registros antes de su publicación.
- No modificar los archivos originales del cliente.
- Mantener la trazabilidad de las cargas.
- Registrar las contribuciones reales de los integrantes.
- Utilizar Git para el control de versiones.
- Mantener respaldos independientes del proyecto.
- Mantener la revisión de seguridad durante la operación del despliegue.

El acceso al repositorio debe ajustarse a los requerimientos académicos y a la confidencialidad de la información.

## 25. Limitaciones y mejoras futuras

- El sistema se ejecuta en AWS y también admite instalación local.
- El rendimiento de la inteligencia artificial depende de los recursos del equipo.
- Las metas por ruta requieren validación específica del responsable del negocio.
- La presión de demanda no representa ocupación real de los vehículos.
- La ruta R3 presenta limitaciones de información de demanda.
- Se realizaron pruebas mediante emulación y acceso desde un iPhone físico con LTE.
- La publicación HTTPS, el cierre documental del Momento 3 y las comprobaciones de seguridad descritas están realizados. La IP pública puede cambiar al detener e iniciar la instancia. Se requiere supervisar los créditos, la renovación del certificado y las actualizaciones de seguridad del sistema operativo.
- La trazabilidad de las recargas accidentales requiere revisión del docente.

## 26. Entregables

### Momento 1

- Documento de análisis del negocio.
- Fórmulas de indicadores.
- Modelo de datos.
- Boceto del tablero.

### Momento 2

- Base de datos.
- Proceso ETL.
- Consultas SQL.
- Archivos originales.
- Pruebas iniciales.
- Evidencias de carga y validación.

### Momento 3

- Tablero interactivo.
- Indicadores y semáforos.
- Filtros y detalle de registros.
- Autenticación y gestión de perfiles.
- Inteligencia artificial local.
- Informes PDF.
- Diseño responsive.
- 78 pruebas automatizadas aprobadas en AWS (62 originales y 16 adicionales).
- Despliegue web HTTPS y pruebas de concurrencia del asistente.
- Documento acumulativo entregado en EXIA el 2 de diciembre de 2026; la optimización posterior se publicó en GitHub.
- Evidencias organizadas.
- Documentación acumulativa.

### Momento 4

- Migración de fechas y carga del archivo de cierre.
- 116 pruebas aprobadas y base de pruebas independiente.
- Acceso docente y seguridad comprobados.
- Evidencias y registro de decisiones.

## 27. Repositorio

https://github.com/ValentinaCrespo2006/tablero-metrobahia

## 28. Información académica

**MetroBahía — Business Intelligence**

Proyecto académico desarrollado por el Grupo 3 de la asignatura Inteligencia de Negocios de la Universidad Autónoma del Caribe.

Barranquilla, Colombia — 2026.

## 29. Despliegue en AWS (2 de diciembre de 2026)

- EC2 `m7i-flex.large`, us-east-1, Ubuntu 24.04 LTS, 2 vCPU, 8 GiB RAM nominales y 30 GiB gp3.
- Python 3.13.18, PostgreSQL 18.7, Gunicorn 27.0.1, Nginx 1.24.0 y Ollama con Qwen 2.5 3B.
- Nginx recibe HTTPS en 443 y reenvía a Gunicorn en 127.0.0.1:8050. PostgreSQL y Ollama permanecen locales al servidor (5432 y 11434). SSH restringido a la IP autorizada.
- Servicio `metrobahia.service` habilitado con systemd. Certificado Let's Encrypt para la IP pública; renovación programada y simulación exitosa.
- Base restaurada: 3 rutas, 14 estaciones, 68.871 validaciones, 4.345 despachos, 4 cargas, 1.118 rechazos y 17 índices.
- Pruebas AWS: 62 aprobadas inicialmente en 5,56 segundos y 78 aprobadas tras la optimización en 3,70 segundos. Acceso de administrador y consulta, filtros, informe PDF, asistente y acceso móvil LTE comprobados. La visualización de módulos administrativos no equivale a probar nuevas cargas o cambios de usuarios.
- Evidencias: [despliegue AWS](docs/10_Despliegue_AWS/).
- Configuración reproducible: `produccion.py`, `requirements-produccion.txt` y `deploy/`. Ver `INSTRUCCIONES.txt`.
- No publicar credenciales, certificados privados ni respaldos. Compartir con el docente la cuenta `docente` de perfil administrador por el campo privado indicado en EXIA; usar una cuenta de consulta para la validación externa. Mantener la instancia activa durante la evaluación y vigilar los créditos.
- Seguridad adicional verificada: atributos de cookies, limitación de solicitudes de autenticación con HTTP 429 y cierre de sesión.
- Concurrencia verificada: consultas numéricas durante una generación de análisis, con control compartido de Ollama.

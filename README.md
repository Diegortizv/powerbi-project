# Eventos relevantes del COES (2023–2025): análisis exploratorio y dashboard Power BI

Proyecto de maestría. El COES (Comité de Operación Económica del Sistema Interconectado Nacional) coordina la red
eléctrica del Perú y publica cada **evento relevante**: desconexiones, recierres, situaciones excepcionales, etc.
Este repositorio descarga los eventos del 1-ene-2023 al 31-dic-2025 desde el portal público, convierte el texto
de cada informe en columnas analizables, explora los datos y genera un dashboard de Power BI de 2 páginas.

- **Hallazgos:** [`findings.md`](findings.md)
- **Guía de estudio para la exposición** (contexto del sector, glosario, demo, preguntas del jurado):
  [`docs/guia-presentadores.md`](docs/guia-presentadores.md)
- **Diseño del dashboard:** [`docs/report-spec.md`](docs/report-spec.md)

## Estructura

| Carpeta | Contenido |
|---|---|
| `src/` | Todo el código: extracción, limpieza, métricas, notebook y generador del reporte |
| `data/raw/` | Lo descargado del portal (parquet). `data/raw/cache/` no se versiona |
| `data/processed/` | `eventos.parquet` y `eventos.csv` limpios, que lee Power BI |
| `data/recon/` | Evidencia del reconocimiento del portal (JS, capturas de red, pilotos) |
| `notebooks/eda.ipynb` | Análisis exploratorio completo (generado por `src.build_notebook`) |
| `findings/` | Gráficos de los hallazgos y cifras de referencia para validar Power BI |
| `powerbi/` | Proyecto Power BI (PBIP): modelo semántico (TMDL) y reporte (PBIR) |
| `docs/` | Documentación de extracción, calidad, diseño y guía de presentadores |
| `tests/` | Pruebas de las reglas de clasificación de texto |

## Requisitos

- [uv](https://docs.astral.sh/uv/) (instala Python 3.11–3.12 y las dependencias de `pyproject.toml`)
- Power BI Desktop con la opción de proyectos PBIP habilitada (para abrir el dashboard)
- Windows para Power BI; el resto funciona en cualquier sistema

## Reproducir todo

```bash
uv sync                                   # entorno con las versiones de uv.lock
uv run pytest                             # pruebas de las reglas de texto

uv run python -m src.extract              # Fase 1: descarga 2023-2025 (~110 min la primera vez; usa caché)
uv run python -m src.validate_extraction  #          informe docs/calidad_extraccion.md
uv run python -m src.clean                # Fase 2: limpieza y columnas derivadas -> data/processed/
uv run python -m src.report_features      #          informe docs/calidad_features.md
uv run python -m src.metrics              # Fase 3: cifras de referencia -> findings/metricas_referencia.csv
uv run python -m src.build_notebook       # Fase 4: notebooks/eda.ipynb y gráficos de findings/img/

uv run python -m src.set_ruta_datos       # Fase 5: apunta Power BI a data/processed/ de ESTE clon
uv run python -m src.build_report         # Fase 6: regenera las 2 páginas del reporte
```

Los datos ya descargados y procesados están versionados, así que para ver el dashboard basta con
`uv sync`, `set_ruta_datos` y abrir `powerbi/EventosCOES.pbip`.

### Cambiar la carpeta de datos de Power BI (`RutaDatos`)

Power Query no admite rutas relativas, así que el modelo usa el parámetro `RutaDatos` con la carpeta que
contiene `eventos.csv`. Después de clonar:

```bash
uv run python -m src.set_ruta_datos                   # usa <repo>/data/processed/
uv run python -m src.set_ruta_datos --ruta D:/otra/   # otra carpeta
```

Luego abre `powerbi/EventosCOES.pbip` y pulsa **Actualizar**. También se puede cambiar a mano en Power BI:
*Transformar datos → Editar parámetros*.

### Regenerar el reporte

`src/build_report.py` escribe las páginas, los visuales y el tema del reporte a partir del código, siempre con el
mismo resultado. Si Power BI Desktop tiene el proyecto abierto, guarda primero (Ctrl+S), ejecuta el generador y
acepta **"Apply external changes"** en Desktop. Ojo: un guardado posterior en Desktop sobrescribe el reporte en
disco con lo que tenga en memoria.

## El dashboard

1. **Visión general** (¿qué está pasando?): año en botones y filtros de tipo, tecnología y causa; 4 KPIs (eventos
   y fallas con variación frente al año anterior, % que dejó usuarios sin luz, equipos reincidentes) y 4 gráficos
   que se filtran entre sí.
2. **Descubre** (¿dónde se concentran las fallas y qué conviene priorizar?): dispersión de equipos reincidentes,
   matriz causa × tensión, tabla de empresas, fallas por mes y por hora, y tipo de evento por tecnología.

Los filtros están sincronizados entre las dos páginas.

## Datos y ética

Los datos vienen del portal público del COES (<https://www.coes.org.pe/Portal/Eventos/Relevantes>), que no pide
login ni tiene CAPTCHA. La extracción respeta 1 consulta por segundo, se identifica con su User-Agent (se puede
cambiar con la variable `COES_USER_AGENT`), usa caché y se detiene ante cualquier bloqueo. Detalle en
[`docs/extraccion.md`](docs/extraccion.md).

Las columnas causa, tipo, corte, kV y MW salen de reglas de texto sobre los informes (`src/parse.py`). Son una
aproximación y su cobertura está en [`docs/calidad_features.md`](docs/calidad_features.md).

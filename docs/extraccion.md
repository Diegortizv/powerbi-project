# Extracción de "Eventos Relevantes" del COES

Fuente: <https://www.coes.org.pe/Portal/Eventos/Relevantes>. Periodo: 2023-01-01 a 2025-12-31.
Código: `src/extract.py`. Scripts del reconocimiento: `src/recon/` (`probe_endpoints.py`, `capture_network.py`, `ui_count.py`).
Evidencia: `data/recon/static_findings.md` (JS y HTML), `data/recon/network_log.jsonl` (captura con Playwright),
`data/recon/samples/` (respuestas de ejemplo y el Excel exportado).

## 1. Permisos

- `robots.txt` no existe (HTTP 404) y la página no publica términos de uso ni prohíbe la extracción automática.
- Aun así extraemos con cuidado: como máximo 1 request por segundo, `User-Agent` identificable
  (`coes-eventos-academico/0.1 (...)`, se puede cambiar con la variable `COES_USER_AGENT`), caché en disco para no
  repetir requests y parada inmediata si aparece 401/403, login o CAPTCHA. No se evade ninguna protección.

## 2. Contrato de datos (confirmado con la captura de red)

La página es ASP.NET MVC 5. Toda la lógica está en `/Portal/Areas/Eventos/Content/Scripts/evento.js`.
**No hay cookies de sesión ni token anti-CSRF**: todos los endpoints responden a un cliente HTTP sin estado
(verificado: cookie jar vacío, sin `__RequestVerificationToken`, requests de httpx sin cookies → 200).

Parámetros comunes del filtro (form-urlencoded en POST, query string en GET):

| parámetro | valor usado | notas |
|---|---|---|
| `FechaInicio` | `dd/mm/yyyy` | el input HTML guarda `yyyy-mm-dd` y `GetDateNormalFormat` lo convierte |
| `FechaFin` | `dd/mm/yyyy` | **inclusivo**: el Excel muestra "FECHA HASTA" = FechaFin + 1 día |
| `IdTipoEvento` | `0` | oculto, fijo |
| `Version` | `N` | oculto, fijo |
| `Turno` | vacío | oculto, fijo |
| `IdTipoEmpresa` | `0` (todos) | 1 Transmisión, 2 Distribución, 3 Generación, 4 Usuario libre, 5 Falta definir |
| `IdEmpresa` | `0` (todas) | |
| `IdFamilia` | `0` (todas) | 56 tipos de equipo (ver `static_findings.md`) |
| `IndInterrupcion` | `-1` | oculto, fijo (sin filtro de interrupción) |

### 2.1 Buscar / contar páginas — `POST /Portal/eventos/relevantes/paginado`

- Respuesta: **HTML parcial** con el paginador, los `<script>` de `cargarPagina(n)` y los campos ocultos
  `hfNroPaginas` (total de páginas) y `hfNroMostrar=10` (cuántos links se ven a la vez, solo es interfaz).
- Si el resultado cabe en una página, el bloque viene vacío y **no trae `hfNroPaginas`** → se asume 1 página.
- Ejemplos: 15/01/2025 → 1 página; enero 2025 → 5 páginas; año 2025 → 50; 2023-2025 → 130.

### 2.2 Paginar — `POST /Portal/eventos/relevantes/lista`

- Mismos parámetros + `NroPagina` (1..N). `cargarPagina(n)` del paginador solo llama a `mostrarListado(n)`.
- Respuesta: **HTML parcial** `<table id="tabla">` con **50 filas por página** (la última, el resto).
  Columnas: Ver detalle (`JavaScript:verEvento(<id>)`) | Empresa | Ubicación | Equipo | Inicio | Final | Descripción.
- Fechas en `dd/mm/yyyy hh:mm:ss` (con segundos). Texto con entidades HTML (`&#211;` = Ó): **tildes y ñ correctas**.
- Una página más allá del total devuelve la tabla vacía (enero 2025, página 6 → 0 filas).

### 2.3 Detalle — `POST /Portal/eventos/relevantes/detalle`

- Parámetro `idEvento`. Respuesta: **HTML parcial** con Inicio, Final, Asunto y Detalle.
- `Asunto` es idéntico a `Descripción` de la tabla (216/216 en enero 2025). Lo nuevo es `Detalle`: texto libre
  con potencia, protección, causa e interrupción de suministro. Ejemplo (id 319974):
  > Desconectó la línea L-6577 (Portillo - Ñaña) de 60 kV por actuación de la protección diferencial (87L) ante
  > falla, debido a causas que se encuentran en investigación, según lo informado por LUZ DEL SUR, titular de la
  > línea. No hubo interrupción de suministros. A las 20:47:09 h, se conectó la línea L-6577.

### 2.4 Exportar — `GET /Portal/eventos/relevantes/ExportarEvento?<filtro>`

- El botón hace `window.open(...)` y el servidor responde con un adjunto
  `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` (`Eventos.xlsx`).
- **Trae todas las páginas del rango**, no solo la actual: enero 2025 → 216 filas = 5 páginas de la tabla.
- Viene **en el mismo orden que `lista`** (Inicio coincide fila a fila en 216/216).
- Columnas: Empresa | Ubicación | **Familia** | Equipo | Inicio | Final | Descripción.
  - ✅ Agrega **Familia** (tipo de equipo: LINEA, SSEE, GH, CH, GT, CT, SVC, TRAFO, BARRA, CE...), que la tabla no muestra.
  - ❌ **No trae el id** del evento, por lo tanto no permite pedir el detalle.
  - ❌ **No trae el Detalle**, solo la descripción corta.
  - ❌ Fechas solo hasta el minuto (`dd/mm/yyyy hh:mm`).
  - ❌ **Texto corrupto**: el servidor escribe `U+FFFD` (�) en lugar de tildes y ñ (`Ubicaci�n`, `DESCONEXI�N`).

### 2.5 Empresas por tipo — `POST /Portal/eventos/relevantes/cargarempresas`

- Parámetro `idTipoEmpresa`. Respuesta **JSON** `[{"Text": "<empresa>", "Value": "<id>"}]`.
  Con 5 requests se obtiene el tipo de cada empresa (Transmisión, Distribución...), que no viene en los eventos.

### 2.6 Rango de fechas y semántica del filtro

- **No encontramos un rango máximo**: 2023-01-01..2025-12-31 en una sola consulta devolvió 130 páginas sin error.
  Iteramos por **meses** igualmente: los requests son más chicos, se pueden reanudar y es fácil detectar meses recortados.
- El filtro devuelve los eventos **vigentes en el rango**, no solo los que empiezan en él: la consulta del
  15/01/2025 incluye la "situación excepcional" de la S.E. Portillo (02/09/2021–02/09/2026).
  En consecuencia un evento largo aparece en varios meses → **se deduplica por id**, y el recorte al periodo
  de análisis (por fecha de inicio) se hace en la Fase 2.

## 3. Estrategia elegida

| opción | ¿sirve sola? | motivo |
|---|---|---|
| a) HTTP directo (httpx) | **sí** | endpoints simples, sin token ni cookies; la tabla trae id, segundos y texto correcto |
| b) Exportar por rangos | no | sin id ni detalle y con tildes corruptas; **sí aporta Familia** |
| c) Playwright | no hace falta | solo se usó para confirmar el contrato (1.2) y contar en la UI (1.5) |

**Combinación a + b:**

1. Por cada mes: `paginado` → N páginas → `lista` páginas 1..N (id, empresa, ubicación, equipo, inicio, final, descripción).
2. Por cada mes: `ExportarEvento` del mismo rango → columna **Familia**, unida **por posición** y aceptada solo si el
   número de filas y el Inicio (a minuto) coinciden fila a fila; si no, Familia queda nula y se registra un warning.
3. Deduplicar por id (`n_tramos` = en cuántos meses aparece; `primer_tramo` = primer mes).
4. `cargarempresas` × 5 tipos → tabla empresa → tipo de empresa.
5. `detalle` por cada id único → asunto y detalle.

Volumen real (corrida del 2026-12-05): 6 551 filas en los 36 tramos mensuales → **6 496 ids únicos**
(21 eventos aparecen en varios meses); 6 493 requests a la red en **108,5 min**, sin un solo reintento ni warning.
Una segunda ejecución leyó 6 716 respuestas de la caché y solo hizo las 5 requests nuevas de `cargarempresas`
(0,6 min), lo que confirma que la extracción se puede reanudar.

## 4. Robustez

- **Rate limit**: ≥ 1 s entre requests reales (las respuestas en caché no esperan).
- **Reintentos**: ante 429, 5xx o error de red, backoff exponencial 2, 4, 8, 16, 32 s (respeta `Retry-After`),
  máximo 5 reintentos; después aborta con error.
- **Bloqueo**: 401/403 o una respuesta HTML con "captcha"/"login" → detiene todo (código de salida 2).
- **Caché y reanudación**: cada respuesta se guarda en `data/raw/cache/<operación>/...` con escritura atómica.
  Si el proceso se corta, al relanzar `uv run python -m src.extract` lee lo ya descargado y continúa.
  Para forzar una nueva descarga basta con borrar la carpeta de caché (o el archivo puntual).
- **Log**: `logs/extraccion.log`.

## 5. Pruebas piloto (1.5)

| prueba | UI (Playwright) | extracción HTTP | resultado |
|---|---|---|---|
| 15/01/2025 | 1 página, 9 filas | 9 eventos, 9 detalles | ✅ coincide |
| enero 2025 | 5 páginas | 5 páginas, 216 filas, 216 ids únicos, Familia 216/216, Detalle 216/216 | ✅ sin duplicados |

## 6. Salidas

| archivo | contenido |
|---|---|
| `data/raw/eventos_raw.parquet` | una fila por id: empresa, ubicacion, equipo, familia, inicio_txt, final_txt, descripcion, primer_tramo, n_tramos |
| `data/raw/detalles_raw.parquet` | id, inicio_det_txt, final_det_txt, asunto, detalle |
| `data/raw/empresas_raw.parquet` | id_empresa, empresa, id_tipo_empresa, tipo_empresa |

Las fechas se guardan como texto tal cual; el parseo se hace en la Fase 2 (`src/parse.py`).

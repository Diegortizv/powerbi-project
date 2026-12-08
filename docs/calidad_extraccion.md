# Calidad de la extracción

Generado por `src/validate_extraction.py` a partir de `data/raw/*.parquet`.

## Resumen

- Eventos únicos extraídos: **6,496** (ids únicos: sí).
- Con inicio en 2023-01-01..2025-12-31: **6,494**. Fuera del periodo: 2 (empiezan antes de 2023 pero seguían vigentes; el portal los devuelve igual).
- Eventos que aparecen en más de un mes de consulta (vigentes varios meses): 21.
- Rango de Inicio: 2021-09-02 10:06:00 → 2025-12-31 21:41:46. Rango de Final: 2023-01-01 06:30:00 → 2026-09-02 22:14:00.
- Control cruzado: la consulta única 2023-01-01..2025-12-31 reporta 130 páginas de 50 (entre 6,451 y 6,500 eventos); la suma mensual deduplicada da 6,496 → consistente.
- Detalle descargado: 6,496 de 6,496 (15 vienen vacíos desde el portal).
- Fechas que no se pudieron leer: Inicio 0, Final 0.
- **Final < Inicio: 0**. Final = Inicio (duración 0, típico de recierres): 645.
- Inicio/Final del detalle distintos a los de la tabla: 0. Asunto distinto de Descripción: 0.
- Caracteres corruptos (U+FFFD) en el texto: 0.
- Empresas con tipo conocido (vía `cargarempresas`): 100.0% de los eventos; 1 nombres de empresa figuran en más de un tipo.

## Eventos por mes de inicio

![eventos por mes](img/eventos_por_mes.png)

Mediana mensual: 179. Se marca un mes como *bajo* si tiene menos de la mitad de la mediana.

| mes | eventos | vs_mediana | alerta |
|---|---|---|---|
| 2023-01 | 192 | 1.07 |  |
| 2023-02 | 223 | 1.25 |  |
| 2023-03 | 219 | 1.22 |  |
| 2023-04 | 158 | 0.88 |  |
| 2023-05 | 131 | 0.73 |  |
| 2023-06 | 129 | 0.72 |  |
| 2023-07 | 129 | 0.72 |  |
| 2023-08 | 121 | 0.68 |  |
| 2023-09 | 123 | 0.69 |  |
| 2023-10 | 174 | 0.97 |  |
| 2023-11 | 154 | 0.86 |  |
| 2023-12 | 226 | 1.26 |  |
| 2024-01 | 169 | 0.94 |  |
| 2024-02 | 158 | 0.88 |  |
| 2024-03 | 165 | 0.92 |  |
| 2024-04 | 165 | 0.92 |  |
| 2024-05 | 191 | 1.07 |  |
| 2024-06 | 130 | 0.73 |  |
| 2024-07 | 144 | 0.8 |  |
| 2024-08 | 143 | 0.8 |  |
| 2024-09 | 133 | 0.74 |  |
| 2024-10 | 190 | 1.06 |  |
| 2024-11 | 203 | 1.13 |  |
| 2024-12 | 226 | 1.26 |  |
| 2025-01 | 215 | 1.2 |  |
| 2025-02 | 270 | 1.51 |  |
| 2025-03 | 226 | 1.26 |  |
| 2025-04 | 228 | 1.27 |  |
| 2025-05 | 194 | 1.08 |  |
| 2025-06 | 184 | 1.03 |  |
| 2025-07 | 134 | 0.75 |  |
| 2025-08 | 160 | 0.89 |  |
| 2025-09 | 219 | 1.22 |  |
| 2025-10 | 217 | 1.21 |  |
| 2025-11 | 227 | 1.27 |  |
| 2025-12 | 224 | 1.25 |  |

## Páginas devueltas por cada consulta mensual

Cada consulta mensual se recorrió hasta su última página (50 filas por página); las páginas intermedias con menos de 50 filas quedan como warning en `logs/extraccion.log`.

| tramo | paginas |
|---|---|
| 20230101-20230131 | 4 |
| 20230201-20230228 | 5 |
| 20230301-20230331 | 5 |
| 20230401-20230430 | 4 |
| 20230501-20230531 | 3 |
| 20230601-20230630 | 3 |
| 20230701-20230731 | 3 |
| 20230801-20230831 | 3 |
| 20230901-20230930 | 3 |
| 20231001-20231031 | 4 |
| 20231101-20231130 | 4 |
| 20231201-20231231 | 5 |
| 20240101-20240131 | 4 |
| 20240201-20240229 | 4 |
| 20240301-20240331 | 4 |
| 20240401-20240430 | 4 |
| 20240501-20240531 | 4 |
| 20240601-20240630 | 3 |
| 20240701-20240731 | 3 |
| 20240801-20240831 | 3 |
| 20240901-20240930 | 3 |
| 20241001-20241031 | 4 |
| 20241101-20241130 | 5 |
| 20241201-20241231 | 5 |
| 20250101-20250131 | 5 |
| 20250115-20250115 | 1 |
| 20250201-20250228 | 6 |
| 20250301-20250331 | 5 |
| 20250401-20250430 | 5 |
| 20250501-20250531 | 4 |
| 20250601-20250630 | 4 |
| 20250701-20250731 | 3 |
| 20250801-20250831 | 4 |
| 20250901-20250930 | 5 |
| 20251001-20251031 | 5 |
| 20251101-20251130 | 5 |
| 20251201-20251231 | 5 |

## Nulos por columna

| columna | nulos | vacíos | % nulo o vacío |
|---|---|---|---|
| empresa | 0 | 0 | 0.0 |
| ubicacion | 0 | 0 | 0.0 |
| equipo | 0 | 0 | 0.0 |
| familia | 0 | 0 | 0.0 |
| inicio_txt | 0 | 0 | 0.0 |
| final_txt | 0 | 0 | 0.0 |
| descripcion | 0 | 0 | 0.0 |
| asunto | 0 | 0 | 0.0 |
| detalle | 0 | 15 | 0.23 |

## Familia (tipo de equipo, desde el Excel exportado)

| familia | eventos |
|---|---|
| LINEA | 3141 |
| GH | 1074 |
| SSEE | 789 |
| CH | 449 |
| GT | 327 |
| TRAFO3D | 173 |
| CT | 103 |
| TRAFO | 81 |
| BARRA | 77 |
| SVC | 70 |
| CE | 57 |
| CELDA | 32 |
| CAPSERIE | 18 |
| INT | 17 |
| BANCO | 15 |
| REACTOR | 14 |
| GE | 12 |
| CLIENTE | 12 |
| GS | 9 |
| CS | 6 |
| STAT | 6 |
| TRAFO4D | 4 |
| CARGA | 2 |
| ACOP | 2 |
| SUMIN | 2 |
| TRAFO ZZ | 1 |
| MS | 1 |
| CAL | 1 |
| ESTACIÓN | 1 |

## Eventos con Final < Inicio

Ninguno.

## Eventos fuera del periodo (inicio antes de 2023)

| id | empresa | ubicacion | inicio_txt | final_txt | descripcion |
|---|---|---|---|---|---|
| 325186 | CONELSUR LT SAC | S.E. PORTILLO | 02/09/2021 10:06:00 | 02/09/2026 22:14:00 | DECLARACIÓN DE SITUACIÓN EXCEPCIONAL EN LA S.E. PORTILLO 60 kV |
| 314171 | TRANSMANTARO | L. TRUJILLO NORTE - TRUJILLO NUEVA | 31/12/2022 18:49:36 | 01/01/2023 15:25:35 | DESCONECTÓ LA LÍNEA L-2291 (TRUJILLO NORTE - TRUJILLO NUEVA) DE 220 KV POR FALLA |

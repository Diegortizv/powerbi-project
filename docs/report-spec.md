# Spec del dashboard — Eventos Relevantes del SEIN (COES, 2023–2025)

Estado: **implementado (Fase 6) con el rediseño de 2 páginas descrito en §0**. Las secciones 1–7 son el plan
original de 4 páginas que aprobó el grupo en la Fase 4. Se conservan como historial y como referencia del
modelo semántico (§5), que sigue vigente. El reporte lo genera `src/build_report.py`.

## 0. Diseño vigente: 2 páginas que cuentan una historia

**Por qué cambió.** El grupo pidió que el dashboard contara una historia: una página exploratoria donde, con
filtros, aparezcan las pistas, y otra que permita seguir esas pistas en detalle. El público (jurado de 2
profesores) no conoce el sector eléctrico, así que los títulos son preguntas, los subtítulos definen los
términos y dicen dónde mirar, y la guía `docs/guia-presentadores.md` completa el contexto.

**Común a las 2 páginas (encabezado).** Título y subtítulo, año en botones (selección múltiple; sin selección se
ven los 3 años) y desplegables de Tipo de evento, Tecnología y Causa. **Todos sincronizados entre páginas**
(grupos `sg_anio`, `sg_tipo`, `sg_tecnologia`, `sg_causa`). Lienzo de 1920 × 1080, tema "COES Sobrio".

### Página 1 — "1. Visión general": ¿qué está pasando en la red eléctrica del Perú?

| Visual | Pregunta | Campos |
|---|---|---|
| 4 tarjetas | ¿Cuántos eventos / fallas? ¿Qué % dejó usuarios sin luz? ¿Cuántos equipos reinciden? | N Eventos y N Fallas (subtítulo = Texto … vs AA), % con Corte, Equipos Reincidentes |
| Columnas apiladas por mes | ¿Crecen los eventos? ¿De qué tipo son? | Inicio de Mes × N Eventos, leyenda Tipo de evento (rojo = situación excepcional) |
| Barras | ¿Por qué ocurren? | Causa × N Eventos (sin causa nula) |
| Columnas | ¿En qué parte de la red un evento deja usuarios sin luz? | Rango de Tensión × % con Corte (sin "Sin dato") |
| Barras, top 10 | ¿Qué equipos concentran los eventos? | Equipo × N Eventos, leyenda Tecnología; TopN 10 por conteo de id |

### Página 2 — "2. Descubre": ¿dónde se concentran las fallas y qué conviene priorizar?

| Visual | Pregunta | Campos |
|---|---|---|
| Dispersión | ¿Qué equipos fallan seguido y además cortan suministro? | Equipo; X = N Fallas, Y = % con Corte, tamaño = MW Afectados, color = Tecnología; filtro N Fallas ≥ 3 |
| Matriz con escala de color | ¿Qué combinación de causa y tensión es crítica? | Causa × Rango de Tensión, valor N Fallas; sin totales |
| Tabla con escala de color | ¿Qué empresas acumulan más fallas? | Empresa, N Fallas, % con Corte; orden por fallas |
| Columnas | ¿En qué meses falla más el sistema? | Mes × Eventos por Mes (solo fallas), leyenda Temporada (violeta = lluvias) |
| Columnas | ¿A qué hora empiezan las fallas? | Hora × N Fallas |
| Barras al 100 % | ¿Dónde se registran las situaciones excepcionales? | Tecnología × N Eventos, leyenda Tipo de evento |

### Decisiones del rediseño

- **Solo 2 páginas**, con la estructura del maquetado de referencia (encabezado con año en botones, KPIs y
  gráficos), pero sin grilla uniforme: filas de anchos alternados.
- **Variación frente al año anterior solo en Eventos y Fallas**, porque es lo que cuenta el hallazgo 1 (los
  eventos crecen más que las fallas). Sin un año elegido, la tarjeta pide elegir uno. Medidas nuevas en la
  carpeta *Tiempo*: Eventos/Fallas Año Anterior, Variación … vs AA y Texto … vs AA.
- **La página 2 es interactiva**, no una lámina estática: todo responde a filtros y clics. Las cifras de los
  hallazgos van en la guía y en `findings.md`, no fijas en los títulos.
- **Las preguntas de negocio van en la documentación** (`docs/guia-presentadores.md` §7), no en la página.
- **Los filtros TopN ordenan por conteo de id** (CountNonNull), porque ordenar por medida da error en Desktop.

---

## Plan original (Fase 4, reemplazado por §0)

Fuentes: `findings.md` (hallazgos), `findings/metricas_referencia.csv` (valores esperados de cada medida),
`data/processed/eventos.csv` (6 494 filas × 32 columnas).

---

## 1. Identidad

| | |
|---|---|
| **Audiencia** | Docentes y compañeros del curso de maestría; perfil analítico, no operadores del COES. |
| **Pregunta general** | ¿Cuántos eventos tiene el SEIN, cuánto duran, cuándo ocurren y qué equipos reinciden? |
| **Tono** | *Sobrio técnico*: fondo blanco, Segoe UI, tinta casi negra, grillas tenues. El color solo codifica datos y no decora. |
| **Firma visual** | *El rojo marca la excepción.* Es el único tono saturado "de alerta" del reporte y siempre significa lo mismo: situación excepcional, en las páginas 1 y 2. En el resto, el color identifica la **tecnología** (mismos 6 tonos en todas las páginas) o la **temporada** (violeta = lluvias). Las fallas ordinarias van en pizarra. |
| **Lienzo** | 4 páginas de 1920 × 1080, en español. Cada página se titula con una pregunta. |
| **Entrega** | Solo PBIP local en `powerbi/`, sin publicar. |
| **Nivel técnico** | Básico: modelo estrella, Power Query, columnas calculadas simples y DAX común (COUNTROWS, AVERAGE, MEDIAN, SUM, DIVIDE, CALCULATE, DATEADD, TOTALYTD, FILTER, VALUES). Sin bookmarks, drillthrough, visuales de AppSource ni DAX avanzado. |

## 2. Decisiones

**Tomadas por el grupo (enunciado):** las 4 páginas y sus preguntas; slicers sincronizados de fecha, empresa,
tecnología y tipo de evento; diseño neutro con fondo blanco y Segoe UI; mismo dato con el mismo color;
modelo estrella con tabla `Metricas`; parámetro `RutaDatos`; columnas de orden.

**Aprobadas en fases anteriores:**
- Reincidencia significa ≥ 3 **fallas** (desconexión o recierre). Las situaciones excepcionales no cuentan, porque
  se redeclaran casi a diario.
- El `% con Corte` se calcula sobre los eventos cuyo texto dice si hubo o no corte (40,7 %), no sobre el total (22,7 %).
- La causa incluye las categorías ampliadas: ambiental, falla de equipo, sobrecarga / operación y no especificada.

**Tomadas en este spec (a validar):**

| # | Decisión | Motivo |
|---|---|---|
| D1 | La página 1 separa **eventos** de **fallas**: hay tarjeta de N Fallas y la tendencia va apilada por tipo. | Hallazgo 1: el +26 % de 2025 son situaciones excepcionales; un total solo daría una lectura equivocada. |
| D2 | Los 4 slicers van **en línea en la banda del título**, sin riel lateral. | Las guías piden un riel desde 4 slicers, pero solo si los slicers llenan ≥ 50 % de su altura. Cuatro desplegables llenan ~34 %, y el riel le quitaría 310 px de ancho a cada gráfico. |
| D3 | El slicer de fecha es de **rango** (entre), sobre `dim_fecha[Fecha]`. | El grupo pidió "fecha"; analizar lluvias, meses o un evento concreto requiere rangos libres, no solo años. |
| D4 | **Sin navegador de páginas**: se usan las pestañas nativas de Power BI. | Nivel básico; no se publica; 4 páginas caben en las pestañas. |
| D5 | **Fondo de página blanco** (#FFFFFF), con visuales en borde 1 px #E6E6E6 y radio 4. | El grupo pidió fondo blanco. Las guías prefieren un gris claro; el borde fino evita que los visuales "se pierdan" en el blanco. |
| D6 | Tipo de evento con **foco y contexto**: situación excepcional en rojo #EC4647; desconexión #2F3E4E y recierre #8A99A8 (pizarra); otro #C8C8C8. | La tecnología ya usa los 6 tonos categóricos validados; reutilizarlos para el tipo confundiría (la página 1 muestra ambos). |
| D7 | Temporada: Lluvias #6A4CE2 (violeta) y Estiaje #B3B3B3. | Lluvias es la temporada de interés (hallazgo 2); el violeta no lo usa ninguna otra dimensión. |
| D8 | Gráficos de una sola medida, sin categoría coloreada, en **pizarra #4D5B6A**. Mapa de calor de #F1F3F5 a #2F3E4E. | El azul #257DE0 significa "línea"; usarlo como color genérico violaría "mismo dato, mismo color". |
| D9 | Tensión agrupada en **rangos** (≤ 30, 31–69, 70–150, 151–300 y > 300 kV, más "Sin dato"). | Hay 31 valores de kV distintos; los rangos responden a la pregunta del hallazgo 4. |
| D10 | Tres medidas extra: **N Fallas**, **Eventos por Mes** y **Equipos con Fallas**. | Son necesarias para D1, para comparar temporadas de distinta duración (5 frente a 7 meses) y para dar contexto a la tarjeta de reincidentes. Las tres son DAX básico y están en el CSV de referencia. |

## 3. Narrativa

1. **Resumen**: "¿Cuántos eventos tiene el SEIN y dónde se concentran?" Hubo 6 494 eventos, pero solo 4 715 son fallas.
   El total crece en 2025 por las situaciones excepcionales (en rojo en la tendencia). Las líneas y las C.H.
   concentran la mayoría de los eventos.
2. **Duración e impacto**: "¿Qué eventos duran más y cuáles cortan suministro?" La mediana es de 85 min, con una cola
   de 166 eventos de más de 24 h. Las C.E. son las que más tardan en volver. Cuanto menor la tensión, más cortes de
   suministro (83 % a 60 kV frente a 26 % a 220 kV). Una tabla lista los eventos de mayor impacto en MW.
3. **Patrones temporales**: "¿Cuándo ocurren los eventos?" Hay un bloque de tarde (12–19 h) en la matriz hora × día,
   35 % más fallas por mes en lluvias, y la descarga atmosférica duplica su peso en esa temporada.
4. **Reincidentes**: "¿Qué equipos y empresas fallan una y otra vez?" 452 de 1 000 equipos reinciden y suman el
   85 % de las fallas. Cuatro líneas de 60 kV de Puno encabezan el ranking.

## 4. Plan de páginas

Todas las páginas comparten la misma banda superior: título-pregunta a la izquierda y 4 slicers sincronizados a
la derecha. Todos los visuales usan nombres de campo legibles y tienen texto alternativo.

### Página 1 — Resumen (ejecutiva, franja de KPIs)

| Zona | Visual | Pregunta | Campos |
|---|---|---|---|
| KPIs (5) | Tarjetas | ¿Cuánto en total? | N Eventos · N Fallas · Duración Mediana (min) · % con Corte · MW Afectados |
| Tendencia | Columnas apiladas por mes | ¿Cómo evoluciona y de qué tipo? | X: dim_fecha[Inicio de Mes]; Y: N Eventos; leyenda: Tipo de evento. Tooltip: Eventos Mes Anterior, Variación % |
| Tecnología | Barras horizontales | ¿Qué tecnología acumula más eventos? | dim_tecnologia[Tecnología] × N Eventos; color por tecnología; orden descendente |
| Empresas | Barras horizontales, top 10 | ¿Qué empresas registran más eventos? | dim_empresa[Empresa] × N Eventos; filtro top 10; pizarra |
| Causas | Barras horizontales | ¿Por qué ocurren? | fact_eventos[Causa] × N Eventos; pizarra; orden descendente |

### Página 2 — Duración e impacto (analítica, slicers en línea)

| Zona | Visual | Pregunta | Campos |
|---|---|---|---|
| KPIs (4) | Tarjetas | ¿Cuánto duran y cuánto afectan? | Duración Mediana (min) · Duración Promedio (min) · % con Corte · MW Afectados |
| Rango | Columnas | ¿Cuántos eventos caen en cada rango de duración? | fact_eventos[Rango de Duración] (orden natural) × N Eventos; leyenda: Tipo de evento (rojo = SE) |
| Duración por tecnología | Barras horizontales | ¿Qué tecnología tarda más en volver? | Tecnología × Duración Mediana (min); color por tecnología; orden descendente |
| Corte por tensión | Columnas | ¿A qué tensión se corta más el suministro? | fact_eventos[Rango de Tensión] (orden natural) × % con Corte; pizarra; etiquetas % |
| Detalle | Tabla | ¿Cuáles fueron los eventos de mayor impacto? | Inicio, Empresa, Ubicación, Tipo de evento, Duración (h), MW Afectados, Corte de suministro, Descripción; orden por MW descendente; top 25 |
| MW por causa | Barras horizontales | ¿Qué causas explican los MW afectados? | Causa × MW Afectados; pizarra; orden descendente |

### Página 3 — Patrones temporales (analítica, matriz como protagonista)

| Zona | Visual | Pregunta | Campos |
|---|---|---|---|
| Matriz (héroe) | Matriz con formato condicional (escala de fondo) | ¿A qué hora y qué día ocurren? | Filas: dim_fecha[Día de la Semana] (orden Lun→Dom); columnas: fact_eventos[Hora] (0–23); valor: N Eventos |
| Causa × temporada | Barras agrupadas | ¿Qué causas crecen en lluvias? | Causa × Eventos por Mes; leyenda: dim_fecha[Temporada] (violeta / gris) |
| Mes del año | Columnas | ¿Qué meses tienen más eventos? | dim_fecha[Mes] (orden Ene→Dic) × Eventos por Mes; leyenda: Temporada |
| Acumulado | Líneas | ¿Cómo se acumulan los eventos en cada año? | dim_fecha[Mes] × Eventos Acumulados en el Año; leyenda: dim_fecha[Año] |

### Página 4 — Reincidentes (comparativa, ranking)

| Zona | Visual | Pregunta | Campos |
|---|---|---|---|
| KPIs (3) | Tarjetas | ¿Cuántos reinciden? | Equipos Reincidentes · Equipos con Fallas · N Fallas |
| Top equipos | Barras horizontales, top 15 | ¿Qué equipos fallan más? | fact_eventos[Equipo] (equipo_id) × N Fallas; leyenda: Tecnología; orden descendente |
| Top empresas | Barras horizontales, top 10 | ¿Qué empresas acumulan más fallas? | Empresa × N Fallas; pizarra; orden descendente |
| Tabla de reincidentes | Tabla | ¿Cómo es cada reincidente? | Equipo, Empresa, Tecnología, N Fallas, % con Corte, Duración Mediana (min), MW Afectados; filtro del visual N Fallas ≥ 3; orden por N Fallas descendente |

## 5. Modelo semántico

### 5.1 Tablas

```
            dim_fecha (calendario, marcada como tabla de fechas)
                 │ 1
                 │
dim_empresa ─1───*  fact_eventos  *───1─ dim_tecnologia
                 │ *
                 │
                 1 dim_tipo_evento                         Metricas (tabla solo de medidas)
```

| Tabla | Origen | Filas | Columnas |
|---|---|---|---|
| `fact_eventos` | Power Query: `RutaDatos & "eventos.csv"` | 6 494 | id, inicio, final, fecha, empresa, ubicacion, equipo, equipo_id, familia_nombre, tecnologia, tipo_evento, causa, hubo_corte, duracion_min, evento_largo, kv, mw_generacion, mw_carga_interrumpida, mw_afectados, hora, descripcion |
| `dim_fecha` | DAX: `CALENDAR(DATE(2023,1,1), DATE(2025,12,31))` | 1 096 | Fecha, Año, Mes (nº), Nombre Mes, Mes Corto, Inicio de Mes, Año-Mes, Día de la Semana Nº, Día de la Semana, Temporada |
| `dim_empresa` | Power Query: referencia a fact, columnas empresa + tipo_empresa, sin duplicados | 147 | Empresa, Tipo de Empresa |
| `dim_tecnologia` | Power Query: tabla fija (`#table`) | 7 | Tecnología (clave), Nombre Tecnología, Orden |
| `dim_tipo_evento` | Power Query: tabla fija | 4 | Tipo de Evento (clave), Nombre Tipo, Orden |
| `Metricas` | Tabla vacía que solo contiene las medidas | — | — |

**Parámetro** `RutaDatos` (texto): carpeta que contiene `eventos.csv`, terminada en `\`. Ninguna consulta usa rutas
fijas; en otra máquina basta con ejecutar `uv run python -m src.set_ruta_datos` (con Desktop cerrado) o editar el
parámetro (Inicio → Transformar datos → Editar parámetros). La lectura y tipado del CSV está en la consulta compartida
`Eventos_Base` (no se carga al modelo), que usan `fact_eventos` y `dim_empresa`.

**Tipos en Power Query:** inicio y final como fecha/hora; fecha como fecha; hubo_corte y evento_largo como
verdadero/falso (el CSV usa `true`/`false`/vacío); kv, mw_*, duracion_min como decimales; hora e id como enteros.
El CSV está en UTF-8 con BOM (`Csv.Document` con `Encoding=65001`).

### 5.2 Relaciones (todas 1 a muchos, filtro en una sola dirección, de la dimensión al hecho)

| Desde (1) | Hacia (*) |
|---|---|
| dim_fecha[Fecha] | fact_eventos[fecha] |
| dim_empresa[Empresa] | fact_eventos[empresa] |
| dim_tecnologia[Tecnología] | fact_eventos[tecnologia] |
| dim_tipo_evento[Tipo de Evento] | fact_eventos[tipo_evento] |

### 5.3 Columnas calculadas (DAX simple)

| Tabla | Columna | Fórmula (resumen) | Ordenar por |
|---|---|---|---|
| fact_eventos | Rango de Duración | `SWITCH(TRUE(), [duracion_min] < 60, "< 1 h", [duracion_min] < 360, "1-6 h", [duracion_min] <= 1440, "6-24 h", "> 24 h")` | Rango de Duración Orden (1-4) |
| fact_eventos | Duración (h) | `[duracion_min] / 60` | — |
| fact_eventos | Rango de Tensión | `SWITCH(TRUE(), ISBLANK([kv]), "Sin dato", [kv] <= 30, "≤ 30 kV", [kv] < 70, "31-69 kV", [kv] <= 150, "70-150 kV", [kv] <= 300, "151-300 kV", "> 300 kV")` | Rango de Tensión Orden (1-6) |
| fact_eventos | Corte de Suministro | `IF(ISBLANK([hubo_corte]), "Sin dato", IF([hubo_corte], "Sí", "No"))` (*) | — |
| dim_fecha | Año, Mes, Nombre Mes, Mes Corto, Inicio de Mes, Año-Mes | `YEAR`, `MONTH`, `FORMAT` / `SWITCH`, `DATE(YEAR, MONTH, 1)`, `FORMAT([Fecha], "yyyy-mm")` | Nombre Mes y Mes Corto → Mes |
| dim_fecha | Día de la Semana Nº, Día de la Semana | `WEEKDAY([Fecha], 2)` (1 = lunes) y `SWITCH` con el nombre | Día de la Semana → Nº |
| dim_fecha | Temporada | `IF([Mes] IN {12,1,2,3,4}, "Lluvias", "Estiaje")` | — |

(*) Corregido en la Fase 5: `SWITCH` compara con `=` y en DAX BLANK = FALSE, así que los 2 873 eventos sin dato habrían salido como "No".

Además se ordenan `dim_tecnologia[Tecnología]` por Orden y `dim_tipo_evento[Tipo de Evento]` por Orden.
Las columnas técnicas (claves, órdenes, mw_generacion, mw_carga_interrumpida) quedan ocultas en la vista de informe.

### 5.4 Medidas (tabla `Metricas`)

| Medida | DAX | Formato | Referencia sin filtro |
|---|---|---|---|
| N Eventos | `COUNTROWS(fact_eventos)` | `#,0` | 6 494 |
| N Fallas | `CALCULATE([N Eventos], KEEPFILTERS(fact_eventos[tipo_evento] IN {"desconexión", "recierre"}))` | `#,0` | 4 715 |
| Duración Promedio (min) | `AVERAGE(fact_eventos[duracion_min])` | `#,0.0` | 374,0 |
| Duración Mediana (min) | `MEDIAN(fact_eventos[duracion_min])` | `#,0.0` | 85,0 |
| MW Afectados | `SUM(fact_eventos[mw_afectados])` | `#,0` | 106 164 |
| % con Corte | `DIVIDE(COALESCE(CALCULATE([N Eventos], fact_eventos[hubo_corte] = TRUE()), 0), CALCULATE([N Eventos], NOT ISBLANK(fact_eventos[hubo_corte])))` (**) | `0.0%` | 40,7 % |
| Eventos Mes Anterior | `CALCULATE([N Eventos], DATEADD(dim_fecha[Fecha], -1, MONTH))` | `#,0` | (dic-2025: 227) |
| Variación % | `DIVIDE([N Eventos] - [Eventos Mes Anterior], [Eventos Mes Anterior])` | `+0.0%;-0.0%;0.0%` | (dic-2025: −1,3 %) |
| Eventos Acumulados en el Año | `TOTALYTD([N Eventos], dim_fecha[Fecha])` | `#,0` | (dic-2025: 2 498) |
| Eventos por Mes | `DIVIDE([N Eventos], DISTINCTCOUNT(dim_fecha[Año-Mes]))` | `#,0.0` | 180,4 |
| Equipos con Fallas | `CALCULATE(DISTINCTCOUNT(fact_eventos[equipo_id]), KEEPFILTERS(fact_eventos[tipo_evento] IN {"desconexión", "recierre"}))` | `#,0` | 1 000 |
| Equipos Reincidentes | `COUNTROWS(FILTER(VALUES(fact_eventos[equipo_id]), [N Fallas] >= 3))` | `#,0` | 452 |

Notas:
- (**) Corregido en la Fase 5: sin `COALESCE`, C.E. y C.S. (eventos con dato, ninguno con corte) daban vacío en lugar de 0 %.
  Sigue vacío cuando no hay eventos con dato (p. ej. situación excepcional).
- `KEEPFILTERS` hace que, si el slicer de tipo de evento deja solo "situación excepcional", N Fallas y Equipos
  Reincidentes den 0 (en lugar de ignorar el slicer). Así se comporta también `src/metrics.py`.
- Cada medida tiene descripción en el modelo (texto de la columna "definicion" del CSV de referencia).
- Validación de la Fase 5: una consulta DAX por fila de `findings/metricas_referencia.csv` (297 filas por año,
  tecnología, tipo, temporada y mes). Resultado: 297/297 coinciden (diferencia máxima 5×10⁻⁷, redondeo del CSV).
  Donde no hay fallas el modelo devuelve vacío y Python 0 (N Fallas, Equipos con Fallas, Equipos Reincidentes): es intencional.

## 6. Accesibilidad y consistencia

- Texto alternativo en todos los visuales. Debe decir lo que muestra y el dato clave, por ejemplo: "Columnas apiladas
  de eventos por mes 2023-2025; las situaciones excepcionales (rojo) crecen de 234 a 805 entre 2023 y 2025".
- El color nunca es el único código: hay etiquetas de datos en barras y tarjetas, la leyenda está visible y la
  matriz muestra los números.
- El orden de tabulación sigue la lectura: título, slicers, KPIs y luego los visuales de izquierda a derecha y de
  arriba abajo.
- No quedan nombres crudos (`tipo_evento`, `Suma de mw_afectados`): se renombra en el modelo o en la proyección.
- Hay 4 tonos categóricos con contraste < 3:1 contra el blanco (naranja, aguamarina, amarillo, magenta). Para
  compensarlo, todos los visuales que los usan llevan etiquetas de datos o leyenda con texto.

## 7. Canonical design contract

```yaml
Design Brief:
  generated_by: powerbi-report-cli
  contract_version: 1
  mode: greenfield
  design_identity:
    tone: "sobrio técnico — fondo blanco, Segoe UI, tinta #191919/#666666, grillas #E6E6E6, sin decoración; el color solo codifica datos"
    signature: "el rojo marca la excepción — #EC4647 es el único tono de alerta y siempre significa 'situación excepcional'; la tecnología conserva sus 6 tonos en todas las páginas"
  archetype: Analytical
  navigation_model: none   # pestañas nativas; nivel básico, sin botones/bookmarks/drillthrough (D4)
  color_map:
    - measure: Metricas[N Eventos]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[N Fallas]
      color: "#2F3E4E"
      tint: "#DDE2E7"
    - measure: Metricas[Duración Mediana (min)]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[Duración Promedio (min)]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[% con Corte]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[MW Afectados]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[Eventos por Mes]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[Eventos Acumulados en el Año]
      color: "#4D5B6A"
      tint: "#E4E8EC"
    - measure: Metricas[Equipos Reincidentes]
      color: "#2F3E4E"
      tint: "#DDE2E7"
    - measure: Metricas[Equipos con Fallas]
      color: "#4D5B6A"
      tint: "#E4E8EC"
  category_colors:   # color por miembro de dimensión (legend/dataPoint); idéntico en todas las páginas
    dim_tecnologia[Tecnología]: { "línea": "#257DE0", "C.H.": "#F47230", "S.E.": "#00B894", "C.T.": "#F2A600", "C.E.": "#EE7FAC", "C.S.": "#008A17", "otro": "#8C8C8C" }
    dim_tipo_evento[Tipo de Evento]: { "desconexión": "#2F3E4E", "situación excepcional": "#EC4647", "recierre": "#8A99A8", "otro": "#C8C8C8" }
    dim_fecha[Temporada]: { "Lluvias": "#6A4CE2", "Estiaje": "#B3B3B3" }
    dim_fecha[Año]: { "2023": "#B3B3B3", "2024": "#8A99A8", "2025": "#2F3E4E" }
  heatmap_gradient: { min: "#F1F3F5", max: "#2F3E4E" }
  slicers_sync:   # mismos 4 slicers, misma posición, sincronizados en las 4 páginas
    - { id: fecha_slicer,      field: "dim_fecha[Fecha]",                 slicer_type: between,  sync_group: sg_fecha }
    - { id: empresa_slicer,    field: "dim_empresa[Empresa]",             slicer_type: dropdown, search: true, multi_select: true, sync_group: sg_empresa }
    - { id: tecnologia_slicer, field: "dim_tecnologia[Nombre Tecnología]", slicer_type: dropdown, multi_select: true, sync_group: sg_tecnologia }
    - { id: tipo_slicer,       field: "dim_tipo_evento[Nombre Tipo]",      slicer_type: dropdown, multi_select: true, sync_group: sg_tipo }
  pages:
    - name: "¿Cuántos eventos tiene el SEIN y dónde se concentran?"
      display_name: "Resumen"
      role: landing
      archetype: Executive
      layout_variant: B
      variant_rationale: "5 KPIs de importancia comparable sin una métrica héroe única (eventos, fallas, duración, corte, MW) → franja de KPIs + dos filas de análisis."
      navigation: []
      page_background: "#FFFFFF"
      layout_summary: "Banda título+4 slicers; franja de 5 KPIs; tendencia mensual apilada por tipo (ancha) + tecnología; abajo top empresas + causas."
      layout_contract:
        canvas: { width: 1920, height: 1080, margin: 32, gutter: 24, snap: 8 }
        grid:
          columns: 12
          rows: 12
          regions:
            header:     [1, 1, 7, 2]
            filters:    [7, 1, 13, 2]
            kpis:       [1, 2, 13, 4]
            trend:      [1, 4, 8, 9]
            tecnologia: [8, 4, 13, 9]
            empresas:   [1, 9, 7, 13]
            causas:     [7, 9, 13, 13]
        placements:
          - { id: page_title, region: header, kind: textbox, text: "¿Cuántos eventos tiene el SEIN y dónde se concentran?", purpose: "Plantear la pregunta de la página." }
          - { id: fecha_slicer, region: filters, kind: slicer, field_bindings: "dim_fecha[Fecha]", slicer_type: between, slot: 1, of: 4 }
          - { id: empresa_slicer, region: filters, kind: slicer, field_bindings: "dim_empresa[Empresa]", slicer_type: dropdown, slot: 2, of: 4 }
          - { id: tecnologia_slicer, region: filters, kind: slicer, field_bindings: "dim_tecnologia[Nombre Tecnología]", slicer_type: dropdown, slot: 3, of: 4 }
          - { id: tipo_slicer, region: filters, kind: slicer, field_bindings: "dim_tipo_evento[Nombre Tipo]", slicer_type: dropdown, slot: 4, of: 4 }
          - { id: kpi_eventos, region: kpis, kind: cardVisual, slot: 1, of: 5, purpose: "¿Cuántos eventos en el periodo?", field_bindings: "Metricas[N Eventos]", color_strategy: measure_match, label: "Eventos" }
          - { id: kpi_fallas, region: kpis, kind: cardVisual, slot: 2, of: 5, purpose: "¿Cuántos son fallas (desconexión o recierre)?", field_bindings: "Metricas[N Fallas]", color_strategy: measure_match, label: "Fallas", insight_basis: "Separa fallas de situaciones excepcionales (hallazgo 1)." }
          - { id: kpi_dur_med, region: kpis, kind: cardVisual, slot: 3, of: 5, purpose: "¿Cuánto dura un evento típico?", field_bindings: "Metricas[Duración Mediana (min)]", color_strategy: measure_match, label: "Duración mediana (min)" }
          - { id: kpi_corte, region: kpis, kind: cardVisual, slot: 4, of: 5, purpose: "¿Qué parte de los eventos corta suministro?", field_bindings: "Metricas[% con Corte]", color_strategy: measure_match, label: "% con corte (sobre eventos con dato)" }
          - { id: kpi_mw, region: kpis, kind: cardVisual, slot: 5, of: 5, purpose: "¿Cuánta potencia se afectó?", field_bindings: "Metricas[MW Afectados]", color_strategy: measure_match, label: "MW afectados (generación + carga)" }
          - id: tendencia_mensual
            region: trend
            kind: columnChart   # columnas apiladas
            purpose: "¿Cómo evolucionan los eventos mes a mes y de qué tipo son?"
            field_bindings: { Category: "dim_fecha[Inicio de Mes]", Y: "Metricas[N Eventos]", Series: "dim_tipo_evento[Nombre Tipo]", Tooltips: ["Metricas[Eventos Mes Anterior]", "Metricas[Variación %]"] }
            sort_policy: natural_order
            color_strategy: semantic   # category_colors.dim_tipo_evento
            title: "Eventos por mes y tipo"
            subtitle: "Rojo = situación excepcional"
          - id: eventos_tecnologia
            region: tecnologia
            kind: barChart
            purpose: "¿Qué tecnología acumula más eventos?"
            field_bindings: { Category: "dim_tecnologia[Nombre Tecnología]", Y: "Metricas[N Eventos]", Series: "dim_tecnologia[Tecnología]" }
            sort_policy: value_desc
            color_strategy: semantic   # category_colors.dim_tecnologia
            data_labels: true
            title: "Eventos por tecnología"
          - id: top_empresas
            region: empresas
            kind: barChart
            purpose: "¿Qué empresas titulares registran más eventos?"
            field_bindings: { Category: "dim_empresa[Empresa]", Y: "Metricas[N Eventos]" }
            visual_filter: "TopN 10 por N Eventos"
            sort_policy: value_desc
            color_strategy: measure_match
            data_labels: true
            title: "10 empresas con más eventos"
          - id: eventos_causa
            region: causas
            kind: barChart
            purpose: "¿Por qué ocurren los eventos?"
            field_bindings: { Category: "fact_eventos[Causa]", Y: "Metricas[N Eventos]" }
            sort_policy: value_desc
            color_strategy: measure_match
            data_labels: true
            title: "Eventos por causa"
            subtitle: "Clasificada a partir del texto del informe"
        space_audit:
          content_cell_count: 132
          placed_cell_count: 132
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region: { name: trend, pct_of_content: 27 }
          balance_rationale: "La tendencia apilada (prueba del hallazgo 1) es la región mayor; tecnología, empresas y causas reciben 18-19 % cada una; la franja de KPIs ocupa 2 filas."

    - name: "¿Qué eventos duran más y cuáles cortan suministro?"
      display_name: "Duración e impacto"
      role: detail
      archetype: Analytical
      layout_variant: B
      variant_rationale: "4 slicers en dropdown no llenan un riel (≈34 %) → slicers en línea; el contenido usa el ancho completo con 3 vistas de apoyo + tabla de detalle."
      navigation: []
      page_background: "#FFFFFF"
      layout_summary: "Banda título+slicers; 4 KPIs; fila de 3 gráficos (rango de duración, duración por tecnología, corte por tensión); abajo tabla de eventos de mayor impacto + MW por causa."
      layout_contract:
        canvas: { width: 1920, height: 1080, margin: 32, gutter: 24, snap: 8 }
        grid:
          columns: 12
          rows: 12
          regions:
            header:      [1, 1, 7, 2]
            filters:     [7, 1, 13, 2]
            kpis:        [1, 2, 13, 4]
            rango:       [1, 4, 5, 8]
            dur_tec:     [5, 4, 9, 8]
            corte_kv:    [9, 4, 13, 8]
            detalle:     [1, 8, 9, 13]
            mw_causa:    [9, 8, 13, 13]
        placements:
          - { id: page_title, region: header, kind: textbox, text: "¿Qué eventos duran más y cuáles cortan suministro?", purpose: "Plantear la pregunta de la página." }
          - { id: fecha_slicer, region: filters, kind: slicer, field_bindings: "dim_fecha[Fecha]", slicer_type: between, slot: 1, of: 4 }
          - { id: empresa_slicer, region: filters, kind: slicer, field_bindings: "dim_empresa[Empresa]", slicer_type: dropdown, slot: 2, of: 4 }
          - { id: tecnologia_slicer, region: filters, kind: slicer, field_bindings: "dim_tecnologia[Nombre Tecnología]", slicer_type: dropdown, slot: 3, of: 4 }
          - { id: tipo_slicer, region: filters, kind: slicer, field_bindings: "dim_tipo_evento[Nombre Tipo]", slicer_type: dropdown, slot: 4, of: 4 }
          - { id: kpi_dur_med, region: kpis, kind: cardVisual, slot: 1, of: 4, purpose: "¿Cuánto dura un evento típico?", field_bindings: "Metricas[Duración Mediana (min)]", color_strategy: measure_match, label: "Duración mediana (min)" }
          - { id: kpi_dur_prom, region: kpis, kind: cardVisual, slot: 2, of: 4, purpose: "¿Cuánto pesa la cola de eventos largos?", field_bindings: "Metricas[Duración Promedio (min)]", color_strategy: measure_match, label: "Duración promedio (min)", insight_basis: "Promedio ≫ mediana revela la cola de eventos > 24 h." }
          - { id: kpi_corte, region: kpis, kind: cardVisual, slot: 3, of: 4, purpose: "¿Qué parte corta suministro?", field_bindings: "Metricas[% con Corte]", color_strategy: measure_match, label: "% con corte (sobre eventos con dato)" }
          - { id: kpi_mw, region: kpis, kind: cardVisual, slot: 4, of: 4, purpose: "¿Cuánta potencia se afectó?", field_bindings: "Metricas[MW Afectados]", color_strategy: measure_match, label: "MW afectados" }
          - id: eventos_rango_duracion
            region: rango
            kind: columnChart   # apiladas
            purpose: "¿Cuántos eventos caen en cada rango de duración y de qué tipo?"
            field_bindings: { Category: "fact_eventos[Rango de Duración]", Y: "Metricas[N Eventos]", Series: "dim_tipo_evento[Nombre Tipo]" }
            sort_policy: natural_order   # Rango de Duración Orden
            color_strategy: semantic
            title: "Eventos por rango de duración"
          - id: duracion_tecnologia
            region: dur_tec
            kind: barChart
            purpose: "¿Qué tecnología tarda más en volver al servicio?"
            field_bindings: { Category: "dim_tecnologia[Nombre Tecnología]", Y: "Metricas[Duración Mediana (min)]", Series: "dim_tecnologia[Tecnología]" }
            sort_policy: value_desc
            color_strategy: semantic
            data_labels: true
            title: "Duración mediana por tecnología (min)"
          - id: corte_tension
            region: corte_kv
            kind: columnChart
            purpose: "¿A qué tensión es más probable cortar suministro?"
            field_bindings: { Category: "fact_eventos[Rango de Tensión]", Y: "Metricas[% con Corte]", Tooltips: ["Metricas[N Eventos]"] }
            sort_policy: natural_order   # Rango de Tensión Orden
            color_strategy: measure_match
            data_labels: true
            title: "% con corte por nivel de tensión"
            subtitle: "Sobre eventos cuyo informe dice si hubo corte"
          - id: tabla_mayor_impacto
            region: detalle
            kind: tableEx
            purpose: "¿Cuáles fueron los eventos de mayor impacto?"
            field_bindings: ["fact_eventos[inicio]", "fact_eventos[empresa]", "fact_eventos[ubicacion]", "dim_tipo_evento[Nombre Tipo]", "fact_eventos[Duración (h)]", "fact_eventos[mw_afectados]", "fact_eventos[Corte de Suministro]", "fact_eventos[descripcion]"]
            display_names: ["Inicio", "Empresa", "Ubicación", "Tipo", "Duración (h)", "MW afectados", "Corte", "Descripción"]
            visual_filter: "TopN 25 por MW Afectados"
            sort_policy: value_desc   # MW afectados
            color_strategy: none
            title: "25 eventos con más MW afectados"
          - id: mw_por_causa
            region: mw_causa
            kind: barChart
            purpose: "¿Qué causas explican los MW afectados?"
            field_bindings: { Category: "fact_eventos[Causa]", Y: "Metricas[MW Afectados]" }
            sort_policy: value_desc
            color_strategy: measure_match
            data_labels: true
            title: "MW afectados por causa"
        space_audit:
          content_cell_count: 132
          placed_cell_count: 132
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region: { name: detalle, pct_of_content: 30 }
          balance_rationale: "Tres gráficos de apoyo iguales (12 % c/u, 4×4 celdas) responden las tres sub-preguntas; la tabla de detalle es la mayor región (30 %, < 45 %) porque sus 8 columnas necesitan ancho; MW por causa completa la fila."

    - name: "¿Cuándo ocurren los eventos?"
      display_name: "Patrones temporales"
      role: detail
      archetype: Analytical
      layout_variant: C
      variant_rationale: "La pregunta es comparar muchas celdas tiempo×tiempo (24 horas × 7 días): la matriz con escala de color es la vista protagonista; sin KPIs, con tres comparaciones de apoyo."
      navigation: []
      page_background: "#FFFFFF"
      layout_summary: "Banda título+slicers; matriz hora×día (héroe) + causa por temporada; abajo perfil por mes del año + acumulado por año."
      layout_contract:
        canvas: { width: 1920, height: 1080, margin: 32, gutter: 24, snap: 8 }
        grid:
          columns: 12
          rows: 12
          regions:
            header:     [1, 1, 7, 2]
            filters:    [7, 1, 13, 2]
            heatmap:    [1, 2, 9, 8]
            temporada:  [9, 2, 13, 8]
            mes_anio:   [1, 8, 7, 13]
            acumulado:  [7, 8, 13, 13]
        placements:
          - { id: page_title, region: header, kind: textbox, text: "¿Cuándo ocurren los eventos?", purpose: "Plantear la pregunta de la página." }
          - { id: fecha_slicer, region: filters, kind: slicer, field_bindings: "dim_fecha[Fecha]", slicer_type: between, slot: 1, of: 4 }
          - { id: empresa_slicer, region: filters, kind: slicer, field_bindings: "dim_empresa[Empresa]", slicer_type: dropdown, slot: 2, of: 4 }
          - { id: tecnologia_slicer, region: filters, kind: slicer, field_bindings: "dim_tecnologia[Nombre Tecnología]", slicer_type: dropdown, slot: 3, of: 4 }
          - { id: tipo_slicer, region: filters, kind: slicer, field_bindings: "dim_tipo_evento[Nombre Tipo]", slicer_type: dropdown, slot: 4, of: 4 }
          - id: matriz_hora_dia
            region: heatmap
            kind: pivotTable   # matriz
            purpose: "¿A qué hora y qué día de la semana ocurren los eventos?"
            field_bindings: { Rows: "dim_fecha[Día de la Semana]", Columns: "fact_eventos[hora]", Values: "Metricas[N Eventos]" }
            sort_policy: natural_order   # Lunes→Domingo, 0→23
            color_strategy: gradient     # heatmap_gradient, fondo de celda (formato condicional básico)
            totals: { row: false, column: false }
            title: "Eventos por hora de inicio y día de la semana"
            subtitle: "Más oscuro = más eventos"
          - id: causa_temporada
            region: temporada
            kind: clusteredBarChart
            purpose: "¿Qué causas aumentan en temporada de lluvias?"
            field_bindings: { Category: "fact_eventos[Causa]", Y: "Metricas[Eventos por Mes]", Series: "dim_fecha[Temporada]" }
            sort_policy: value_desc
            color_strategy: semantic   # category_colors.dim_fecha[Temporada]
            title: "Eventos por mes según causa y temporada"
            subtitle: "Promedio mensual (lluvias: dic–abr)"
          - id: perfil_mes_anio
            region: mes_anio
            kind: columnChart
            purpose: "¿Qué meses del año concentran más eventos?"
            field_bindings: { Category: "dim_fecha[Mes Corto]", Y: "Metricas[Eventos por Mes]", Series: "dim_fecha[Temporada]" }
            sort_policy: natural_order   # Mes
            color_strategy: semantic
            data_labels: true
            title: "Eventos promedio por mes del año"
          - id: acumulado_anual
            region: acumulado
            kind: lineChart
            purpose: "¿Cómo se acumulan los eventos en cada año y cuál va por encima?"
            field_bindings: { Category: "dim_fecha[Mes Corto]", Y: "Metricas[Eventos Acumulados en el Año]", Series: "dim_fecha[Año]" }
            sort_policy: natural_order
            color_strategy: semantic   # category_colors.dim_fecha[Año]
            title: "Eventos acumulados en el año"
        space_audit:
          content_cell_count: 132
          placed_cell_count: 132
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region: { name: heatmap, pct_of_content: 36 }
          balance_rationale: "La matriz 7×24 necesita ~1 230 px de ancho para celdas legibles (héroe de la variante); los tres apoyos tienen ≥ 4×5 celdas, legibles con leyenda."

    - name: "¿Qué equipos y empresas fallan una y otra vez?"
      display_name: "Reincidentes"
      role: detail
      archetype: Comparative
      layout_variant: C
      variant_rationale: "Ranking de muchas entidades (1 000 equipos, 147 empresas) sobre una sola métrica (N Fallas): la posición en el ranking es el mensaje; no hay periodo base para slope graph → ranking largo + apoyos."
      navigation: []
      page_background: "#FFFFFF"
      layout_summary: "Banda título+slicers; 3 KPIs de reincidencia; ranking top 15 equipos (alto, izquierda); a la derecha top 10 empresas y tabla de reincidentes."
      layout_contract:
        canvas: { width: 1920, height: 1080, margin: 32, gutter: 24, snap: 8 }
        grid:
          columns: 12
          rows: 12
          regions:
            header:       [1, 1, 7, 2]
            filters:      [7, 1, 13, 2]
            kpis:         [1, 2, 13, 4]
            top_equipos:  [1, 4, 7, 13]
            top_empresas: [7, 4, 13, 8]
            tabla:        [7, 8, 13, 13]
        placements:
          - { id: page_title, region: header, kind: textbox, text: "¿Qué equipos y empresas fallan una y otra vez?", purpose: "Plantear la pregunta de la página." }
          - { id: fecha_slicer, region: filters, kind: slicer, field_bindings: "dim_fecha[Fecha]", slicer_type: between, slot: 1, of: 4 }
          - { id: empresa_slicer, region: filters, kind: slicer, field_bindings: "dim_empresa[Empresa]", slicer_type: dropdown, slot: 2, of: 4 }
          - { id: tecnologia_slicer, region: filters, kind: slicer, field_bindings: "dim_tecnologia[Nombre Tecnología]", slicer_type: dropdown, slot: 3, of: 4 }
          - { id: tipo_slicer, region: filters, kind: slicer, field_bindings: "dim_tipo_evento[Nombre Tipo]", slicer_type: dropdown, slot: 4, of: 4 }
          - { id: kpi_reincidentes, region: kpis, kind: cardVisual, slot: 1, of: 3, purpose: "¿Cuántos equipos fallan 3 o más veces?", field_bindings: "Metricas[Equipos Reincidentes]", color_strategy: measure_match, label: "Equipos reincidentes (≥ 3 fallas)", insight_basis: "Con Equipos con Fallas al lado se lee la proporción (452 de 1 000)." }
          - { id: kpi_equipos_fallas, region: kpis, kind: cardVisual, slot: 2, of: 3, purpose: "¿Cuántos equipos fallaron al menos una vez?", field_bindings: "Metricas[Equipos con Fallas]", color_strategy: measure_match, label: "Equipos con alguna falla" }
          - { id: kpi_fallas, region: kpis, kind: cardVisual, slot: 3, of: 3, purpose: "¿Cuántas fallas en el periodo?", field_bindings: "Metricas[N Fallas]", color_strategy: measure_match, label: "Fallas (desconexión + recierre)" }
          - id: ranking_equipos
            region: top_equipos
            kind: barChart
            purpose: "¿Qué equipos acumulan más fallas?"
            field_bindings: { Category: "fact_eventos[equipo_id]", Y: "Metricas[N Fallas]", Series: "dim_tecnologia[Nombre Tecnología]" }
            display_names: { "fact_eventos[equipo_id]": "Equipo" }
            visual_filter: "TopN 15 por N Fallas"
            sort_policy: value_desc
            color_strategy: semantic   # category_colors.dim_tecnologia
            data_labels: true
            title: "15 equipos con más fallas"
          - id: ranking_empresas
            region: top_empresas
            kind: barChart
            purpose: "¿Qué empresas titulares acumulan más fallas?"
            field_bindings: { Category: "dim_empresa[Empresa]", Y: "Metricas[N Fallas]" }
            visual_filter: "TopN 10 por N Fallas"
            sort_policy: value_desc
            color_strategy: measure_match
            data_labels: true
            title: "10 empresas con más fallas"
          - id: tabla_reincidentes
            region: tabla
            kind: tableEx
            purpose: "¿Cómo es cada equipo reincidente (corte, duración, MW)?"
            field_bindings: ["fact_eventos[equipo_id]", "fact_eventos[empresa]", "dim_tecnologia[Nombre Tecnología]", "Metricas[N Fallas]", "Metricas[% con Corte]", "Metricas[Duración Mediana (min)]", "Metricas[MW Afectados]"]
            display_names: ["Equipo", "Empresa", "Tecnología", "Fallas", "% con corte", "Duración mediana (min)", "MW afectados"]
            visual_filter: "N Fallas >= 3"
            sort_policy: value_desc   # Fallas
            color_strategy: none
            title: "Equipos reincidentes"
            subtitle: "3 o más desconexiones o recierres en el periodo filtrado"
        space_audit:
          content_cell_count: 132
          placed_cell_count: 132
          empty_cell_pct: 0
          unplaced_regions: []
          largest_region: { name: top_equipos, pct_of_content: 41 }
          balance_rationale: "El ranking de 15 equipos con nombres largos necesita altura (9 filas) para etiquetas legibles; es el héroe de la variante C y queda bajo el 45 %; empresas y tabla comparten la columna derecha."

  interaction_pattern:
    drill_targets: []
    cross_filter_rules: "Filtro cruzado por defecto (Highlight en columnas/barras). Los 4 slicers filtran todos los visuales; sincronizados entre páginas por sync_group."
  accessibility:
    alt_text_strategy: "headline+dato: qué muestra + el número clave del hallazgo (p. ej. 'Matriz hora × día; el pico está entre 13 y 16 h')"
    contrast_notes: "Naranja, aguamarina, amarillo y magenta < 3:1 contra blanco → etiquetas de datos o leyenda visibles en todo visual que los use. Texto secundario #666666 (5,7:1) como mínimo; nada de gris más claro para texto."
  typography:
    font: "Segoe UI"
    page_title: { size: 20, weight: semibold, color: "#191919" }
    visual_title: { size: 12, weight: semibold, color: "#191919" }
    subtitle: { size: 10, color: "#666666" }
    labels: { size: 10, color: "#666666" }
    kpi_value: { size: 28, weight: semibold, color: "#191919" }
    kpi_label: { size: 10, color: "#666666" }
  per_visual_formatting:
    border: { show: true, color: "#E6E6E6", width: 1, radius: 4 }
    visual_header: hidden
    gridlines: { axis: value, color: "#E6E6E6", style: solid }
    textbox_padding: 0
    card_padding: 0
  theme:
    base: "references/design/assets/base.json adaptado (salvaguardas por tipo conservadas)"
    name: "COES Sobrio"
    dataColors: ["#257DE0", "#F47230", "#00B894", "#F2A600", "#EE7FAC", "#008A17", "#6A4CE2", "#EC4647"]
    background: "#FFFFFF"
    foreground: "#191919"
    secondary_foreground: "#666666"
    table_accent: "#2F3E4E"
    user_overrides: "Fondo blanco y Segoe UI son decisión del grupo (no cambiar a gris)."
```

## 8. Lo que NO incluye (alcance)

Bookmarks, drillthrough, botones de navegación, visuales de AppSource, grupos de cálculo, parámetros de campo,
DAX avanzado (variables complejas, iteradores anidados) y publicación en el servicio.

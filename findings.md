# Hallazgos — Eventos Relevantes del COES (2023–2025)

Base: 6 494 eventos con inicio entre 2023-01-01 y 2025-12-31 (`data/processed/eventos.parquet`).
Análisis completo y código de cada número: `notebooks/eda.ipynb`. Valores de KPI para validar Power BI:
`findings/metricas_referencia.csv`.

**Convenciones.**
- **Fallas** son los eventos de tipo *desconexión* o *recierre* (4 715). Las *situaciones excepcionales* (1 545)
  son declaraciones operativas que se renuevan casi a diario sobre el mismo equipo y se analizan aparte.
- El **% con corte** se calcula sobre los 3 621 eventos cuyo texto dice si hubo o no interrupción de suministro.
- Todas las clasificaciones (causa, tipo, corte, MW, kV) salen de reglas de texto sobre la descripción y el
  detalle (`src/parse.py`, 33 tests). Su cobertura está en `docs/calidad_features.md`.

---

## 1. El aumento de eventos en 2025 lo explican las situaciones excepcionales, no las fallas

![F1](findings/img/F1_crecimiento_situaciones_excepcionales.png)

- Los eventos subieron de **1 979 (2023) a 2 498 (2025), +26,2 %**. Las situaciones excepcionales pasaron de
  **234 a 805 (×3,4)**.
- Las fallas (desconexión + recierre) se mantuvieron estables: **1 632, 1 473 y 1 610**.
- Tres equipos concentran **1 221 de las 1 545** situaciones excepcionales (79 %): S.E. Portillo (663),
  L-2051 Mantaro–Cotaruse (290) y L-1122 Tingo María–Aucayacu (268).

**Lectura.** Un tablero que muestre solo "N eventos" sugeriría que el sistema empeoró en 2025. En realidad lo
que creció fue el registro de declaraciones operativas sobre tres instalaciones.

**Limitación.** El portal no explica por qué se redeclara a diario la misma situación excepcional. El aumento
puede deberse a un cambio de práctica de registro del COES y no a un deterioro físico.

## 2. En temporada de lluvias hay 35 % más fallas por mes, y la descarga atmosférica duplica su peso

![F2](findings/img/F2_temporada_lluvias.png)

- Promedio de fallas por mes: **154,1 en lluvias (dic–abr) frente a 114,5 en estiaje (may–nov), +34,6 %**.
  El mes con más fallas es febrero (172 en promedio) y el que menos tiene es julio (89).
- La descarga atmosférica explica el **23,5 % de las fallas en lluvias y el 11,5 % en estiaje**.
  El **66,3 %** de las 821 fallas por descarga ocurre en lluvias.

**Limitación.** Son tres temporadas, y la de dic-2025 queda incompleta porque su enero–abril cae en 2026.
"Lluvias" se define por calendario (dic–abr), no por la precipitación real de cada zona. Octubre y noviembre
(149 y 136) ya son altos, lo que sugiere que la temporada real empieza antes en algunas zonas.

## 3. Las descargas atmosféricas se concentran entre el mediodía y las 7 p. m.

![F3](findings/img/F3_hora_descargas.png)

- **El 67,1 % de las fallas por descarga atmosférica empieza entre las 12:00 y las 18:59**, frente al 36,1 % de las
  fallas por otras causas. El pico está a las 15:00.
- Las demás causas se reparten de forma bastante pareja durante el día. Por eso la matriz hora × día del
  dashboard mostrará un "bloque de tarde".

**Limitación.** La hora es la de inicio que registra el COES (hora local). La causa "descarga atmosférica" sale
del texto del informe; 656 fallas tienen causa "no especificada" y una parte también podría ser descargas.

## 4. A menor tensión, más probable es que la falla corte el suministro

![F4](findings/img/F4_tension_corte.png)

- Eventos con corte: **82,7 % a 60 kV (n = 733) y 25,9 % a 220 kV (n = 506)**. Agrupados: **76,3 % en
  ≤ 66 kV y 25,7 % en ≥ 220 kV**.
- Es coherente con la topología: la red de 220–500 kV está mallada (si sale una línea, otra toma la carga),
  mientras que las de 50–66 kV suelen ser radiales y alimentan una sola subestación.

**Limitación.** El 44,2 % de los eventos no dice si hubo corte y se excluye del cálculo. Además, el kV sale del
texto (31,9 % sin dato), sobre todo en generadores, donde la tensión del equipo no se menciona.

## 5. El 45 % de los equipos con fallas son reincidentes y concentran el 85 % de las fallas; cuatro líneas de Puno encabezan la lista

![F5](findings/img/F5_reincidentes.png)

- **452 de 1 000 equipos** con alguna falla tuvieron 3 o más (reincidentes). Juntos suman **4 001 de las 4 715
  fallas (84,9 %)**.
- Cuatro líneas de 60 kV de Puno (L-6007, L-6024, L-6021 y L-6027; Electro Puno y Aruntani) ocupan los
  primeros puestos con **233 fallas (4,9 % del total)**. En ellas, el **59,7 %** se debe a descargas atmosféricas,
  el **64,4 %** ocurre en lluvias y el **99,1 %** de las que tienen dato cortó suministro.

**Limitación.** `equipo_id` une Ubicación y Equipo normalizados. Si el COES cambia el nombre de un equipo
(por ejemplo `L-2280` y `L-2280_OLD`), lo cuenta como dos equipos distintos. Además, en las centrales el
"equipo" a veces es la central completa y a veces un grupo, lo que mezcla niveles de detalle.

## 6. Las desconexiones de centrales eólicas duran mucho más que el resto

![F6](findings/img/F6_duracion_tecnologia.png)

- Duración mediana de las desconexiones: **línea 16 min, S.E. 1,2 h, C.T. 1,3 h, C.H. 1,5 h, C.S. 2,2 h y
  C.E. 18,4 h**.
- Hay **158 desconexiones de más de 24 h**: 51 en C.H., 49 en líneas, 23 en C.E., 19 en S.E., 12 en C.T. y
  4 en C.S. Las 23 de C.E. equivalen a un tercio de todas las desconexiones eólicas (66).
- Lectura: en los parques eólicos, cuando falla un circuito de media tensión, queda fuera de servicio hasta
  que lo inspeccionan ("quedó indisponible para su inspección"). En cambio, las líneas suelen reconectarse en
  minutos.

**Limitación.** C.E. tiene 66 desconexiones y C.S. solo 13, así que sus medianas son frágiles. La duración es
Final − Inicio del registro: cuando un equipo queda "indisponible", el Final puede marcar la declaración de
disponibilidad y no la reconexión física.

## 7. Los generadores fallan por el equipo; las líneas, por el entorno

![F7](findings/img/F7_causas_generacion_lineas.png)

- En generación (C.H., C.T., C.E., C.S.; 2 021 fallas), **la falla de equipo explica el 43,4 %**, y la descarga
  atmosférica más la causa ambiental, solo el 4,7 %.
- En líneas (2 200 fallas), **descarga atmosférica (34,9 %) y ambiental (17,1 %) suman el 52,0 %**, y la falla
  de equipo es apenas el 5,5 %.
- Implicación: para reducir fallas en generación hay que mejorar el mantenimiento de los equipos; en líneas,
  invertir en apantallamiento, pararrayos y franja de servidumbre.

**Limitación.** "Falla de equipo" agrupa causas muy distintas (sensores, válvulas, control, cables). Además,
entre el 10 % y el 17 % de cada grupo queda "en investigación" o "no especificada", y podría cambiar el reparto.

---

## Resumen de números clave

| KPI (sin filtro) | valor |
|---|---|
| N eventos | 6 494 |
| Duración promedio / mediana | 374,0 min / 85,0 min |
| MW afectados (generación + carga) | 106 163,8 MW |
| % con corte (sobre eventos con dato) | 40,7 % |
| Equipos reincidentes (≥ 3 fallas) | 452 |
| Eventos 2025 / acumulado a dic-2025 | 2 498 |
| Dic-2025 frente a nov-2025 | 224 frente a 227 (−1,3 %) |

Lista completa por año, tecnología, tipo, temporada y mes: `findings/metricas_referencia.csv` (246 filas).

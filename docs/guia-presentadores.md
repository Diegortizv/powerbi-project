# Guía de estudio para los presentadores

**Proyecto:** Eventos relevantes del sistema eléctrico peruano (COES, 2023–2025). Análisis exploratorio y dashboard en Power BI.

Esta guía reúne lo que los 5 presentadores necesitan saber para explicar el proyecto a un jurado que no conoce
el sector eléctrico. Primero va el contexto, después los datos, el dashboard, los hallazgos y las preguntas
probables. Todas las cifras salen del proyecto (`findings.md`, `findings/metricas_referencia.csv` y consultas
al modelo de Power BI). Las cifras de contexto sobre el Perú que no salen de nuestros datos están marcadas con
**(contexto)**. Conviene confirmarlas en la web del COES antes de la presentación.

---

## 0. El proyecto en 30 segundos

> El COES coordina la red eléctrica del Perú y publica cada "evento relevante": un equipo que se desconecta, una
> línea que se reconecta sola o una alerta de operación. Descargamos los **6 494 eventos de 2023 a 2025**,
> convertimos sus textos en datos y construimos un dashboard que cuenta tres cosas:
> 1. **Los eventos crecieron 26 %, pero las fallas no.** Lo que creció son las alertas ("situaciones excepcionales")
>    sobre tres instalaciones.
> 2. **Las fallas siguen al clima.** En temporada de lluvias hay 35 % más fallas por mes. Los rayos causan la
>    mayoría de ellas y caen por la tarde.
> 3. **El daño se concentra donde la red es radial.** En la red regional de 31–69 kV, el 83 % de los eventos deja
>    usuarios sin luz. Cuatro líneas de 60 kV de Puno encabezan el ranking de fallas.
>
> Si hubiera que priorizar inversión, lo primero es proteger contra rayos las líneas regionales reincidentes.

---

## 1. Contexto: cómo funciona la electricidad en el Perú

### 1.1 El camino de la electricidad

```
 GENERACIÓN            TRANSMISIÓN                SUBESTACIÓN         DISTRIBUCIÓN           USUARIO
 (centrales)  ──►  líneas de alta tensión  ──►  baja la tensión ──►  redes de la ciudad ──►  casas, minas,
 hidro, gas,       500 / 220 / 138 kV            (transformadores)   60 kV → 22,9 / 10 kV     fábricas
 eólica, solar     (red troncal)
```

- **Central (generación).** Produce la energía. En los datos aparece como **C.H.** (hidroeléctrica), **C.T.**
  (térmica, sobre todo a gas), **C.E.** (eólica) y **C.S.** (solar).
- **Línea de transmisión.** Son los cables de alta tensión que llevan la energía a largas distancias. En los
  datos su código empieza con **L-**. Por ejemplo, *L-6007* es una línea de 60 kV y *L-2051*, una de 220 kV. Por
  convención, el primer dígito o los primeros dígitos del código suelen indicar la tensión.
- **Subestación (S.E.).** Es el nodo donde se conectan las líneas y donde los transformadores suben o bajan la
  tensión.
- **Tensión (kV, kilovoltios).** Mientras más alta, más lejos y más energía se transporta. Hay dos niveles que
  conviene conocer:
  - **220–500 kV:** la red troncal nacional, que une regiones.
  - **31–69 kV (sobre todo 60 kV):** redes regionales que llevan la energía de la red troncal a ciudades y
    provincias.

### 1.2 Red mallada y red radial (clave para el hallazgo 3)

- **Mallada.** Hay varios caminos para llegar al mismo punto. Si una línea sale de servicio, otra toma la carga y
  el usuario ni se entera. Así es la red de 220–500 kV.
- **Radial.** Hay un solo camino, como una rama de árbol. Si esa línea sale, todo lo que cuelga de ella se queda
  sin luz. Así suelen ser las redes regionales de 60 kV, sobre todo en zonas rurales o de sierra.

Analogía para el jurado: la red mallada es como una ciudad con muchas calles, y si cierran una se usa otra. La
radial es como un camino único a un pueblo: si se cae un puente, el pueblo queda aislado.

### 1.3 El SEIN

**SEIN = Sistema Eléctrico Interconectado Nacional.** Es la red que une centrales, líneas y subestaciones de casi
todo el país en un solo sistema. Quedan fuera algunos sistemas aislados, como Iquitos **(contexto)**. Como todo
está conectado, una falla en un punto puede afectar a otros, y por eso alguien tiene que coordinar la operación.

Matriz de generación aproximada **(contexto)**: cerca de la mitad es hidroeléctrica y cerca del 40 % es térmica a
gas natural de Camisea. La eólica y la solar son pocas, pero están creciendo. Por eso en los datos hay muchas
centrales hidroeléctricas (C.H.).

### 1.4 El COES

**COES = Comité de Operación Económica del Sistema Interconectado Nacional.**

- Es una entidad privada sin fines de lucro. La crearon la Ley de Concesiones Eléctricas (D.L. 25844, 1992) y la
  Ley 28832 (2006) **(contexto)**.
- Sus integrantes son las empresas del sector: generadoras, transmisoras, distribuidoras y grandes usuarios
  ("usuarios libres", como las mineras).
- **Qué hace:** coordina en tiempo real la operación del SEIN para que haya electricidad al menor costo sin
  perder seguridad. Decide qué centrales operan y administra el mercado eléctrico de corto plazo.
- **Qué no hace:** no es dueño de las centrales ni de las líneas, y no las repara. El dueño de cada equipo es la
  **empresa titular**, la columna *Empresa* del dashboard.
- **Quién lo supervisa:** OSINERGMIN fiscaliza y el Ministerio de Energía y Minas (MINEM) dicta la política
  **(contexto)**.

### 1.5 Qué es un "evento relevante"

Es todo hecho de la operación diaria que el COES informa porque afecta, o pudo afectar, al sistema. El COES lo
publica en su portal (<https://www.coes.org.pe/Portal/Eventos/Relevantes>) con estos datos: empresa, ubicación,
equipo, hora de inicio y fin, una descripción corta y un detalle en texto libre. Un ejemplo real:

> *Desconectó la línea L-6577 (Portillo - Ñaña) de 60 kV por actuación de la protección diferencial (87L) ante
> falla, debido a causas que se encuentran en investigación, según lo informado por LUZ DEL SUR, titular de la
> línea. No hubo interrupción de suministros. A las 20:47:09 h, se conectó la línea L-6577.*

Del texto sacamos el **tipo**, la **causa**, si hubo **corte**, la **tensión** y los **MW**. Ver la sección 3.

---

## 2. Glosario (para tener a mano)

| Término | Qué significa | Cómo explicarlo en una frase |
|---|---|---|
| **Evento relevante** | Registro del COES sobre un hecho de la operación | "Una entrada del cuaderno de bitácora del sistema eléctrico" |
| **Desconexión** | Un equipo sale de servicio: se abre su interruptor por una falla, una protección o una maniobra | "Se apaga una línea o una central" |
| **Recierre** | La protección abre la línea y la vuelve a cerrar sola en fracciones de segundo o segundos. Suele deberse a una falla pasajera, como un rayo | "Un parpadeo: la línea se cae y se levanta sola" |
| **Falla** (definición nuestra) | Desconexión + recierre (4 715 eventos) | "Un equipo que salió de servicio, aunque sea un instante" |
| **Situación excepcional** | Declaración del COES de que una instalación opera fuera de sus condiciones normales, por ejemplo con sobrecarga, para no cortar el suministro. Se redeclara casi a diario mientras dure | "Una alerta: no es una falla, es operar al límite" |
| **Otro** (tipo) | Energizaciones de equipos nuevos, importación o exportación de energía con Ecuador, etc. (234) | "Maniobras que no son fallas" |
| **Corte de suministro** | El evento dejó usuarios sin energía (interrupción) | "Alguien se quedó sin luz" |
| **% con corte** | Eventos con corte ÷ eventos cuyo informe dice si hubo corte o no | "De los casos en que sabemos, cuántos cortaron luz" |
| **kV** | Kilovoltios, el nivel de tensión de la red | "Qué tan 'grande' es la autopista eléctrica" |
| **MW** | Megavatios, potencia. Aquí suma la generación perdida y la carga interrumpida | "Cuánta energía se dejó de producir o de entregar en ese momento" |
| **Equipo reincidente** | Equipo con 3 o más fallas en el periodo filtrado | "El que se repite" |
| **Temporada de lluvias** | Diciembre a abril (lluvias y tormentas en los Andes) | "El invierno andino" |
| **Estiaje** | Mayo a noviembre (época seca) | "La época seca" |
| **Descarga atmosférica** | Un rayo que cae sobre la línea o cerca de ella | "Un rayo" |
| **Protección** | Relés que detectan una anomalía y abren el circuito para evitar daños | "El 'fusible inteligente' de la red" |
| **Titular** | Empresa dueña del equipo | "El responsable de repararlo" |
| **C.H. / C.T. / C.E. / C.S. / S.E. / L-** | Central hidroeléctrica / térmica / eólica / solar / subestación / línea | |

---

## 3. Los datos: de dónde salen y qué les hicimos

### 3.1 Extracción (Fase 1)

- **Fuente:** el portal público de Eventos Relevantes del COES. No pide login ni tiene CAPTCHA, `robots.txt` no
  existe y no hay términos de uso que prohíban la descarga.
- **Cuidado ético:** como máximo 1 consulta por segundo, un nombre de cliente identificable y caché para no
  repetir consultas. El programa se detiene si aparece un bloqueo. No se evadió ninguna protección.
- **Método:** consultamos el portal mes a mes (36 meses) y, por cada evento, descargamos su detalle. Del Excel
  que exporta el portal tomamos además la "familia" (tipo de equipo).
- **Volumen:** 6 551 filas, que quedan en **6 496 eventos únicos**. Algunos eventos largos aparecen en varios
  meses y se deduplicaron. La descarga tomó unos **108 minutos**, sin reintentos.
- **Periodo de análisis:** eventos que **empiezan** entre el 1-ene-2023 y el 31-dic-2025: **6 494**.
- **Controles de calidad:** 0 fechas ilegibles, 0 eventos con fin antes del inicio, 0 caracteres corruptos y
  detalle descargado en el 100 % de los casos (15 llegan vacíos desde el portal).

### 3.2 Transformación (Fase 2): del texto a columnas

El portal no trae columnas como "causa" o "hubo corte": solo texto. Las construimos con **reglas de palabras
clave** (`src/parse.py`, con pruebas automáticas):

| Columna | Regla en simple | Sin clasificar |
|---|---|---|
| **Tipo de evento** | "situación excepcional" → excepcional; "recierre" → recierre; "desconectó/apertura/disparo…" → desconexión; si no, "otro" | 3,6 % ("otro") |
| **Tecnología** | Prefijo de la ubicación (C.H., L., S.E.…); si falta, la familia del equipo | 0,1 % |
| **Causa** | Palabras clave en orden de prioridad: rayo, investigación, falla externa, mantenimiento, ambiental, falla de equipo, sobrecarga u operación, no especificada y protección (esta solo si no hay otra) | 6,5 % |
| **Hubo corte** | "interrumpió", "rechazo de carga" → sí; "no hubo interrupción" → no; si el texto no dice nada → sin dato | **44,2 % sin dato** |
| **kV** | Número seguido de "kV" en el texto | 31,9 % sin dato (sobre todo centrales) |
| **MW** | Número seguido de "MW", separado en generación y carga | 42,7 % sin dato |
| **Equipo** | Ubicación + equipo normalizados, para contar reincidencias | — |

Detalle de la cobertura: `docs/calidad_features.md`.

### 3.3 Decisiones de análisis (las aprobó el grupo)

1. **Fallas = desconexión + recierre.** Las situaciones excepcionales se analizan aparte porque se redeclaran
   casi a diario sobre el mismo equipo. La S.E. Portillo sola tiene 663, y contarlas como fallas inflaría todo.
2. **Reincidente = 3 o más fallas** (no se cuentan situaciones excepcionales).
3. **% con corte** se calcula solo sobre los eventos que dicen si hubo corte (3 621). Los demás no se cuentan
   como "no".
4. **MW afectados = MW de generación perdida + MW de carga interrumpida.**
5. **Lluvias = dic–abr** por calendario, no por la lluvia medida en cada zona.

---

## 4. El modelo de Power BI en simple

- **Tabla principal `fact_eventos`:** una fila por evento (6 494).
- **Tablas de apoyo** que sirven para filtrar: **fechas** (año, mes, temporada), **empresas**, **tecnología** y
  **tipo de evento**. Cada una se relaciona con la tabla principal en una sola dirección (de 1 a muchos).
- **Medidas principales** (tabla `Metricas`):

| Medida | Qué calcula |
|---|---|
| N Eventos | Cuenta de eventos |
| N Fallas | Eventos de tipo desconexión o recierre |
| % con Corte | Eventos con corte ÷ eventos con dato de corte |
| Equipos Reincidentes | Equipos con 3 o más fallas en el contexto filtrado |
| Duración Mediana (min) | Duración típica (la mediana resiste los eventos que duran meses) |
| MW Afectados | Suma de generación perdida + carga interrumpida |
| Eventos por Mes | Eventos ÷ número de meses, para comparar temporadas de distinto largo |
| Eventos / Fallas Año Anterior | El mismo cálculo para el año anterior (solo con un año elegido) |
| Variación … vs AA y Texto … vs AA | El % de cambio y la frase que se ve en las tarjetas |

Todo el reporte se genera con código (`uv run python -m src.build_report`), así que se puede reproducir.

---

## 5. El dashboard: qué muestra y cómo leerlo

Las dos páginas comparten los **filtros de arriba**: año (botones), tipo de evento, tecnología y causa. Están
sincronizados: lo que elijas en una página sigue elegido en la otra. Además, **un clic en cualquier barra, punto o
celda filtra los demás gráficos** de la página. Otro clic en el mismo elemento, o en un espacio vacío, quita ese
filtro.

### Página 1 — "Visión general": ¿qué está pasando?

| Visual | Qué responde | Cómo leerlo / qué decir |
|---|---|---|
| **4 tarjetas** | Cuántos eventos, cuántas fallas, qué % cortó la luz y cuántos equipos reinciden | Con **un año elegido**, Eventos y Fallas muestran la variación frente al año anterior. Sin año elegido dicen "Elige un año…". Esto es intencional |
| **¿Crecen los eventos? ¿De qué tipo son?** (columnas por mes) | Tendencia y composición | Rojo = situación excepcional (alerta), gris = fallas. El rojo crece y el gris no |
| **¿Por qué ocurren?** (barras) | Causas | Con todos los tipos lidera "sobrecarga / operación" por las situaciones excepcionales. Si eliges solo fallas, lideran falla de equipo y descarga atmosférica |
| **¿En qué parte de la red un evento deja usuarios sin luz?** (columnas) | % con corte según la tensión | 31–69 kV: 83 %; más de 150 kV: alrededor del 25 % |
| **¿Qué equipos concentran los eventos?** (barras) | Ranking de equipos (10 primeros; con empates pueden salir más) | Sin filtros encabeza la S.E. Portillo, casi todo situaciones excepcionales. Con solo fallas aparecen las líneas de Puno |

### Página 2 — "Descubre": ¿dónde se concentran las fallas y qué conviene priorizar?

| Visual | Qué responde | Cómo leerlo / qué decir |
|---|---|---|
| **¿Qué equipos fallan seguido y además cortan suministro?** (dispersión) | Equipos críticos | Cada punto es un equipo con 3 o más fallas. Hacia la derecha, más fallas; hacia arriba, más % de corte; tamaño = MW; color = tecnología. **Arriba a la derecha están los críticos**: las 4 líneas de Puno |
| **¿Qué combinación de causa y tensión es crítica?** (matriz) | Causa × tensión | Celda más oscura = más fallas. La más oscura es **descarga atmosférica en 31–69 kV (370 fallas)** |
| **¿Qué empresas acumulan más fallas?** (tabla) | Responsables | Hay que leerla con cuidado: las empresas grandes tienen más equipos (ver sección 8). Un clic en una empresa filtra todo |
| **¿En qué meses falla más el sistema?** (columnas) | Estacionalidad | Promedio de fallas por mes. Violeta = lluvias: febrero 172, julio 89 |
| **¿A qué hora empiezan las fallas?** (columnas) | Hora del día | Con Causa = descarga atmosférica se ve el bloque de **12 a 19 h** (67 %), con pico a las 15 h |
| **¿Dónde se registran las situaciones excepcionales?** (barras al 100 %) | Tipo de evento por tecnología | El rojo solo aparece en subestaciones y líneas (725 y 820). En centrales casi todo son fallas |

**Ojo en la demo.** La página "Descubre" trabaja sobre fallas. Si en *Tipo de evento* quedó elegido "Situación
excepcional", varios visuales quedarán casi vacíos. Antes de cambiar de página, deja ese filtro vacío o elige
Desconexión/Recierre.

### 5.1 Guion de demo sugerido (unos 4 minutos)

1. **Página 1 sin filtros:** "Son 6 494 eventos en tres años, unos 6 por día."
2. **Clic en el botón 2025:** las tarjetas dicen *Eventos +23,8 %* pero *Fallas +9,3 %*. "¿Por qué los eventos
   crecen más que las fallas?"
3. **Gráfico de tendencia:** "Lo que crece es el rojo: las situaciones excepcionales pasan de 234 a 805."
4. **Tipo de evento = Situación excepcional:** en el ranking aparecen S.E. Portillo, L-2051 y L-1122. "Tres
   instalaciones concentran el 79 %."
5. **Cambia Tipo a Desconexión + Recierre y quita el año:** en causas aparece la descarga atmosférica, y en
   tensión, que el 83 % de los eventos en 31–69 kV corta la luz. "Ya tenemos una pista: rayos y redes
   regionales."
6. **Ve a "Descubre":** en la dispersión, las líneas de Puno arriba a la derecha; en la matriz, la celda más
   oscura es rayo × 31–69 kV.
7. **Causa = descarga atmosférica:** el bloque de la tarde (12–19 h) y los meses de lluvia en violeta.
8. **Clic en ELECTRO PUNO en la tabla:** todo se filtra a esa empresa. "Aquí está la prioridad."

---

## 6. Los hallazgos (el corazón de la presentación)

En cada hallazgo: **dato → por qué pasa → qué implica → límite**.

### H1. El aumento de eventos lo explican las alertas, no las fallas

- Eventos: **1 979 (2023) → 2 017 (2024) → 2 498 (2025)**, **+26,2 %** entre 2023 y 2025.
- Situaciones excepcionales: **234 → 506 → 805 (×3,4)**.
- Fallas: **1 632 → 1 473 → 1 610**, estables.
- Tres instalaciones concentran **1 221 de las 1 545** situaciones excepcionales (79 %): S.E. Portillo (663),
  L-2051 Mantaro–Cotaruse (290) y L-1122 Tingo María–Aucayacu (268).
- **Implica:** un tablero que solo cuente "eventos" haría creer que el sistema empeoró. Hay que separar las
  alertas de las fallas.
- **Límite:** no sabemos si el aumento refleja más congestión real o un cambio en la forma de registrar del COES,
  que redeclara la misma alerta a diario.

### H2. En lluvias hay 35 % más fallas por mes

- Promedio de fallas por mes: **154,1 en lluvias frente a 114,5 en estiaje (+34,6 %)**. Febrero es el máximo
  (172) y julio, el mínimo (89).
- La descarga atmosférica pasa del **11,5 % de las fallas en estiaje al 23,5 % en lluvias**. El **66 %** de las
  fallas por rayo ocurre en lluvias.
- **Por qué:** las tormentas eléctricas en los Andes se concentran de diciembre a abril.
- **Límite:** solo son tres temporadas, y la de dic-2025 está incompleta. Además, "lluvias" se definió por
  calendario. Octubre y noviembre ya son altos, así que en algunas zonas la temporada parece empezar antes.

### H3. Los rayos caen por la tarde

- **El 67,1 %** de las fallas por descarga atmosférica empieza entre **las 12:00 y las 18:59**, con pico a las
  15 h. En las demás causas, esa franja concentra solo el 36,1 %.
- **Por qué:** las tormentas convectivas se forman con el calentamiento del día.
- **Implica:** las cuadrillas de emergencia y el monitoreo deberían reforzarse por la tarde en temporada de
  lluvias.

### H4. A menor tensión, más cortes de suministro

- % de eventos con corte: **31–69 kV: 82,6 %**; ≤ 30 kV: 34 %; 70–150 kV: 63 %; 151–300 kV: 25,8 %;
  > 300 kV: 25,3 %.
- **Por qué:** la red de 220–500 kV es mallada y la de 60 kV suele ser radial (sección 1.2).
- **Límite:** el 44 % de los eventos no dice si hubo corte, y el kV falta en el 32 %. El grupo "≤ 30 kV" tiene
  pocos casos con dato (147), así que su porcentaje es frágil.

### H5. Pocos equipos concentran las fallas, y cuatro líneas de Puno encabezan la lista

- **452 de 1 000 equipos** con fallas son reincidentes (3 o más fallas) y suman el **85 %** de las fallas
  (4 001 de 4 715).
- Las cuatro primeras son líneas de **60 kV de Puno**: L-6007 Puno–Tucari (66), L-6024 Azángaro–Putina (62),
  L-6021 Azángaro–Antauta (56) y L-6027 Puno–Pomata–Ilave (49). Pertenecen a Electro Puno y Aruntani y suman
  **233 fallas**.
- En esas líneas, el **60 %** de las fallas se debe a rayos, el **64 %** ocurre en lluvias y el **99 %** de las
  que tienen dato cortó suministro.
- **Implica:** es el caso que junta todo: rayos, más una red radial de 60 kV, más reincidencia. Es el primer
  candidato para invertir en pararrayos, cable de guarda o una línea de respaldo.
- **Límite:** si un equipo cambia de nombre en los registros, cuenta como dos.

### H6. Las desconexiones eólicas duran mucho más

- Duración mediana de las desconexiones: **línea 16 min**, S.E. 1,2 h, C.T. 1,3 h, C.H. 1,5 h, C.S. 2,2 h y
  **C.E. 18,4 h**.
- **Por qué:** en los parques eólicos, el circuito que falla queda "indisponible para inspección" hasta que lo
  revisan. Las líneas, en cambio, se reconectan en minutos.
- **Límite:** solo hay 66 desconexiones eólicas y 13 solares. Este hallazgo está en el notebook y no en el
  dashboard.

### H7. Los generadores fallan por el equipo; las líneas, por el entorno

- En generación, la **falla de equipo** explica el **43 %** de las fallas, y rayos más causas ambientales solo el
  5 %.
- En líneas, **rayos (35 %) y causas ambientales (17 %)** suman el **52 %**, y la falla de equipo es apenas el
  5,5 %.
- **Implica:** en las centrales conviene mejorar el mantenimiento; en las líneas, el apantallamiento, los
  pararrayos y la limpieza de la franja de servidumbre.

### 6.1 Recomendación final (para cerrar)

1. **Separar alertas de fallas** al medir el desempeño del sistema (H1).
2. **Priorizar las líneas regionales reincidentes con rayos**, empezando por las 4 de Puno (H2, H4 y H5).
3. **Programar la prevención antes de diciembre** y reforzar la atención por la tarde en lluvias (H2 y H3).
4. **Pedir al COES más estructura en sus datos**: causa, corte y MW como campos y no solo en el texto, porque
   hoy el 44 % no dice si hubo corte (limitación general).

---

## 7. Preguntas de negocio y dónde se responden

| # | Pregunta | Dónde |
|---|---|---|
| 1 | ¿Está empeorando el sistema? | P1: tarjetas con año + tendencia (H1) |
| 2 | ¿Qué tipo de evento explica el crecimiento? | P1: tendencia; P2: barras al 100 % |
| 3 | ¿Por qué ocurren los eventos y las fallas? | P1: causas; P2: matriz |
| 4 | ¿Cuándo falla más el sistema (mes y hora)? | P2: meses y horas (H2 y H3) |
| 5 | ¿Qué parte de la red deja más usuarios sin luz? | P1: % con corte por tensión (H4) |
| 6 | ¿El problema está generalizado o concentrado? | P1: ranking; P2: dispersión (H5) |
| 7 | ¿Qué equipos y empresas son críticos? | P2: dispersión y tabla de empresas |
| 8 | ¿Qué combinación (causa × tensión × lugar) es más crítica? | P2: matriz + clic en la dispersión |
| 9 | ¿Dónde conviene priorizar la inversión? | P2 completa → recomendación 6.1 |

---

## 8. Preguntas probables del jurado y cómo responderlas

**¿Por qué no usaron una base de datos oficial en vez de extraer la web?**
El portal no ofrece descarga masiva con detalle. Su Excel exportado no trae el identificador ni el texto
detallado, y además viene con tildes corruptas. Por eso combinamos la consulta mes a mes con el Excel, de donde
sacamos la "familia". Fue una extracción respetuosa: 1 consulta por segundo, caché y nada de evadir protecciones.

**¿Qué tan confiables son las causas si salen de reglas de texto?**
Las reglas tienen pruebas automáticas y revisamos muestras al azar. La cobertura está documentada: el 6,5 % queda
sin clasificar. Los textos del COES siguen una plantilla bastante fija ("desconectó X por Y, debido a Z, según lo
informado por…"), lo que ayuda. Aun así es una aproximación, no una etiqueta oficial.

**¿Por qué el % con corte excluye los eventos sin dato?**
Porque "no dice" no equivale a "no hubo corte". Contarlos como "no" bajaría el porcentaje de forma artificial.
Lo explicitamos en la tarjeta y en el gráfico.

**¿Por qué separaron las situaciones excepcionales?**
Porque no son fallas: son declaraciones de operación al límite que se renuevan casi a diario. Solo la S.E.
Portillo tiene 663. Mezclarlas distorsiona el ranking de equipos y la tendencia.

**¿La empresa con más fallas es la peor?**
No necesariamente. Statkraft (445) y Red de Energía del Perú (423) encabezan la tabla porque operan muchos
equipos. Para comparar empresas haría falta normalizar por número de equipos o por kilómetros de línea, y esos
datos no están en el portal. Por eso priorizamos por equipo y no por empresa.

**¿Por qué la matriz muestra poca "falla de equipo" si es la causa más común?**
Porque la mayoría de las fallas de equipo ocurre en centrales, cuyo texto no menciona la tensión (902 sin kV).
La matriz excluye "sin dato" en tensión. Esas fallas sí se ven en el gráfico de causas de la página 1.

**¿El crecimiento de 2025 es real o es un cambio de registro?**
No lo podemos distinguir con estos datos. Lo dejamos como limitación (H1). Lo comprobado es que las fallas no
crecieron igual.

**¿Por qué tres años?**
Es el periodo que pidió el proyecto. Alcanza para ver tres temporadas de lluvias, pero no para hablar de
tendencias de largo plazo ni de fenómenos como El Niño.

**¿Qué es un MW, y por qué no lo destacan?**
Es potencia. El 43 % de los eventos no trae el dato en el texto, así que lo usamos como tamaño de los puntos de
la dispersión y no como KPI principal. El mayor evento fue la desconexión de la barra de 220 kV de la S.E. Campo
Armiño (26-ene-2025), con unos 2 932 MW afectados.

**¿Cómo se reproduce el proyecto?**
Todo está en código y las rutas son relativas. Para reproducirlo: `uv sync`, luego `uv run python -m src.extract`
(descarga; usa caché), `src.clean` (limpieza y columnas derivadas), `src.metrics` (cifras de referencia),
`src.build_notebook` (análisis), `src.set_ruta_datos` (apunta Power BI a la carpeta de datos) y `src.build_report`
(genera el reporte). Después se abre `powerbi/EventosCOES.pbip` en Power BI Desktop.

**¿Qué harían con más tiempo?**
Cruzar con datos de rayos o lluvia reales (SENAMHI) en lugar del calendario; normalizar por kilómetros de línea;
usar un modelo de lenguaje o un clasificador supervisado para las causas; agregar el número de usuarios afectados
(los datos de OSINERGMIN sobre interrupciones).

---

## 9. Cifras para memorizar

| Dato | Valor |
|---|---|
| Eventos 2023–2025 | **6 494** (unos 6 por día) |
| Fallas (desconexión + recierre) | **4 715** (73 %) |
| Situaciones excepcionales | **1 545** (24 %) |
| Eventos por año | 1 979 / 2 017 / 2 498 |
| Fallas por año | 1 632 / 1 473 / 1 610 |
| Excepcionales por año | 234 / 506 / 805 (×3,4) |
| 2025 frente a 2024 | Eventos +23,8 %, fallas +9,3 % |
| % con corte global | **40,7 %** (sobre 3 621 con dato) |
| % con corte en 31–69 kV | **82,6 %** |
| Fallas/mes en lluvias frente a estiaje | 154 frente a 114 (**+35 %**) |
| Rayos entre 12 y 19 h | **67 %** |
| Equipos reincidentes | **452 de 1 000**, suman el **85 %** de las fallas |
| 4 líneas de Puno | **233 fallas**; 60 % por rayos; 99 % con corte |
| Duración mediana | 85 min (línea 16 min; eólica 18,4 h) |
| Empresas / equipos distintos | 147 / 1 102 |

---

## 10. Reparto sugerido para 5 presentadores

Ajusten los tiempos al formato de la exposición.

| # | Bloque | Contenido | Secciones de esta guía |
|---|---|---|---|
| 1 | **Contexto** | Cómo llega la electricidad, el SEIN, el COES, qué es un evento relevante | 0, 1, 2 |
| 2 | **Datos y método** | Extracción ética, del texto a columnas, decisiones y calidad | 3, 4 |
| 3 | **Visión general (demo)** | Página 1, pasos 1–5 del guion. Hallazgo H1 | 5, 5.1, H1 |
| 4 | **Descubre (demo)** | Página 2, pasos 6–8. Hallazgos H2–H5 | 5, H2–H5 |
| 5 | **Cierre** | H6–H7, recomendaciones, limitaciones; conduce la ronda de preguntas | H6, H7, 6.1, 8 |

**Todos** deberían dominar el glosario (sección 2), las cifras (sección 9) y las preguntas del jurado (sección
8).

---

## 11. Limitaciones generales (decirlas antes de que las pregunten)

- Las clasificaciones salen de **texto libre** con reglas: son aproximadas.
- **Faltan datos** en lo que más importa: el 44 % no dice si hubo corte, el 32 % no tiene kV y el 43 % no tiene MW.
- **No hay número de usuarios afectados** ni la duración del corte para el usuario. La duración es la del evento
  en el registro.
- **Lluvias por calendario**, no por precipitación medida.
- El **identificador de equipo** depende de cómo el COES escribe los nombres.
- **Tres años** no bastan para hablar de tendencias estructurales.

---

## 12. Dónde está cada cosa en el repositorio

| Qué | Dónde |
|---|---|
| Hallazgos con gráficos | `findings.md`, `findings/img/` |
| Análisis completo con código | `notebooks/eda.ipynb` |
| Cifras para validar el dashboard | `findings/metricas_referencia.csv` |
| Cómo se extrajo | `docs/extraccion.md`, `docs/calidad_extraccion.md` |
| Calidad de las columnas derivadas | `docs/calidad_features.md` |
| Diseño del dashboard | `docs/report-spec.md` |
| Dashboard | `powerbi/EventosCOES.pbip` (abrir en Power BI Desktop) |

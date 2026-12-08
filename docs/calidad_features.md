# Calidad de las columnas derivadas (Fase 2)

Generado por `src/report_features.py` sobre `data/processed/eventos.parquet` (6,494 eventos con inicio en 2023-2025).

## Sin clasificar por campo

| campo | sin clasificar | % | qué es |
|---|---|---|---|
| tipo_evento | 234 | 3.6 | 'otro' = energizaciones, importación/exportación, reducción de generación, mala calidad de tensión, etc. |
| tecnologia | 5 | 0.1 | ubicaciones sin prefijo reconocible y familia no asignable |
| causa | 424 | 6.5 | 'otra' + nulo (15 eventos sin detalle en el portal) |
| hubo_corte | 2873 | 44.2 | el texto no menciona si hubo o no interrupción (típico de situaciones excepcionales y salidas de generadores) |
| kv | 2070 | 31.9 | texto sin tensión: sobre todo generadores (C.H./C.T.) cuyo detalle no da kV |
| mw_afectados | 2774 | 42.7 | el texto no da MW (líneas sin carga interrumpida, situaciones excepcionales, recierres) |

### % sin clasificar según tipo de evento

| tipo_evento | causa | hubo_corte | kv | mw_afectados |
|---|---|---|---|---|
| desconexión | 3.3 | 24.1 | 43.2 | 16.9 |
| otro | 75.2 | 84.6 | 22.6 | 81.6 |
| recierre | 0.2 | 23.0 | 0.0 | 72.4 |
| situación excepcional | 6.8 | 100.0 | 10.7 | 99.9 |

## Distribuciones

### tipo_evento

| tipo_evento | eventos |
|---|---|
| desconexión | 4280 |
| situación excepcional | 1545 |
| recierre | 435 |
| otro | 234 |

### tecnologia

| tecnologia | eventos |
|---|---|
| línea | 3141 |
| C.H. | 1523 |
| S.E. | 1310 |
| C.T. | 431 |
| C.E. | 69 |
| C.S. | 15 |
| otro | 5 |

### causa

| causa | eventos |
|---|---|
| sobrecarga / operación | 1503 |
| falla de equipo | 1153 |
| descarga atmosférica | 824 |
| no especificada | 666 |
| protección | 631 |
| en investigación | 518 |
| ambiental | 452 |
| otra | 409 |
| falla externa | 184 |
| mantenimiento | 139 |
|  | 15 |

### hubo_corte

| hubo_corte | eventos |
|---|---|
|  | 2873 |
| False | 2148 |
| True | 1473 |

### temporada

| temporada | eventos |
|---|---|
| Estiaje | 3430 |
| Lluvias | 3064 |

### numéricas

| columna | nulos | count | mean | std | min | 25% | 50% | 75% | max |
|---|---|---|---|---|---|---|---|---|---|
| duracion_min | 0 | 6494.0 | 374.05 | 1005.28 | 0.0 | 12.21 | 85.0 | 418.0 | 44640.0 |
| kv | 2070 | 4424.0 | 137.27 | 110.97 | 2.1 | 60.0 | 138.0 | 220.0 | 500.0 |
| mw_generacion | 4096 | 2398.0 | 30.08 | 65.02 | 0.0 | 4.0 | 10.5 | 30.0 | 1471.77 |
| mw_carga_interrumpida | 4848 | 1646.0 | 20.68 | 66.27 | 0.01 | 3.0 | 7.4 | 18.15 | 1582.22 |
| mw_afectados | 2774 | 3720.0 | 28.54 | 87.4 | 0.0 | 3.63 | 10.0 | 26.0 | 2931.73 |

## 20 casos al azar sin clasificar

| campo_sin_clasificar | id | ubicacion | descripcion | detalle | tipo_evento | causa | hubo_corte |
|---|---|---|---|---|---|---|---|
| causa | 315944 | L. ZORRITOS - MACHALA | IMPORTACIÓN DE ENERGÍA ELÉCTRICA DESDE EL SISTEMA ECUATORIANO | Se transfirió la SE. Zorritos con una carga de 43 MW al sistema eléctrico ecuatoriano mediante el cierre del interruptor de la línea L-2280 (Zorritos - Machala) y la apertura de la línea L-2249 en la SE. Zorritos 220 kV.… | otro | otra |  |
| causa | 319577 | C.H. RUCUY | DESCONEXIÓN DEL GRUPO G2 DE LA C.H. RUCUY | Desconectó el grupo G2 de la C.H. Rucuy cuando generaba 10 MW, por perdida de flujo de aceite en la línea L1 del sistema de lubricación del cojinete posterior del generador, debido al incremento de temperatura del aceite por falta de agua en el intercambiador … | desconexión | otra | False |
| causa | 316627 | L. ZORRITOS - MACHALA | CONTINÚA LA EXPORTACIÓN DE ENERGÍA ELÉCTRICA HACIA ECUADOR | A las 23:11 h del 15/11/2023, finalizó la exportación de energía al sistema ecuatoriano.… | otro | otra |  |
| causa | 321741 | L. SAN JOSE - SUNNY | PRIMERA ENERGIZACIÓN DE LA LÍNEA L-2070 (SAN JOSE - SUNNY) DE 220 KV | Se realizó la primera energización de la línea L-2070 (San José - Sunny) de 220 kV en vacío, desde la S.E. San José. No se reportó consecuencias en el SEIN.… | otro | otra |  |
| causa | 322749 | C.H. LAS PIZARRAS | DESCONEXIÓN DE LA C.H. LAS PIZARRAS | Desconectó la C.H. Las Pizarras con 12.85 MW durante la carga de archivos de configuración en el sistema de comunicación de la central, según lo informado por EMPRESA ELÉCTRICA RÍO DOBLE, titular de los equipos. No hubo interrupción de suministros. A las 16:52… | desconexión | otra | False |
| causa | 315523 | L. MANTARO - COTARUSE | DECLARACIÓN DE SITUACION EXCEPCIONAL EN EL ENLACE CENTRO - SUR DEL SEIN | Se declaró situación excepcional en el enlace Centro - Sur del SEIN (líneas L-2051, L-2052, L-5033 y L-5034) y subestaciones asociadas a sus enlaces principales y secundarios.… | situación excepcional | otra |  |
| causa | 315846 | L. MANTARO - COTARUSE | DECLARACIÓN DE SITUACION EXCEPCIONAL EN EL ENLACE CENTRO - SUR DEL SEIN | Se declaró situación excepcional en el enlace Centro - Sur del SEIN (líneas L-2051, L-2052, L-5033 y L-5034) y subestaciones asociadas a sus enlaces principales y secundarios. A las 20:00 h finalizó la situación excepcional.… | situación excepcional | otra |  |
| causa | 315866 | L. ZORRITOS - MACHALA | IMPORTACIÓN DE ENERGÍA ELÉCTRICA DESDE EL SISTEMA ECUATORIANO | Se transfirió la SE. Zorritos al sistema eléctrico ecuatoriano mediante el cierre del interruptor de la línea L-2280 (Zorritos - Machala) de 220 kV en la S.E. Zorritos y la apertura de la línea L-2249 en la SE. Zorritos. A las 17:00 h, finalizó la importación.… | otro | otra |  |
| hubo_corte | 316745 | L. ZORRITOS - MACHALA | CONTINÚA LA EXPORTACIÓN DE ENERGÍA ELÉCTRICA HACIA ECUADOR | Continua la exportación de energía haca Ecuador. A las 23:44 h, se retornó la carga de la S.E. Machala al sistema eléctrico de Ecuador.… | otro | otra |  |
| hubo_corte | 320925 | L. TINGO MARÍA - AUCAYACU | DECLARACIÓN DE SITUACIÓN EXCEPCIONAL EN LAS LÍNEAS L-1122 (TINGO MARÍA - AUCAYACU) Y L-1124 (TOCACHE - AUCAYACU) DE 138 kV | Se declaró situación excepcional en las líneas L-1122 (Tingo María - Aucayacu) y L-1124 (Tocache - Aucayacu) de 138 kV a fin de abastecer de suministro eléctrico a las subestaciones de Aucayacu, Tocache, Juanjui, Bellavista y Tarapoto. A las 21:42 h culminó la… | situación excepcional | sobrecarga / operación |  |
| hubo_corte | 318748 | S.E. PORTILLO | DECLARACIÓN DE SITUACIÓN EXCEPCIONAL EN LA S.E. PORTILLO DE 60 kV | Se declara situación excepcional en la S.E. Portillo por apertura del interruptor del acoplamiento de barras de 60 kV, debido a sobrecarga en la línea L-6578 (Portillo - Santa Clara) de 60 kV, quedando las líneas L-6011 y L-6578 conectadas a la Barra B y el re… | situación excepcional | sobrecarga / operación |  |
| hubo_corte | 320142 | S.E. PORTILLO | DECLARACIÓN DE SITUACIÓN EXCEPCIONAL EN LA S.E. PORTILLO DE 60 kV | Se declaró situación excepcional en la S.E. Portillo por apertura del interruptor del acoplamiento de barras de 60 kV, debido a sobrecarga en la línea L-6578 (Portillo - Santa Clara) de 60 kV, quedando las líneas L-6011 y L-6578 conectadas a la Barra B y el re… | situación excepcional | sobrecarga / operación |  |
| hubo_corte | 317659 | C.H. HUANCHOR | DESCONEXIÓN DEL GRUPO G1 DE LA C.H. HUANCHOR | Desconectó el grupo G1 de la C.H. Huanchor con 9.291 MW por operación de la protección del regulador de tensión, debido a la desconexión de las líneas L-6503 (Malpaso - Oroya) y L-6504 (Oroya Nueva - Malpaso) de titularidad de Statkraft, según lo informado por… | desconexión | protección |  |
| hubo_corte | 318060 | S.E. PUCALLPA ISA | DESCONEXIÓN DEL SVC DE LA SE PUCALLPA | Desconectó el SVC de la SE. Pucallpa por actuación de su protección de secuencia negativa (46), debido a desbalance de corriente originado durante la energización del transformador de la unidad G2 de la C.T Aguaytía, según lo informado por ISA PERÚ, titular de… | desconexión | protección |  |
| tipo_evento | 316680 | L. ZORRITOS - MACHALA | EXPORTACIÓN DE ENERGÍA ELÉCTRICA HACIA ECUADOR | Se transfirió una carga de 22 MW de la S.E. Machala al sistema eléctrico peruano mediante el cierre del interruptor de la línea L-2280 (Zorritos - Machala) de 220 kV en la S.E. Machala y la apertura del interruptor de acoplamiento de barras de 230 kV de la S.E… | otro | sobrecarga / operación |  |
| tipo_evento | 321690 | S.E. MIGUEL GRAU | PRIMERA ENERGIZACIÓN DEL SVC DE LA S.E. MIGUEL GRAU | Se energizó el SVC de la S.E. Miguel Grau mediante el cierre del interruptor INT-5509 en el lado de 500 kV con mando sincronizado, no se reportó consecuencias en el SEIN. A las 16:22 h, se realizó la segunda energización del SVC por pruebas, como consecuencia … | otro | otra |  |
| tipo_evento | 321204 | S.E. MIGUEL GRAU | PRIMERA ENERGIZACIÓN DEL AUTOTRANSFORMADOR ATR-01 500/220 kV DE LA S.E. MIGUEL GRAU | Se energizó por primera vez el autotransformador ATR-01 500/220 kV de 750 MVA de la S.E. Miguel Grau, propiedad de Concesionaria Línea de Transmisión La Niña. El autotransformador quedó energizado en vacío desde 500 kV.… | otro | otra |  |
| tipo_evento | 315157 | S.E. RUBÍ | PRIMERA ENERGIZACIÓN DEL TRANSFORMADOR T3 EN LA S.E. RUBÍ | Se energizó por primera vez el transformador T3 220/33 kV en la S.E. Rubí por pruebas. No se reportó consecuencias en el SEIN.… | otro | otra |  |
| tecnologia | 316844 | AREA CENTRO | RECHAZO MANUAL DE CARGA A USUARIOS LIBRES POR DÉFICIT DE GENERACIÓN | Se coordinó el rechazo manual de carga con el usuario libre Aceros Arequipa hasta su carga lineal por falta de margen de RSF y déficit de generación, con aproximadamente 120 MW. A las 19:53 h, se coordinó rechazo manual de 40 MW de carga con el usuario libre S… | desconexión | sobrecarga / operación |  |
| tecnologia | 321334 | _T SIST.INTERCONECTADO | SE PRODUJO UN SISMO DE MAGNITUD DE 6.1 A 30 KM DE LA PROVINCIA CONSTITUCIONAL DEL CALLAO. | Se produjo un sismo de magnitud de 6.1 a 30 km de la Provincia del Callao. Como consecuencia desconectó el transformador TRA2 de 220/10 kV - 50 MVA en la SE Pachacútec interrumpiendo un total de 11.8 MW, el Transformador T1 de la S.E. Chavarría 220/60 kV - 120… | otro | ambiental | True |

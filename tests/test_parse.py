"""Tests de src/parse.py sobre 20 eventos reales del COES (textos en tests/fixtures/ejemplos_reales.json).

Los valores esperados se verificaron leyendo cada texto a mano. Uso: uv run pytest
"""
import json
from pathlib import Path

import pytest

from src import parse

FIX = {e["id"]: e for e in json.loads(
    (Path(__file__).parent / "fixtures" / "ejemplos_reales.json").read_text(encoding="utf-8"))}

N = None
# id: (kv, mw_generacion, mw_carga_interrumpida, tipo_evento, tecnologia, hubo_corte, causa)
ESPERADO = {
    # línea 60 kV, protección 87L, causa en investigación, "No hubo interrupción"
    319974: (60, N, N, "desconexión", "línea", False, "en investigación"),
    # S.E. Poroma: pérdida de aislamiento; 1525.22 MW + 57 MW (ERACMF) de carga; "aprox. 1500 MW" es repetición;
    # centrales con un total de 1169,14 MW
    321780: (500, 1169.14, 1582.22, "desconexión", "S.E.", True, "falla de equipo"),
    # Campo Armiño: CC.HH. 598.35 + 201.09 + 572.20 + 59.60 + 40.53 = 1471.77 (el texto lo resume igual);
    # carga 1394.74 + 15.0 + 17.0 + 33.218
    320067: (220, 1471.77, 1459.958, "desconexión", "S.E.", True, "falla de equipo"),
    # TG1 179.7 + TG2 195.9 de generación; ERACMF "interrumpiendo un total de 120.23 MW"
    316277: (220, 375.6, 120.23, "desconexión", "línea", True, "falla de equipo"),
    317060: (138, N, N, "recierre", "línea", False, "descarga atmosférica"),
    319756: (138, N, N, "situación excepcional", "línea", N, "sobrecarga / operación"),
    # primera energización por pruebas: no habla de interrupción
    318699: (220, N, N, "otro", "línea", N, "otra"),
    # "quema de caña"
    320924: (220, N, N, "recierre", "línea", N, "ambiental"),
    # "baja presión de aire"; sin kV en el texto
    319622: (N, N, N, "desconexión", "C.T.", False, "falla de equipo"),
    # Southern 2.34 MW + Quellaveco 124 MW (rechazo de carga); trabajos de mantenimiento
    315145: (500, N, 126.34, "desconexión", "línea", True, "mantenimiento"),
    # "C.T. Callao con 1.2 MW"; kV de la red de distribución (10 kV), único en el texto
    322700: (10, 1.2, N, "desconexión", "C.T.", N, "falla externa"),
    # "causa no informada"; "se interrumpió el suministro de la S.E. Tucari con 0.3 MW"
    320667: (60, N, 0.3, "desconexión", "línea", True, "no especificada"),
    # "por actuación de su sistema de protección ... No se presentó interrupción"
    322661: (50, N, N, "desconexión", "línea", False, "protección"),
    322731: (60, N, N, "situación excepcional", "S.E.", N, "sobrecarga / operación"),
    # "falso contacto en las borneras"
    318655: (N, N, N, "desconexión", "C.H.", N, "falla de equipo"),
    # "falla ... en el cable de media tensión" (el mantenimiento correctivo es consecuencia, no causa)
    315006: (N, 1.58, N, "desconexión", "C.E.", N, "falla de equipo"),
    # transformadores 220/33 kV; "la CS San Martín desconectó con un total de 77.97 MW"
    320996: (220, 77.97, N, "desconexión", "C.S.", False, "protección"),
    # TG41 68.84 + TV42 31 MW; "falla en el sensor de gas"
    316225: (N, 99.84, N, "desconexión", "C.T.", False, "falla de equipo"),
    # detalle vacío en el portal: kV de la descripción (60/33/10 -> 60), causa nula
    319311: (60, N, N, "desconexión", "S.E.", N, N),
    # importación: "se transfirió la SE Zorritos con 45 MW" NO es carga interrumpida
    315197: (220, N, N, "otro", "línea", N, "otra"),
}


def test_hay_20_ejemplos():
    assert len(ESPERADO) == 20 and set(ESPERADO) == set(FIX)


@pytest.mark.parametrize("ev_id", ESPERADO)
def test_parsers(ev_id):
    e = FIX[ev_id]
    kv, gen, carga, tipo, tec, corte, causa = ESPERADO[ev_id]
    mw = parse.parse_mw(e["detalle"])
    assert parse.parse_kv(e["descripcion"], e["detalle"]) == kv
    assert mw["mw_generacion"] == pytest.approx(gen) if gen is not None else mw["mw_generacion"] is None
    assert (mw["mw_carga_interrumpida"] == pytest.approx(carga) if carga is not None
            else mw["mw_carga_interrumpida"] is None)
    total = None if gen is None and carga is None else (gen or 0) + (carga or 0)
    assert mw["mw_afectados"] == pytest.approx(total) if total is not None else mw["mw_afectados"] is None
    assert parse.parse_tipo_evento(e["descripcion"]) == tipo
    assert parse.parse_tecnologia(e["ubicacion"], e["familia"]) == tec
    assert parse.parse_hubo_corte(e["detalle"]) is corte
    assert parse.parse_causa(e["detalle"], e["descripcion"]) == causa


@pytest.mark.parametrize("texto,esperado", [
    ("DE 220 KV", 220), ("60KV", 60), ("transformador 220/60/10 kV", 220), ("S.E. San José de 22.9 kV", 22.9),
    ("sin tensión", None),
])
def test_kv(texto, esperado):
    assert parse.parse_kv(texto) == esperado


def test_mw_generaba():
    # ejemplo del enunciado
    t = ("Desconectó el grupo G2 de la C.H. Ángel II cuando generaba 10 MW por actuación de su sistema de "
         "protección. No hubo interrupción de suministros.")
    assert parse.parse_mw(t) == {"mw_generacion": 10.0, "mw_carga_interrumpida": None, "mw_afectados": 10.0}
    assert parse.parse_hubo_corte(t) is False
    assert parse.parse_causa(t) == "protección"


def test_mw_lista_con_coma_decimal():
    t = "Como consecuencia, Southern y Marcobre redujeron su carga en 18,40 MW y 22 MW, respectivamente."
    assert parse.parse_mw(t)["mw_carga_interrumpida"] == pytest.approx(40.4)


def test_oraciones_no_corta_siglas_ni_decimales():
    t = parse.norm("Se interrumpió el suministro de las SS.EE. Jahuay y S.E.E. Marcona con 0.081 MW. A las 10 h, se conectó.")
    assert len(parse.oraciones(t)) == 2


@pytest.mark.parametrize("ubic,equipo,esperado", [
    ("S.E.  PORTILLO", "SS.EE.", "S.E. PORTILLO | SS. EE."),
    ("S.E. PORTILLO", "SS.EE.", "S.E. PORTILLO | SS. EE."),
    ("L.  TINGO MARÍA - AUCAYACU", "L-1122", "L. TINGO MARIA-AUCAYACU | L-1122"),
    ("C.H. ÁNGEL I", "G2", "C.H. ANGEL I | G2"),
])
def test_equipo_id(ubic, equipo, esperado):
    assert parse.equipo_id(ubic, equipo) == esperado

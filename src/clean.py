"""Fase 2 — limpieza y features. Lee data/raw/*.parquet y escribe data/processed/eventos.parquet y eventos.csv.

Uso: uv run python -m src.clean
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import parse

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
PERIODO = (pd.Timestamp("2023-01-01"), pd.Timestamp("2026-01-01"))
FMT = "%d/%m/%Y %H:%M:%S"

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre",
         "Octubre", "Noviembre", "Diciembre"]
FAMILIA_NOMBRE = {
    "LINEA": "Línea de transmisión", "GH": "Generador hidroeléctrico", "CH": "Central hidroeléctrica",
    "GT": "Generador termoeléctrico", "CT": "Central termoeléctrica", "GE": "Generador eólico",
    "CE": "Central eólica", "GS": "Generador solar", "CS": "Central solar", "SSEE": "Subestación",
    "BARRA": "Barra", "TRAFO": "Transformador 2D", "TRAFO3D": "Transformador 3D", "TRAFO4D": "Transformador 4D",
    "TRAFO ZZ": "Transformador zig-zag", "SVC": "SVC", "CAPSERIE": "Banco de condensadores serie",
    "BANCO": "Banco de condensadores", "REACTOR": "Reactor", "CELDA": "Celda", "INT": "Interruptor",
    "STAT": "STATCOM", "ACOP": "Acoplamiento", "CLIENTE": "Cliente", "CARGA": "Carga", "SUMIN": "Suministro",
    "CAL": "Caldero", "MS": "Motor síncrono", "ESTACIÓN": "Estación hidrológica",
}
# Si una empresa figura en varios tipos, se elige el más específico.
PRIORIDAD_TIPO = ["TRANSMISION", "GENERACION", "DISTRIBUCION", "USUARIO LIBRE", "FALTA DEFINIR"]


def tipo_empresa(emp: pd.DataFrame) -> pd.DataFrame:
    emp = emp.assign(_p=emp["tipo_empresa"].map(PRIORIDAD_TIPO.index))
    return (emp.sort_values("_p").drop_duplicates("empresa")[["empresa", "id_empresa", "tipo_empresa"]])


def build() -> pd.DataFrame:
    ev = pd.read_parquet(RAW / "eventos_raw.parquet")
    det = pd.read_parquet(RAW / "detalles_raw.parquet")
    emp = pd.read_parquet(RAW / "empresas_raw.parquet")

    df = ev.merge(det[["id", "detalle"]], on="id", how="left", validate="1:1")
    df["inicio"] = pd.to_datetime(df["inicio_txt"], format=FMT)
    df["final"] = pd.to_datetime(df["final_txt"], format=FMT)
    df = df[df["inicio"].between(*PERIODO, inclusive="left")].copy()

    df = df.merge(tipo_empresa(emp), on="empresa", how="left", validate="m:1")
    df["tipo_empresa"] = df["tipo_empresa"].fillna("FALTA DEFINIR")
    df["detalle"] = df["detalle"].fillna("").str.strip()

    # --- duración ---
    df["duracion_min"] = ((df["final"] - df["inicio"]).dt.total_seconds() / 60).round(2)
    df["evento_largo"] = df["duracion_min"] > 24 * 60

    # --- texto ---
    df["kv"] = [parse.parse_kv(a, b) for a, b in zip(df["descripcion"], df["detalle"])]
    mw = pd.DataFrame([parse.parse_mw(t) for t in df["detalle"]], index=df.index)
    df = df.join(mw)
    df["tipo_evento"] = df["descripcion"].map(parse.parse_tipo_evento)
    df["tecnologia"] = [parse.parse_tecnologia(u, f) for u, f in zip(df["ubicacion"], df["familia"])]
    df["hubo_corte"] = df["detalle"].map(parse.parse_hubo_corte).astype("boolean")
    df["causa"] = [parse.parse_causa(d, s) for d, s in zip(df["detalle"], df["descripcion"])]
    df["familia_nombre"] = df["familia"].map(FAMILIA_NOMBRE).fillna(df["familia"])

    # --- tiempo ---
    df["fecha"] = df["inicio"].dt.normalize()
    df["hora"] = df["inicio"].dt.hour
    df["dia_semana_num"] = df["inicio"].dt.day_of_week + 1  # 1 = lunes
    df["dia_semana"] = df["dia_semana_num"].map(lambda d: DIAS[d - 1])
    df["mes"] = df["inicio"].dt.month
    df["mes_nombre"] = df["mes"].map(lambda m: MESES[m - 1])
    df["anio"] = df["inicio"].dt.year
    df["temporada"] = df["mes"].map(lambda m: "Lluvias" if m in (12, 1, 2, 3, 4) else "Estiaje")

    # --- reincidencias ---
    df["equipo_id"] = [parse.equipo_id(u, e) for u, e in zip(df["ubicacion"], df["equipo"])]

    cols = ["id", "inicio", "final", "fecha", "empresa", "id_empresa", "tipo_empresa", "ubicacion", "equipo",
            "equipo_id", "familia", "familia_nombre", "tecnologia", "tipo_evento", "causa", "hubo_corte",
            "duracion_min", "evento_largo", "kv", "mw_generacion", "mw_carga_interrumpida", "mw_afectados",
            "hora", "dia_semana_num", "dia_semana", "mes", "mes_nombre", "anio", "temporada", "n_tramos",
            "descripcion", "detalle"]
    return df[cols].sort_values("inicio").reset_index(drop=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = build()
    df.to_parquet(OUT / "eventos.parquet", index=False)
    # CSV para Power BI: UTF-8 con BOM (Excel/Power Query detectan la codificación), fechas ISO, punto decimal.
    csv = df.copy()
    for c in ("inicio", "final"):
        csv[c] = csv[c].dt.strftime("%Y-%m-%d %H:%M:%S")
    csv["fecha"] = csv["fecha"].dt.strftime("%Y-%m-%d")
    for c in ("hubo_corte", "evento_largo"):
        csv[c] = csv[c].map({True: "true", False: "false"})
    csv.to_csv(OUT / "eventos.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
    print(f"eventos: {len(df):,} filas, {df.shape[1]} columnas -> {OUT}")


if __name__ == "__main__":
    main()

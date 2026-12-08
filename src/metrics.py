"""Fase 3 — KPIs de referencia calculados en pandas, con la MISMA definición que tendrán las medidas DAX.

Escribe findings/metricas_referencia.csv (kpi, filtro, valor, definicion). Sirve para validar el modelo de
Power BI en la Fase 5: cada fila es una consulta DAX con ese filtro que debe devolver ese valor.

Uso: uv run python -m src.metrics
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TIPOS_FALLA = ("desconexión", "recierre")  # decisión aprobada: reincidencias solo con fallas
UMBRAL_REINCIDENTE = 3

DEF = {
    "N Eventos": "COUNTROWS(fact_eventos)",
    "N Fallas": "N Eventos con tipo_evento en {desconexión, recierre} (KEEPFILTERS)",
    "Eventos por Mes": "N Eventos / nº de meses calendario (Año-Mes) en el contexto",
    "Equipos con Fallas": "nº de equipo_id distintos con al menos una desconexión o recierre",
    "Duración Promedio (min)": "AVERAGE(fact_eventos[duracion_min])",
    "Duración Mediana (min)": "MEDIAN(fact_eventos[duracion_min])",
    "MW Afectados": "SUM(fact_eventos[mw_afectados])",
    "% con Corte": "eventos con hubo_corte = TRUE / eventos con hubo_corte no vacío",
    "Eventos Mes Anterior": "N Eventos del mes calendario anterior (DATEADD -1 MONTH)",
    "Variación %": "(N Eventos - Eventos Mes Anterior) / Eventos Mes Anterior",
    "Eventos Acumulados en el Año": "TOTALYTD(N Eventos, dim_fecha[Fecha])",
    "Equipos Reincidentes": f"nº de equipo_id con >= {UMBRAL_REINCIDENTE} eventos de tipo desconexión o recierre "
                            "en el contexto filtrado",
}


def n_eventos(d: pd.DataFrame) -> float:
    return float(len(d))


def dur_prom(d):
    return float(d["duracion_min"].mean())


def dur_med(d):
    return float(d["duracion_min"].median())


def mw(d):
    return float(d["mw_afectados"].sum())


def pct_corte(d):
    k = d["hubo_corte"].dropna()
    return float(k.astype(bool).mean()) if len(k) else np.nan


def n_fallas(d):
    return float(d["tipo_evento"].isin(TIPOS_FALLA).sum())


def equipos_con_fallas(d):
    return float(d.loc[d["tipo_evento"].isin(TIPOS_FALLA), "equipo_id"].nunique())


def reincidentes(d):
    f = d[d["tipo_evento"].isin(TIPOS_FALLA)]
    v = f["equipo_id"].value_counts()
    return float((v >= UMBRAL_REINCIDENTE).sum())


SIMPLES = {
    "N Eventos": n_eventos, "N Fallas": n_fallas, "Equipos con Fallas": equipos_con_fallas, "Duración Promedio (min)": dur_prom, "Duración Mediana (min)": dur_med,
    "MW Afectados": mw, "% con Corte": pct_corte, "Equipos Reincidentes": reincidentes,
}


def calcular(df: pd.DataFrame) -> pd.DataFrame:
    filas = []

    def add(kpi, filtro, valor):
        filas.append({"kpi": kpi, "filtro": filtro, "valor": None if pd.isna(valor) else round(valor, 6),
                      "definicion": DEF[kpi]})

    contextos = [("(sin filtro)", df)]
    contextos += [(f"anio = {a}", g) for a, g in df.groupby("anio")]
    contextos += [(f"tecnologia = {t}", g) for t, g in df.groupby("tecnologia")]
    contextos += [(f"tipo_evento = {t}", g) for t, g in df.groupby("tipo_evento")]
    contextos += [(f"temporada = {t}", g) for t, g in df.groupby("temporada")]
    meses_cal = pd.period_range("2023-01", "2025-12", freq="M")
    n_meses = {"(sin filtro)": 36}
    n_meses.update({f"anio = {a}": 12 for a in (2023, 2024, 2025)})
    n_meses.update({"temporada = Lluvias": int(sum(p.month in (12, 1, 2, 3, 4) for p in meses_cal)),
                    "temporada = Estiaje": int(sum(p.month not in (12, 1, 2, 3, 4) for p in meses_cal))})
    for filtro, d in contextos:
        for kpi, f in SIMPLES.items():
            add(kpi, filtro, f(d))
        # el denominador son los meses del calendario (dim_fecha), no los meses con eventos
        meses = n_meses.get(filtro, 36)
        add("Eventos por Mes", filtro, len(d) / meses)

    # medidas de inteligencia de tiempo, por mes calendario
    mensual = df.groupby(df["inicio"].dt.to_period("M")).size()
    meses = pd.period_range("2023-01", "2025-12", freq="M")
    mensual = mensual.reindex(meses, fill_value=0)
    for p in meses:
        filtro = f"mes = {p}"
        n = mensual[p]
        ant = mensual.get(p - 1, np.nan) if (p - 1) in mensual.index else np.nan
        ytd = mensual[(mensual.index.year == p.year) & (mensual.index <= p)].sum()
        add("N Eventos", filtro, n)
        add("Eventos Mes Anterior", filtro, ant)
        add("Variación %", filtro, (n - ant) / ant if ant and not pd.isna(ant) else np.nan)
        add("Eventos Acumulados en el Año", filtro, ytd)
    return pd.DataFrame(filas)


def main() -> None:
    df = pd.read_parquet(ROOT / "data" / "processed" / "eventos.parquet")
    out = calcular(df)
    (ROOT / "findings").mkdir(exist_ok=True)
    out.to_csv(ROOT / "findings" / "metricas_referencia.csv", index=False, encoding="utf-8")
    print(out[out["filtro"].isin(["(sin filtro)", "anio = 2025", "mes = 2025-12"])].to_string(index=False))
    print(f"\n{len(out)} filas -> findings/metricas_referencia.csv")


if __name__ == "__main__":
    main()

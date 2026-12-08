"""Fase 2 — reporte de cobertura de las columnas derivadas. Escribe docs/calidad_features.md.

Uso: uv run python -m src.report_features
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

SIN_CLASIFICAR = {
    "tipo_evento": lambda d: d["tipo_evento"].eq("otro"),
    "tecnologia": lambda d: d["tecnologia"].eq("otro"),
    "causa": lambda d: d["causa"].isna() | d["causa"].eq("otra"),
    "hubo_corte": lambda d: d["hubo_corte"].isna(),
    "kv": lambda d: d["kv"].isna(),
    "mw_afectados": lambda d: d["mw_afectados"].isna(),
}
NOTA = {
    "tipo_evento": "'otro' = energizaciones, importación/exportación, reducción de generación, mala calidad de tensión, etc.",
    "tecnologia": "ubicaciones sin prefijo reconocible y familia no asignable",
    "causa": "'otra' + nulo (15 eventos sin detalle en el portal)",
    "hubo_corte": "el texto no menciona si hubo o no interrupción (típico de situaciones excepcionales y salidas de generadores)",
    "kv": "texto sin tensión: sobre todo generadores (C.H./C.T.) cuyo detalle no da kV",
    "mw_afectados": "el texto no da MW (líneas sin carga interrumpida, situaciones excepcionales, recierres)",
}


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        out.append("| " + " | ".join("" if pd.isna(v) else str(v).replace("|", "/") for v in r) + " |")
    return "\n".join(out)


def main() -> None:
    df = pd.read_parquet(ROOT / "data" / "processed" / "eventos.parquet")
    filas = []
    for campo, f in SIN_CLASIFICAR.items():
        m = f(df)
        filas.append({"campo": campo, "sin clasificar": int(m.sum()), "%": round(100 * m.mean(), 1), "qué es": NOTA[campo]})
    cob = pd.DataFrame(filas)
    por_tipo = (pd.DataFrame({c: SIN_CLASIFICAR[c](df) for c in ("causa", "hubo_corte", "kv", "mw_afectados")})
                .groupby(df["tipo_evento"]).mean().mul(100).round(1).reset_index())

    # 20 casos al azar no clasificados, repartidos entre campos (semilla fija: reproducible)
    cuotas = {"causa": 8, "hubo_corte": 6, "tipo_evento": 4, "tecnologia": 2}
    muestras = []
    for campo, n in cuotas.items():
        sub = df[SIN_CLASIFICAR[campo](df)]
        s = sub.sample(min(n, len(sub)), random_state=42).assign(campo_sin_clasificar=campo)
        muestras.append(s)
    casos = pd.concat(muestras)
    casos = casos.assign(detalle=casos["detalle"].str.slice(0, 260) + "…")[
        ["campo_sin_clasificar", "id", "ubicacion", "descripcion", "detalle", "tipo_evento", "causa", "hubo_corte"]]

    dist = {c: df[c].value_counts(dropna=False).rename_axis(c).rename("eventos").reset_index()
            for c in ("tipo_evento", "tecnologia", "causa", "hubo_corte", "temporada")}
    num = df[["duracion_min", "kv", "mw_generacion", "mw_carga_interrumpida", "mw_afectados"]].describe().T.round(2)
    num.insert(0, "nulos", df[num.index].isna().sum().values)

    out = ["# Calidad de las columnas derivadas (Fase 2)", "",
           "Generado por `src/report_features.py` sobre `data/processed/eventos.parquet` "
           f"({len(df):,} eventos con inicio en 2023-2025).", "",
           "## Sin clasificar por campo", "", md(cob), "",
           "### % sin clasificar según tipo de evento", "", md(por_tipo), "",
           "## Distribuciones", ""]
    for c, t in dist.items():
        out += [f"### {c}", "", md(t), ""]
    out += ["### numéricas", "", md(num.reset_index().rename(columns={"index": "columna"})), "",
            "## 20 casos al azar sin clasificar", "", md(casos), ""]
    (ROOT / "docs" / "calidad_features.md").write_text("\n".join(out), encoding="utf-8")
    print(md(cob)); print(); print(md(por_tipo)); print()
    for r in casos.itertuples():
        print(f"[{r.campo_sin_clasificar}] {r.id} | {r.descripcion}\n    {r.detalle}")


if __name__ == "__main__":
    main()

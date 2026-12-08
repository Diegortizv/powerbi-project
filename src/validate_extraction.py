"""Fase 1.7 — validación de la extracción. Genera docs/calidad_extraccion.md y docs/img/eventos_por_mes.png.

Uso: uv run python -m src.validate_extraction
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DOCS = ROOT / "docs"
PERIODO = (pd.Timestamp("2023-01-01"), pd.Timestamp("2026-01-01"))
FMT = "%d/%m/%Y %H:%M:%S"

# Estilo neutro (skill dataviz): una serie, color de la posición 1, grilla tenue, texto en tinta neutra.
SERIE = "#257de0"
TXT1, TXT2, GRID = "#191919", "#666666", "#e6e6e6"


def md_table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=RAW, help="carpeta con eventos_raw/detalles_raw.parquet")
    ap.add_argument("--docs", type=Path, default=DOCS)
    args = ap.parse_args(argv)
    raw, docs = args.raw, args.docs
    img = docs / "img"
    img.mkdir(parents=True, exist_ok=True)
    ev = pd.read_parquet(raw / "eventos_raw.parquet")
    det = pd.read_parquet(raw / "detalles_raw.parquet")
    emp = pd.read_parquet(raw / "empresas_raw.parquet") if (raw / "empresas_raw.parquet").exists() else None

    df = ev.merge(det, on="id", how="left", validate="1:1")
    df["inicio"] = pd.to_datetime(df["inicio_txt"], format=FMT, errors="coerce")
    df["final"] = pd.to_datetime(df["final_txt"], format=FMT, errors="coerce")
    df["inicio_det"] = pd.to_datetime(df["inicio_det_txt"], format=FMT, errors="coerce")
    df["final_det"] = pd.to_datetime(df["final_det_txt"], format=FMT, errors="coerce")
    en_periodo = df["inicio"].between(PERIODO[0], PERIODO[1], inclusive="left")

    # --- conteo mensual por fecha de inicio ---
    meses = pd.period_range("2023-01", "2025-12", freq="M")
    mensual = (df.loc[en_periodo, "inicio"].dt.to_period("M").value_counts()
               .reindex(meses, fill_value=0).rename_axis("mes").rename("eventos").reset_index())
    mediana = mensual["eventos"].median()
    mensual["vs_mediana"] = (mensual["eventos"] / mediana).round(2)
    mensual["alerta"] = mensual["eventos"].map(lambda n: "VACÍO" if n == 0 else ("bajo (<50% mediana)" if n < 0.5 * mediana else ""))

    # páginas por tramo (lo que devolvió cada consulta mensual, desde la caché)
    tramos = []
    cache = RAW / "cache" / "lista"  # caché global, independiente de --raw
    for t in sorted({p.name.rsplit("_p", 1)[0] for p in cache.glob("*_p*.html")}):
        if not (t.startswith("2023") or t.startswith("2024") or t.startswith("2025")):
            continue
        tramos.append({"tramo": t, "paginas": len(list(cache.glob(f"{t}_p*.html")))})
    tramos = pd.DataFrame(tramos)

    # --- gráfico ---
    fig, ax = plt.subplots(figsize=(11, 4), dpi=150)
    x = mensual["mes"].astype(str)
    ax.bar(x, mensual["eventos"], color=SERIE, width=0.6)
    ax.hlines(mediana, -0.7, len(x) - 0.4, color=TXT2, lw=1, ls="--")
    ax.set_xlim(-0.7, len(x) + 2.2)  # margen derecho para la etiqueta de la mediana
    ax.text(len(x) - 0.3, mediana, "mediana\n" + f"{mediana:.0f}", color=TXT2, va="center", ha="left", fontsize=8)
    ax.set_title("Eventos relevantes por mes de inicio (COES, 2023–2025)", loc="left", color=TXT1, fontsize=11)
    ax.set_ylabel("eventos", color=TXT2)
    ax.tick_params(colors=TXT2, labelsize=7)
    plt.setp(ax.get_xticklabels(), rotation=90)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    fig.tight_layout()
    fig.savefig(img / "eventos_por_mes.png")
    plt.close(fig)

    # --- chequeos ---
    nulos = df[["empresa", "ubicacion", "equipo", "familia", "inicio_txt", "final_txt", "descripcion",
                "asunto", "detalle"]].isna().sum()
    vacios = df[["empresa", "ubicacion", "equipo", "familia", "descripcion", "detalle"]].apply(
        lambda c: c.astype(str).str.strip().eq("").sum())
    nul_tab = pd.DataFrame({"columna": nulos.index, "nulos": nulos.values,
                            "vacíos": [vacios.get(c, 0) for c in nulos.index],
                            "% nulo o vacío": [round(100 * (nulos[c] + vacios.get(c, 0)) / len(df), 2) for c in nulos.index]})
    fin_antes = df[df["final"] < df["inicio"]]
    dur_cero = int((df["final"] == df["inicio"]).sum())
    inicio_no_parse = int(df["inicio"].isna().sum())
    final_no_parse = int(df["final"].isna().sum())
    det_difiere = int(((df["inicio_det"] != df["inicio"]) | (df["final_det"] != df["final"])).sum())
    asunto_difiere = int((df["asunto"].fillna("") != df["descripcion"].fillna("")).sum())
    fuera = df.loc[~en_periodo]
    largos = df.loc[df["n_tramos"] > 1]
    fffd = int(df[["empresa", "ubicacion", "equipo", "descripcion", "detalle"]]
               .apply(lambda c: c.astype(str).str.contains("�").sum()).sum())
    if emp is not None:
        tipos = emp.groupby("empresa")["tipo_empresa"].agg(lambda s: " / ".join(sorted(set(s))))
        cobertura = df["empresa"].isin(tipos.index).mean() * 100
        multi = int(tipos.str.contains("/").sum())
    fam = df["familia"].value_counts(dropna=False).rename_axis("familia").rename("eventos").reset_index()

    out = [
        "# Calidad de la extracción",
        "",
        "Generado por `src/validate_extraction.py` a partir de `data/raw/*.parquet`.",
        "",
        "## Resumen",
        "",
        f"- Eventos únicos extraídos: **{len(df):,}** (ids únicos: {'sí' if df['id'].is_unique else 'NO'}).",
        f"- Con inicio en 2023-01-01..2025-12-31: **{int(en_periodo.sum()):,}**. "
        f"Fuera del periodo: {len(fuera)} (empiezan antes de 2023 pero seguían vigentes; el portal los devuelve igual).",
        f"- Eventos que aparecen en más de un mes de consulta (vigentes varios meses): {len(largos)}.",
        f"- Rango de Inicio: {df['inicio'].min()} → {df['inicio'].max()}. Rango de Final: {df['final'].min()} → {df['final'].max()}.",
        f"- Control cruzado: la consulta única 2023-01-01..2025-12-31 reporta 130 páginas de 50 "
        f"(entre 6,451 y 6,500 eventos); la suma mensual deduplicada da {len(df):,} → "
        f"{'consistente' if 6451 <= len(df) <= 6500 else 'REVISAR'}.",
        f"- Detalle descargado: {int(df['detalle'].notna().sum()):,} de {len(df):,} "
        f"({int(df['detalle'].fillna('').str.strip().eq('').sum())} vienen vacíos desde el portal).",
        f"- Fechas que no se pudieron leer: Inicio {inicio_no_parse}, Final {final_no_parse}.",
        f"- **Final < Inicio: {len(fin_antes)}**. Final = Inicio (duración 0, típico de recierres): {dur_cero}.",
        f"- Inicio/Final del detalle distintos a los de la tabla: {det_difiere}. Asunto distinto de Descripción: {asunto_difiere}.",
        f"- Caracteres corruptos (U+FFFD) en el texto: {fffd}.",
    ]
    if emp is not None:
        out.append(f"- Empresas con tipo conocido (vía `cargarempresas`): {cobertura:.1f}% de los eventos; "
                   f"{multi} nombres de empresa figuran en más de un tipo.")
    out += [
        "",
        "## Eventos por mes de inicio",
        "",
        "![eventos por mes](img/eventos_por_mes.png)",
        "",
        f"Mediana mensual: {mediana:.0f}. Se marca un mes como *bajo* si tiene menos de la mitad de la mediana.",
        "",
        md_table(mensual.assign(mes=mensual["mes"].astype(str))),
        "",
        "## Páginas devueltas por cada consulta mensual",
        "",
        "Cada consulta mensual se recorrió hasta su última página (50 filas por página); "
        "las páginas intermedias con menos de 50 filas quedan como warning en `logs/extraccion.log`.",
        "",
        md_table(tramos) if len(tramos) else "_sin datos de caché_",
        "",
        "## Nulos por columna",
        "",
        md_table(nul_tab),
        "",
        "## Familia (tipo de equipo, desde el Excel exportado)",
        "",
        md_table(fam),
        "",
        "## Eventos con Final < Inicio",
        "",
        md_table(fin_antes[["id", "empresa", "ubicacion", "inicio_txt", "final_txt", "descripcion"]].head(30))
        if len(fin_antes) else "Ninguno.",
        "",
        "## Eventos fuera del periodo (inicio antes de 2023)",
        "",
        md_table(fuera[["id", "empresa", "ubicacion", "inicio_txt", "final_txt", "descripcion"]].head(30))
        if len(fuera) else "Ninguno.",
        "",
    ]
    (docs / "calidad_extraccion.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out[:20]))


if __name__ == "__main__":
    main()

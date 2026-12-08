"""Genera notebooks/eda.ipynb (celdas fijas) para que el notebook sea reproducible y revisable en git.

Uso:
    uv run python -m src.build_notebook
    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/eda.ipynb
"""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
C = []


def md(s):
    C.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    C.append(nbf.v4.new_code_cell(s.strip()))


md("""
# EDA — Eventos Relevantes del COES (2023–2025)

Fuente: `data/processed/eventos.parquet` (generado por `src/clean.py`). Cada fila es un evento con inicio entre
2023-01-01 y 2025-12-31. Los hallazgos resumidos están en `findings.md`; las figuras se guardan en `findings/img/`.

Convenciones: **fallas** = eventos de tipo *desconexión* o *recierre* (las *situaciones excepcionales* son
declaraciones operativas que el COES renueva casi a diario sobre el mismo equipo, por eso se analizan aparte).
`% con corte` se calcula sobre los eventos cuyo texto dice si hubo o no interrupción.
""")
code("""
import sys
from pathlib import Path
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from src import estilo
from src.estilo import TECNOLOGIA, TIPO_EVENTO, TEMPORADA, SERIE, ACENTO, NEUTRO, TXT1, TXT2, ORDEN_DIAS

estilo.aplicar()
pd.set_option("display.max_columns", 40, "display.width", 160)
IMG = ROOT / "findings" / "img"
IMG.mkdir(parents=True, exist_ok=True)

df = pd.read_parquet(ROOT / "data" / "processed" / "eventos.parquet")
fallas = df[df["tipo_evento"].isin(["desconexión", "recierre"])]
conocido = df[df["hubo_corte"].notna()]
print(f"{len(df):,} eventos | {len(fallas):,} fallas | {df['equipo_id'].nunique():,} equipos | {df['empresa'].nunique()} empresas")

def guardar(fig, nombre):
    fig.savefig(IMG / f"{nombre}.png")

def etiquetar_barras(ax, fmt="{:,.0f}", horizontal=False, color=TXT2):
    for p in ax.patches:
        v = p.get_width() if horizontal else p.get_height()
        if np.isnan(v) or v == 0:
            continue
        if horizontal:
            ax.annotate(fmt.format(v), (v, p.get_y() + p.get_height() / 2), xytext=(3, 0),
                        textcoords="offset points", va="center", fontsize=8, color=color)
        else:
            ax.annotate(fmt.format(v), (p.get_x() + p.get_width() / 2, v), xytext=(0, 2),
                        textcoords="offset points", ha="center", va="bottom", fontsize=8, color=color)
""")

md("## 1. Panorama del dataset")
code("""
df.info(memory_usage=False)
""")
code("""
nulos = df.isna().mean().mul(100).round(1)
nulos[nulos > 0].sort_values(ascending=False).to_frame("% nulo")
""")

md("## 2. Univariado")
code("""
fig, axes = plt.subplots(1, 3, figsize=(14, 3.6))
for ax, col, pal in [(axes[0], "tipo_evento", TIPO_EVENTO), (axes[1], "tecnologia", TECNOLOGIA), (axes[2], "temporada", TEMPORADA)]:
    vc = df[col].value_counts()
    ax.barh(vc.index[::-1], vc.values[::-1], color=[pal[k] for k in vc.index[::-1]], height=0.6)
    etiquetar_barras(ax, horizontal=True)
    ax.set_title(f"Eventos por {col.replace('_', ' ')}")
    ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
fig.tight_layout()
""")
code("""
fig, ax = plt.subplots(figsize=(9, 4))
vc = df["causa"].fillna("(sin detalle)").value_counts()
ax.barh(vc.index[::-1], vc.values[::-1], color=SERIE, height=0.6)
etiquetar_barras(ax, horizontal=True)
ax.set_title("Eventos por causa (todas las categorías)")
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
""")
code("""
fig, axes = plt.subplots(1, 3, figsize=(14, 3.6))
d = df["duracion_min"].clip(lower=0.5)
axes[0].hist(np.log10(d), bins=40, color=SERIE)
axes[0].set_xticks([0, 1, 2, 3, 4]); axes[0].set_xticklabels(["1 min", "10 min", "1,7 h", "16,7 h", "7 días"])
axes[0].set_title("Duración (escala log; 0 min -> 0,5)")
vc = df["kv"].value_counts().head(10).sort_index()
axes[1].bar(vc.index.astype(str), vc.values, color=SERIE, width=0.6); etiquetar_barras(axes[1])
axes[1].set_title("Tensión (kV), 10 más frecuentes")
axes[2].hist(np.log10(df["mw_afectados"].dropna().clip(lower=0.01)), bins=40, color=SERIE)
axes[2].set_xticks([-2, -1, 0, 1, 2, 3]); axes[2].set_xticklabels(["0,01", "0,1", "1", "10", "100", "1000"])
axes[2].set_title("MW afectados (escala log)")
fig.tight_layout()
df[["duracion_min", "kv", "mw_generacion", "mw_carga_interrumpida", "mw_afectados"]].describe().round(1)
""")
code("""
fig, ax = plt.subplots(figsize=(9, 4))
vc = fallas["empresa"].value_counts().head(12)
ax.barh(vc.index[::-1], vc.values[::-1], color=SERIE, height=0.6)
etiquetar_barras(ax, horizontal=True)
ax.set_title("Fallas por empresa titular (12 primeras)")
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
print(f"Top 5 empresas = {vc.head(5).sum() / len(fallas):.1%} de las fallas")
""")

md("## 3. Bivariado")
code("""
ct = pd.crosstab(fallas["tecnologia"], fallas["causa"], normalize="index").mul(100)
ct = ct.loc[[t for t in TECNOLOGIA if t in ct.index and (fallas["tecnologia"] == t).sum() >= 10]]
fig, ax = plt.subplots(figsize=(12, 3.8))
sns.heatmap(ct, annot=True, fmt=".0f", cmap="Blues", cbar=False, linewidths=1, linecolor="white", ax=ax,
            annot_kws={"fontsize": 8})
ax.set_title("Causa de las fallas por tecnología (% de la fila)"); ax.set_xlabel(""); ax.set_ylabel("")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
""")
code("""
t = conocido.groupby("kv")["hubo_corte"].agg(pct="mean", n="size").query("n >= 50")
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.bar(t.index.map(lambda v: f"{v:g} kV"), t["pct"] * 100, color=SERIE, width=0.6)
etiquetar_barras(ax, fmt="{:.0f}%")
ax.set_ylabel("% con corte"); ax.set_title("Eventos con corte de suministro según tensión (n >= 50, sobre eventos con dato)")
t.assign(pct=lambda x: (x.pct * 100).round(1))
""")
code("""
orden = [k for k in TECNOLOGIA if k != "otro"]
d = df[df["tipo_evento"] == "desconexión"]
fig, ax = plt.subplots(figsize=(9, 3.8))
sns.boxplot(data=d, x="tecnologia", y=d["duracion_min"].clip(lower=0.5), order=orden, hue="tecnologia",
            palette=TECNOLOGIA, legend=False, showfliers=False, width=0.5, ax=ax)
ax.set_yscale("log"); ax.set_ylabel("minutos (log)"); ax.set_xlabel("")
ax.set_title("Duración de las desconexiones por tecnología (sin atípicos)")
d.groupby("tecnologia")["duracion_min"].describe()[["count", "50%", "75%", "max"]].round(1)
""")
code("""
pd.crosstab(df["anio"], df["tipo_evento"], margins=True)
""")

md("## 4. Patrones temporales")
code("""
m = df.groupby([df["inicio"].dt.to_period("M"), "tipo_evento"]).size().unstack(fill_value=0)
m = m[[k for k in TIPO_EVENTO if k in m.columns]]
fig, ax = plt.subplots(figsize=(13, 4))
bottom = np.zeros(len(m))
for col in m.columns:
    ax.bar(m.index.astype(str), m[col], bottom=bottom, color=TIPO_EVENTO[col], label=col, width=0.7,
           edgecolor="white", linewidth=0.5)
    bottom += m[col].values
ax.legend(ncol=4, loc="upper left"); ax.set_title("Eventos por mes y tipo")
plt.setp(ax.get_xticklabels(), rotation=90, fontsize=7)
""")
code("""
mm = fallas.groupby(["anio", "mes"]).size().groupby("mes").mean()
fig, ax = plt.subplots(figsize=(9, 3.6))
cols = [TEMPORADA["Lluvias"] if m in (12, 1, 2, 3, 4) else TEMPORADA["Estiaje"] for m in mm.index]
ax.bar([estilo.ORDEN_MESES[m - 1][:3] for m in mm.index], mm.values, color=cols, width=0.6)
etiquetar_barras(ax)
ax.set_title("Fallas promedio por mes del año (violeta = lluvias, gris = estiaje)")
por_temp = fallas.groupby("temporada").size() / fallas.groupby("temporada").apply(lambda g: g[["anio", "mes"]].drop_duplicates().shape[0])
por_temp.round(1).to_frame("fallas por mes")
""")
code("""
hd = fallas.pivot_table(index="dia_semana", columns="hora", values="id", aggfunc="count").reindex(ORDEN_DIAS)
fig, ax = plt.subplots(figsize=(13, 3.4))
sns.heatmap(hd, cmap="Blues", cbar_kws={"label": "fallas"}, linewidths=0.5, linecolor="white", ax=ax)
ax.set_title("Fallas por hora de inicio y día de la semana"); ax.set_xlabel("hora"); ax.set_ylabel("")
""")
code("""
h = pd.crosstab(fallas["hora"], fallas["causa"] == "descarga atmosférica", normalize="columns").mul(100)
h.columns = ["otras causas", "descarga atmosférica"]
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(h.index, h["otras causas"], color=NEUTRO, lw=2, label="otras causas")
ax.plot(h.index, h["descarga atmosférica"], color=SERIE, lw=2, label="descarga atmosférica")
ax.set_xticks(range(0, 24, 2)); ax.set_ylabel("% de las fallas de cada grupo"); ax.legend()
ax.set_title("Hora de inicio: descargas atmosféricas vs otras causas")
""")

md("## 5. Reincidentes (solo fallas)")
code("""
v = fallas["equipo_id"].value_counts()
print(f"{len(v):,} equipos con al menos una falla; {(v >= 3).sum()} con >= 3 "
      f"({(v >= 3).mean():.1%}), que suman {v[v >= 3].sum():,} fallas = {v[v >= 3].sum() / len(fallas):.1%}")
fig, ax = plt.subplots(figsize=(9, 3.4))
bins = [1, 2, 3, 5, 10, 20, 100]
cnt = pd.cut(v, bins=bins, right=False, labels=["1", "2", "3-4", "5-9", "10-19", "20+"]).value_counts().sort_index()
ax.bar(cnt.index.astype(str), cnt.values, color=[NEUTRO, NEUTRO] + [SERIE] * 4, width=0.6)
etiquetar_barras(ax); ax.set_xlabel("fallas por equipo"); ax.set_ylabel("equipos")
ax.set_title("Equipos según cuántas fallas tuvieron (azul = reincidentes, >= 3)")
""")
code("""
top = v.head(15)
tec = fallas.drop_duplicates("equipo_id").set_index("equipo_id")["tecnologia"]
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.barh(top.index[::-1], top.values[::-1], color=[TECNOLOGIA[tec[e]] for e in top.index[::-1]], height=0.6)
etiquetar_barras(ax, horizontal=True)
ax.set_title("15 equipos con más fallas (color = tecnología)")
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
""")
code("""
puno = fallas[fallas["equipo_id"].str.contains("L-6007|L-6024|L-6021|L-6027")]
print(len(puno), "fallas en 4 líneas de 60 kV del sur (Puno)")
pd.concat({"empresa": puno["empresa"].value_counts(), "causa": puno["causa"].value_counts().head(4),
           "temporada": puno["temporada"].value_counts()}).to_frame("fallas")
""")

md("""
## 6. Figuras de los hallazgos

Cada figura respalda un hallazgo de `findings.md`. Los números citados se imprimen debajo de cada celda.
""")
code("""
# F1 — el crecimiento de 2025 viene de las situaciones excepcionales
t = pd.crosstab(df["anio"], df["tipo_evento"])[[k for k in TIPO_EVENTO]]
fig, ax = plt.subplots(figsize=(8, 3.8))
bottom = np.zeros(len(t))
for col in t.columns:
    ax.bar(t.index.astype(str), t[col], bottom=bottom, color=TIPO_EVENTO[col], label=col, width=0.55,
           edgecolor="white", linewidth=1)
    for i, (b, alto) in enumerate(zip(bottom, t[col])):
        if alto > 120:
            ax.text(i, b + alto / 2, f"{alto:,}", ha="center", va="center", fontsize=8,
                    color="white" if col in ("desconexión", "situación excepcional") else TXT1)
    bottom += t[col].values
for i, tot in enumerate(bottom):
    ax.text(i, tot + 20, f"{tot:,.0f}", ha="center", va="bottom", fontsize=9, color=TXT1)
ax.legend(ncol=2, loc="upper left", fontsize=8); ax.set_ylim(0, bottom.max() * 1.25)
ax.set_title("F1. Eventos por año y tipo")
guardar(fig, "F1_crecimiento_situaciones_excepcionales")
print(t, "\\nfallas (desc+rec):", t[["desconexión", "recierre"]].sum(axis=1).to_dict())
se = df[df["tipo_evento"] == "situación excepcional"]["equipo_id"].value_counts()
print("3 equipos concentran", se.head(3).sum(), "de", se.sum(), "situaciones excepcionales:", se.head(3).to_dict())
""")
code("""
# F2 — temporada de lluvias
fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), gridspec_kw={"width_ratios": [1.6, 1]})
ax = axes[0]
ax.bar([estilo.ORDEN_MESES[m - 1][:3] for m in mm.index], mm.values, color=cols, width=0.6)
etiquetar_barras(ax); ax.set_title("F2a. Fallas promedio por mes del año")
ax = axes[1]
pt = pd.crosstab(fallas["temporada"], fallas["causa"] == "descarga atmosférica", normalize="index").mul(100)[True]
ax.bar(pt.index, pt.values, color=[TEMPORADA[k] for k in pt.index], width=0.5)
etiquetar_barras(ax, fmt="{:.1f}%"); ax.set_ylim(0, pt.max() * 1.3)
ax.set_title("F2b. % de fallas por descarga atmosférica")
fig.tight_layout(); guardar(fig, "F2_temporada_lluvias")
print(por_temp.round(1).to_dict(), "| aumento:", f"{por_temp['Lluvias'] / por_temp['Estiaje'] - 1:.1%}")
print(pt.round(1).to_dict())
da = fallas[fallas["causa"] == "descarga atmosférica"]
print(f"descargas en lluvias: {(da['temporada'] == 'Lluvias').mean():.1%} de {len(da)}")
""")
code("""
# F3 — hora de las descargas
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.axvspan(11.5, 18.5, color="#f2f2f2", zorder=0)
ax.plot(h.index, h["otras causas"], color=NEUTRO, lw=2)
ax.plot(h.index, h["descarga atmosférica"], color=SERIE, lw=2)
ax.set_xlim(-0.5, 27.5)
ax.text(23.4, h["descarga atmosférica"].iloc[-1], "descarga\\natmosférica", color=SERIE, ha="left", va="center", fontsize=8)
ax.text(23.4, h["otras causas"].iloc[-1] + 0.4, "otras causas", color=TXT2, ha="left", va="bottom", fontsize=8)
ax.text(15, 0.2, "12:00–18:59", ha="center", va="bottom", color=TXT2, fontsize=8)
ax.set_xticks(range(0, 24, 2)); ax.set_xlabel("hora de inicio"); ax.set_ylabel("% de las fallas del grupo")
ax.set_title("F3. Las descargas atmosféricas se concentran en la tarde")
guardar(fig, "F3_hora_descargas")
tarde = lambda s: s["hora"].between(12, 18).mean()
print(f"descargas 12-18h: {tarde(da):.1%} | otras causas: {tarde(fallas[fallas['causa'] != 'descarga atmosférica']):.1%}")
""")
code("""
# F4 — tensión y corte de suministro
tk =conocido.groupby("kv")["hubo_corte"].agg(pct="mean", n="size").query("n >= 100")
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.bar([f"{v:g} kV" for v in tk.index], tk["pct"] * 100, color=SERIE, width=0.6)
for i, (p, n) in enumerate(zip(tk["pct"], tk["n"])):
    ax.text(i, p * 100 + 1.5, f"{p:.0%}\\n(n={n})", ha="center", va="bottom", fontsize=8, color=TXT2)
ax.set_ylim(0, 115); ax.set_ylabel("% con corte de suministro")
ax.set_title("F4. A menor tensión, más cortes de suministro")
guardar(fig, "F4_tension_corte")
print(tk.round(3))
print(f"<= 66 kV: {conocido[conocido['kv'] <= 66]['hubo_corte'].mean():.1%} | >= 220 kV: {conocido[conocido['kv'] >= 220]['hubo_corte'].mean():.1%}")
""")
code("""
# F5 — reincidentes
fig, ax = plt.subplots(figsize=(10, 4.4))
top10 = v.head(10)
es_puno = top10.index.str.contains("L-6007|L-6024|L-6021|L-6027")
ax.barh(top10.index[::-1], top10.values[::-1], color=[TECNOLOGIA[tec[e]] for e in top10.index[::-1]], height=0.6)
for i, (n, p) in enumerate(zip(top10.values[::-1], es_puno[::-1])):
    ax.text(n + 0.8, i, f"{n}" + ("   · Puno, 60 kV" if p else ""), va="center", fontsize=8, color=TXT2)
ax.set_xlim(0, top10.max() * 1.3)
ax.set_title("F5. 10 equipos con más fallas (color = tecnología)")
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
guardar(fig, "F5_reincidentes")
print(f"reincidentes: {(v >= 3).sum()} de {len(v)} equipos ({(v >= 3).mean():.1%}) -> {v[v >= 3].sum()} fallas ({v[v >= 3].sum() / len(fallas):.1%})")
print(f"Puno: {len(puno)} fallas ({len(puno) / len(fallas):.1%}); descarga atmosférica {(puno['causa'] == 'descarga atmosférica').mean():.1%}; "
      f"con corte {puno['hubo_corte'].dropna().astype(bool).mean():.1%}; lluvias {(puno['temporada'] == 'Lluvias').mean():.1%}")
""")
code("""
# F6 — duración por tecnología
d = df[df["tipo_evento"] == "desconexión"]
med = d.groupby("tecnologia")["duracion_min"].median().drop("otro").sort_values()
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.barh(med.index, med.values / 60, color=[TECNOLOGIA[k] for k in med.index], height=0.55)
n_tec = d["tecnologia"].value_counts()
for i, (k, m) in enumerate(med.items()):
    ax.text(m / 60 + 0.2, i, (f"{m / 60:.1f} h" if m >= 60 else f"{m:.0f} min") + f"  (n={n_tec[k]:,})",
            va="center", fontsize=8, color=TXT2)
ax.set_xlim(0, med.max() / 60 * 1.25)
ax.set_xlabel("horas (mediana)"); ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
ax.set_title("F6. Duración mediana de las desconexiones por tecnología")
guardar(fig, "F6_duracion_tecnologia")
print(med.round(1).to_dict(), "| n:", d["tecnologia"].value_counts().to_dict())
print("desconexiones > 24 h:", int(d["evento_largo"].sum()), d[d["evento_largo"]]["tecnologia"].value_counts().to_dict())
""")
code("""
# F7 — causas: generadores fallan por equipo, líneas por el entorno
grupos = {"Generación (C.H., C.T., C.E., C.S.)": fallas["tecnologia"].isin(["C.H.", "C.T.", "C.E.", "C.S."]),
          "Líneas": fallas["tecnologia"].eq("línea")}
cats = ["falla de equipo", "descarga atmosférica", "ambiental", "protección", "en investigación", "no especificada"]
tab = pd.DataFrame({g: fallas[m]["causa"].value_counts(normalize=True).reindex(cats).fillna(0) * 100 for g, m in grupos.items()})
fig, ax = plt.subplots(figsize=(10, 3.8))
x = np.arange(len(cats)); w = 0.38
ax.bar(x - w / 2, tab.iloc[:, 0], w, color="#595959", label=tab.columns[0])
ax.bar(x + w / 2, tab.iloc[:, 1], w, color=SERIE, label=tab.columns[1])
etiquetar_barras(ax, fmt="{:.0f}%")
ax.set_xticks(x); ax.set_xticklabels(cats); ax.set_ylabel("% de las fallas del grupo"); ax.legend()
ax.set_title("F7. Causa de las fallas: generación vs líneas")
guardar(fig, "F7_causas_generacion_lineas")
print(tab.round(1)); print({g: int(m.sum()) for g, m in grupos.items()})
""")

md("## 7. KPIs de referencia para validar las medidas DAX")
code("""
from src.metrics import calcular
ref = calcular(df)
ref.to_csv(ROOT / "findings" / "metricas_referencia.csv", index=False, encoding="utf-8")
ref[ref["filtro"].isin(["(sin filtro)", "anio = 2025", "mes = 2025-12"])]
""")

nb = nbf.v4.new_notebook(cells=C, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                             "language_info": {"name": "python"}})
(ROOT / "notebooks").mkdir(exist_ok=True)
nbf.write(nb, ROOT / "notebooks" / "eda.ipynb")
print("notebooks/eda.ipynb:", len(C), "celdas")

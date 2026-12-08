"""Apunta el parámetro RutaDatos del modelo Power BI a data/processed/ de este clon del repo.

Power Query necesita una ruta absoluta para leer eventos.csv; este script la calcula a partir de
la ubicación del repo y reescribe la línea del parámetro en el TMDL. Ejecutarlo con Power BI Desktop
cerrado (o recargar el proyecto después), porque Desktop sobrescribe el TMDL al guardar.

    uv run python -m src.set_ruta_datos            # usa <repo>/data/processed/
    uv run python -m src.set_ruta_datos --ruta D:/otra/carpeta
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TMDL = ROOT / "powerbi" / "EventosCOES.SemanticModel" / "definition" / "expressions.tmdl"
PATRON = re.compile(r'^(expression RutaDatos = )"[^"]*"( meta \[IsParameterQuery=true.*)$', re.M)  # [^"]* y .* no cruzan saltos de línea


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ruta", type=Path, default=ROOT / "data" / "processed",
                    help="carpeta que contiene eventos.csv (por defecto <repo>/data/processed)")
    args = ap.parse_args()

    carpeta = args.ruta.resolve()
    if not (carpeta / "eventos.csv").exists():
        raise SystemExit(f"No existe {carpeta / 'eventos.csv'}: ejecuta antes la limpieza (python -m src.clean).")
    valor = str(carpeta).rstrip("\\/") + ("\\" if "\\" in str(carpeta) else "/")
    if '"' in valor:
        raise SystemExit("La ruta no puede contener comillas dobles.")

    with TMDL.open(encoding="utf-8", newline="") as f:  # conserva los CRLF que escribe Desktop
        texto = f.read()
    nuevo, n = PATRON.subn(lambda m: f'{m.group(1)}"{valor}"{m.group(2)}', texto)
    if n != 1:
        raise SystemExit(f"No se encontró el parámetro RutaDatos en {TMDL}")
    if nuevo == texto:
        print(f"RutaDatos ya apunta a {valor}")
        return
    TMDL.write_text(nuevo, encoding="utf-8", newline="")
    print(f"RutaDatos -> {valor}\nAbre powerbi/EventosCOES.pbip y pulsa Actualizar para cargar los datos.")


if __name__ == "__main__":
    main()

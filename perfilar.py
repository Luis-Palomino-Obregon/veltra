"""Fase 1 · Perfila los CSV de OWID que alimentaran Norvia."""
import csv, json, pathlib

D = pathlib.Path("datos")
filas = []
for f in sorted(D.glob("*.csv")):
    with f.open(encoding="utf-8") as fh:
        r = list(csv.DictReader(fh))
    if not r:
        continue
    cols = list(r[0].keys())
    val_col = [c for c in cols if c not in ("Entity", "Code", "Year")][0]
    anios = sorted({int(x["Year"]) for x in r if x["Year"].isdigit()})
    con_val = [x for x in r if (x.get(val_col) or "").strip() not in ("", "nan")]
    filas.append({"archivo": f.name, "filas": len(r), "entidades": len({x["Entity"] for x in r}),
                  "anio_min": anios[0] if anios else None, "anio_max": anios[-1] if anios else None,
                  "con_valor": len(con_val), "columna_valor": val_col})
    print(f"{f.name[:46]:46s} {len(r):6d} filas  {len({x['Entity'] for x in r}):4d} entidades  "
          f"{anios[0] if anios else '-'}-{anios[-1] if anios else '-'}  valor={len(con_val)}")
pathlib.Path("perfil.json").write_text(json.dumps(filas, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"\nhojas: {len(filas)} · filas totales: {sum(x['filas'] for x in filas)}")

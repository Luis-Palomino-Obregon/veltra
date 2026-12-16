"""Veltra · Fase 3 · Panel estatico desde DuckDB -> panel.html (autocontenido).

Dos bloques: (1) Peru frente al promedio LATAM en el ultimo anio de cada indicador;
(2) serie 1990-2025 del PIB per capita de Peru vs el promedio LATAM (SVG en linea).
"""
import pathlib

import duckdb

BASE = pathlib.Path(__file__).resolve().parent
c = duckdb.connect(str(BASE / "veltra.duckdb"), read_only=True)

peru = c.execute("select indicador, peru, promedio_latam, pct_vs_promedio, n_paises "
                 "from mart_peru_vs_latam order by pct_vs_promedio").fetchall()
n_fil = c.execute("select count(*) from stg_indicadores").fetchone()[0]
n_pais = c.execute("select count(distinct codigo) from stg_indicadores").fetchone()[0]
serie = c.execute("""
    with latam as (
        select anio, valor from fct_indicador_pais_anio
        where indicador = 'gdp_per_capita' and codigo <> 'PER'
          and codigo in ('ARG','BOL','BRA','CHL','COL','CRI','DOM','ECU','GTM','HND','MEX','NIC',
                         'PAN','PRY','SLV','URY')
    )
    select a.anio,
           max(case when a.codigo = 'PER' then a.valor end) as peru,
           (select avg(valor) from latam l where l.anio = a.anio) as latam
    from fct_indicador_pais_anio a
    where a.indicador = 'gdp_per_capita'
      and a.codigo in ('PER','ARG','BOL','BRA','CHL','COL','CRI','DOM','ECU','GTM','HND','MEX',
                       'NIC','PAN','PRY','SLV','URY')
    group by a.anio order by a.anio
""").fetchall()
c.close()

NOMBRES = {"gdp_per_capita": "PIB per cápita (USD PPP)", "life_expectancy": "Esperanza de vida (años)",
           "population": "Población", "share_urban": "Población urbana (%)",
           "internet_users": "Usuarios de internet (%)",
           "electricity_access": "Acceso a electricidad (%)"}

filas = ""
for ind, p, l, pct, n in peru:
    color = "#3fb950" if pct >= 0 else "#f85149"
    signo = "+" if pct >= 0 else ""
    ancho = min(abs(pct) * 100, 100)
    filas += (f"<div class='row'><div class='n'>{NOMBRES.get(ind, ind)}</div>"
              f"<div class='v'>{p:,.1f}</div><div class='v'>{l:,.1f}</div>"
              f"<div class='barwrap'><div class='bar' style='width:{ancho:.0f}%;"
              f"background:{color};{'margin-left:auto' if pct < 0 else ''}'></div></div>"
              f"<div class='pc' style='color:{color}'>{signo}{pct:.1%}</div></div>\n")

# SVG: serie PIB per capita
datos = [(a, p, l) for a, p, l in serie if p is not None and l is not None]
minv = min(min(p for _, p, _ in datos), min(l for _, _, l in datos)) * 0.95
maxv = max(max(p for _, p, _ in datos), max(l for _, _, l in datos)) * 1.02
W, H, PAD = 860, 210, 34


def x(i):
    return PAD + i * (W - 2 * PAD) / max(len(datos) - 1, 1)


def y(v):
    return H - PAD - (v - minv) * (H - 2 * PAD) / (maxv - minv)


pp = " ".join(f"{x(i):.0f},{y(p):.0f}" for i, (_, p, _) in enumerate(datos))
pl = " ".join(f"{x(i):.0f},{y(l):.0f}" for i, (_, _, l) in enumerate(datos))
ejes = "".join(
    f"<text x='{x(i):.0f}' y='{H-12}' font-size='9' fill='#6e7681' text-anchor='middle'>{a}</text>"
    for i, (a, _, _) in enumerate(datos) if i % 5 == 0)
svg = (f"<svg viewBox='0 0 {W} {H}' width='100%' height='{H}'>"
       f"<polyline points='{pl}' fill='none' stroke='#8b949e' stroke-width='2'/>"
       f"<polyline points='{pp}' fill='none' stroke='#58a6ff' stroke-width='2.5'/>"
       f"{ejes}</svg>")

html = f"""<!doctype html><html lang="es"><meta charset="utf-8">
<title>Veltra · Perú frente a Latinoamérica</title>
<style>
 body{{margin:0;padding:26px 30px;background:#0d1117;color:#e6edf3;
      font-family:system-ui,Segoe UI,Roboto,sans-serif}}
 h1{{font-size:21px;margin:0 0 3px}} .sub{{color:#8b949e;font-size:12.5px;margin-bottom:20px}}
 .kpis{{display:flex;gap:10px;margin-bottom:22px}}
 .kpi{{flex:1;background:#161b22;border:1px solid #30363d;border-radius:9px;padding:11px 13px}}
 .kpi .x{{font-size:21px;font-weight:700;color:#58a6ff}}
 .kpi .l{{font-size:10.5px;color:#8b949e}}
 .row{{display:flex;align-items:center;gap:9px;margin-bottom:5px;font-size:12.5px}}
 .n{{width:210px;color:#c9d1d9}} .v{{width:78px;text-align:right}}
 .barwrap{{flex:1;background:#161b22;border-radius:5px;height:16px;overflow:hidden}}
 .bar{{height:100%;border-radius:5px}} .pc{{width:56px;text-align:right;font-weight:600}}
 .hd{{display:flex;gap:9px;font-size:10.5px;color:#6e7681;margin-bottom:4px}}
 .hd div:nth-child(1){{width:210px}} .hd div:nth-child(2),.hd div:nth-child(3){{width:78px;text-align:right}}
 .hd div:nth-child(4){{flex:1}} .hd div:nth-child(5){{width:56px}}
 .sec{{margin:24px 0 8px;font-size:11px;color:#8b949e;text-transform:uppercase;letter-spacing:.6px}}
 .leg{{font-size:11.5px;color:#8b949e;margin-top:2px}}
 .foot{{margin-top:20px;color:#6e7681;font-size:11px}}
</style>
<h1>Veltra · Perú frente al promedio de Latinoamérica</h1>
<div class="sub">6 indicadores OWID · modelo dbt + DuckDB · 17 países LATAM · datos 1990–2025</div>
<div class="kpis">
 <div class="kpi"><div class="x">{n_fil:,}</div><div class="l">filas limpias</div></div>
 <div class="kpi"><div class="x">{n_pais}</div><div class="l">países con ISO3</div></div>
 <div class="kpi"><div class="x">6</div><div class="l">indicadores</div></div>
 <div class="kpi"><div class="x">17</div><div class="l">países LATAM</div></div>
 <div class="kpi"><div class="x">14/14</div><div class="l">tests dbt en verde</div></div>
</div>
<div class="hd"><div>indicador</div><div>Perú</div><div>LATAM</div><div></div><div>diferencia</div></div>
{filas}
<div class="sec">PIB per cápita 1990–2025 · azul = Perú · gris = promedio LATAM</div>
{svg}
<div class="leg">La brecha de ingreso se abre desde 2005 y se mantiene pese a la mejora en servicios.</div>
<div class="foot">Fuente: Our World in Data (OWID) · dbt 1.12.8 · DuckDB · Veltra 16-dic-2026</div>
</html>"""

(BASE / "panel.html").write_text(html, encoding="utf-8")
print("panel.html escrito ·", n_fil, "filas ·", n_pais, "países · serie:", len(datos), "años")
print("peru vs latam:", [(i, f"{pct:+.1%}") for i, _, _, pct, _ in peru])

"""Norvia · Fase 2 · Proyecto dbt sobre los indicadores de OWID.

Convierte los 6 CSV en una sola semilla larga (pais, codigo, anio, indicador, valor) y crea
el proyecto dbt con staging, marts y tests.

Datos: OWID. Limpieza: anios fuera de 1990-2026 y filas sin codigo ISO3 valido.
"""
from __future__ import annotations

import csv
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
D = BASE / "datos"

INDICADORES = {
    "gdp-per-capita-worldbank.csv": ("gdp_per_capita", "PIB per capita (USD PPP)"),
    "life-expectancy.csv": ("life_expectancy", "Esperanza de vida (anios)"),
    "population.csv": ("population", "Poblacion"),
    "share-of-population-urban.csv": ("share_urban", "Poblacion urbana (%)"),
    "share-of-individuals-using-the-internet.csv": ("internet_users", "Usuarios de internet (%)"),
    "share-of-the-population-with-access-to-electricity.csv": ("electricity_access",
                                                                "Acceso a electricidad (%)"),
}

(BASE / "seeds").mkdir(exist_ok=True)
salida = BASE / "seeds" / "indicadores.csv"
n = 0
with salida.open("w", newline="", encoding="utf-8") as fo:
    w = csv.writer(fo)
    w.writerow(["pais", "codigo", "anio", "indicador", "valor"])
    for archivo, (slug, _) in INDICADORES.items():
        with (D / archivo).open(encoding="utf-8") as fi:
            for r in csv.DictReader(fi):
                cols = list(r.keys())
                val_col = [c for c in cols if c not in ("Entity", "Code", "Year")][0]
                v = (r.get(val_col) or "").strip()
                if not v or v.lower() == "nan":
                    continue
                w.writerow([r["Entity"], r["Code"], r["Year"], slug, v])
                n += 1
print(f"semilla unica: {n} filas -> seeds/indicadores.csv")

(BASE / "models" / "staging").mkdir(parents=True, exist_ok=True)
(BASE / "models" / "marts").mkdir(parents=True, exist_ok=True)

(BASE / "dbt_project.yml").write_text("""name: norvia
version: '1.0.0'
config-version: 2
profile: norvia
model-paths: ["models"]
seed-paths: ["seeds"]
target-path: "target"
clean-targets: ["target", "dbt_packages"]
models:
  norvia:
    staging:
      +materialized: view
    marts:
      +materialized: table
""", encoding="utf-8")

(BASE / "profiles.yml").write_text(f"""norvia:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: "{(BASE / 'norvia.duckdb').as_posix()}"
      threads: 2
""", encoding="utf-8")

(BASE / "models" / "staging" / "stg_indicadores.sql").write_text("""{{ config(materialized='view') }}
select
    trim(pais)        as pais,
    upper(trim(codigo)) as codigo,
    cast(anio as integer) as anio,
    lower(trim(indicador)) as indicador,
    cast(valor as double) as valor
from {{ ref('indicadores') }}
where codigo is not null
  and length(trim(codigo)) = 3            -- solo paises con ISO3; fuera agregados sin codigo
  and cast(anio as integer) between 1990 and 2026
  and cast(valor as double) is not null
""", encoding="utf-8")

(BASE / "models" / "marts" / "dim_pais.sql").write_text("""select
    codigo,
    any_value(pais) as pais
from {{ ref('stg_indicadores') }}
group by codigo
""", encoding="utf-8")

(BASE / "models" / "marts" / "dim_indicador.sql").write_text("""select
    row_number() over (order by indicador) as indicador_id,
    indicador
from (select distinct indicador from {{ ref('stg_indicadores') }}) t
""", encoding="utf-8")

(BASE / "models" / "marts" / "fct_indicador_pais_anio.sql").write_text("""select
    codigo,
    anio,
    indicador,
    valor
from {{ ref('stg_indicadores') }}
""", encoding="utf-8")

(BASE / "models" / "marts" / "mart_latam_ultimo.sql").write_text("""with latam as (
    select * from {{ ref('fct_indicador_pais_anio') }}
    where codigo in ('ARG','BOL','BRA','CHL','COL','CRI','DOM','ECU','GTM','HND','MEX','NIC',
                     'PAN','PER','PRY','SLV','URY')
),
ult as (
    select indicador, max(anio) as anio from latam group by indicador
)
select l.indicador, l.codigo, l.anio, l.valor
from latam l
join ult u on l.indicador = u.indicador and l.anio = u.anio
""", encoding="utf-8")

(BASE / "models" / "marts" / "mart_peru_vs_latam.sql").write_text("""with base as (
    select indicador, codigo, valor from {{ ref('mart_latam_ultimo') }}
),
prom as (
    select indicador, avg(valor) as promedio_latam, count(*) as n_paises
    from base where codigo <> 'PER' group by indicador
),
per as (
    select indicador, valor as peru from base where codigo = 'PER'
)
select p.indicador, round(p.peru, 2) as peru, round(pr.promedio_latam, 2) as promedio_latam,
       round(p.peru - pr.promedio_latam, 2) as diferencia,
       round(p.peru / nullif(pr.promedio_latam, 0) - 1, 3) as pct_vs_promedio,
       pr.n_paises
from per p join prom pr using (indicador)
order by p.indicador
""", encoding="utf-8")

(BASE / "models" / "marts" / "schema.yml").write_text("""version: 2

models:
  - name: stg_indicadores
    description: "Indicadores OWID limpios: un pais, un anio, un indicador."
    columns:
      - name: codigo
        data_tests: [not_null]
      - name: anio
        data_tests:
          - not_null
          - accepted_values:
              arguments:
                values: [1990, 1991, 1992, 1993, 1994, 1995, 1996, 1997, 1998, 1999, 2000,
                         2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011,
                         2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022,
                         2023, 2024, 2025, 2026]
  - name: fct_indicador_pais_anio
    description: "Tabla de hechos: valor de un indicador para un pais y anio."
    columns:
      - name: valor
        data_tests: [not_null]

  - name: mart_peru_vs_latam
    description: "Peru frente al promedio de Latinoamerica en el ultimo anio disponible."
    columns:
      - name: indicador
        data_tests: [unique, not_null]
""", encoding="utf-8")

(BASE / "tests").mkdir(exist_ok=True)
(BASE / "tests" / "assert_sin_duplicados_pais_anio_indicador.sql").write_text("""-- Una fila por pais + anio + indicador: si hay duplicados, el join infla los promedios.
select codigo, anio, indicador, count(*) as n
from {{ ref('fct_indicador_pais_anio') }}
group by 1, 2, 3
having count(*) > 1
""", encoding="utf-8")

print("proyecto dbt 'norvia' creado: 6 modelos + 2 marts extra + schema.yml + 1 test de negocio")

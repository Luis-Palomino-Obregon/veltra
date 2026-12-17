# Veltra

**Panel en vivo:** https://luis-palomino-obregon.github.io/veltra/

Análisis reproducible de **indicadores de desarrollo de Latinoamérica** con **dbt + DuckDB**, y una
pregunta concreta: *¿dónde está Perú frente al promedio de la región y qué indicador explica la
brecha?*

## Resultado

| indicador | Perú | promedio LATAM | diferencia |
|---|---|---|---|
| PIB per cápita (USD PPP) | 16 079 | 20 308 | **−20,8 %** |
| Población urbana | 85,6 % | 74,9 % | +14,3 % |
| Usuarios de internet | 82,0 % | 78,8 % | +4,0 % |
| Esperanza de vida | 77,7 | 75,7 | +2,6 % |
| Acceso a electricidad | 96,5 % | 97,5 % | −1,0 % |
| Población | 33,8 M | 35,1 M | −3,6 % |

Perú es **11.º de 17** países LATAM en PIB per cápita. La brecha se cerró de −34,7 % (1990) a −18,0 %
(2015) y **se estancó en −20,8 %** desde entonces.

## Estructura

```
datos/                     6 CSV de OWID (source)
seeds/indicadores.csv      semilla larga: pais, codigo, anio, indicador, valor (122 685 filas)
models/staging/
  stg_indicadores.sql      limpieza: ISO3, años 1990-2026, sin nulos → 44 482 filas, 238 países
models/marts/
  dim_pais.sql
  dim_indicador.sql
  fct_indicador_pais_anio.sql
  mart_latam_ultimo.sql        último año disponible por indicador, 17 países
  mart_peru_vs_latam.sql       Perú vs promedio LATAM + diferencia
tests/
  assert_sin_duplicados_pais_anio_indicador.sql
panel.py / panel.html      panel estático autocontenido
INFORME.md                 hallazgos y 3 recomendaciones
perfilar.py                perfil de calidad de las fuentes (fase 1)
```

## Cómo correrlo

```bash
python -m dbt.cli.main build --profiles-dir . --project-dir . --full-refresh
python panel.py            # escribe panel.html
```

Requisitos: `dbt-core`, `dbt-duckdb`, `duckdb`. Corre en CPU, sin servidor y sin coste.

## Pruebas: 7 en verde

- **Genéricas (6):** `not_null` en `codigo`, `anio` y `valor`; `accepted_values` en `anio`
  (1990–2026); `unique` y `not_null` en el indicador del mart.
- **De negocio (1):** `assert_sin_duplicados_pais_anio_indicador` — si hay duplicados, los `join`
  inflarían los promedios.

```
Done. PASS=14 WARN=0 ERROR=0 SKIP=0 TOTAL=14
```

*(El 14 del `PASS` es el total de nodos del build: 1 semilla + 6 modelos + 7 pruebas.)*

## Fuente

**Our World in Data (OWID)**, GRAPHER CSV: `gdp-per-capita-worldbank`, `life-expectancy`,
`population`, `share-of-population-urban`, `share-of-individuals-using-the-internet`,
`share-of-the-population-with-access-to-electricity`.

Se eligió OWID porque la **API del Banco Mundial devolvió HTTP 502** a mitad de la extracción y
`datosabiertos.gob.pe` / OCDS no exponían API utilizable. OWID republica cifras del Banco Mundial y
de la ONU y entrega CSV estables.

## Limitaciones

- Fuente secundaria (OWID republica; no es el dato primario).
- El último año disponible **difiere por indicador** (2023–2025).
- El promedio LATAM es **simple**: Panamá y Honduras pesan igual.
- PIB per cápita PPA no mide distribución ni ingreso disponible.
- 17 países: Venezuela, Cuba y Haití quedan fuera por faltantes en varias series.

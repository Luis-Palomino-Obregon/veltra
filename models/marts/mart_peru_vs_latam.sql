with base as (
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

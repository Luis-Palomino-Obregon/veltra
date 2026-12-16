{{ config(materialized='view') }}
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

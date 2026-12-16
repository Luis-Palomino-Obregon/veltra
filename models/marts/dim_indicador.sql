select
    row_number() over (order by indicador) as indicador_id,
    indicador
from (select distinct indicador from {{ ref('stg_indicadores') }}) t

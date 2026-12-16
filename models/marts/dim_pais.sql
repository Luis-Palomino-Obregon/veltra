select
    codigo,
    any_value(pais) as pais
from {{ ref('stg_indicadores') }}
group by codigo

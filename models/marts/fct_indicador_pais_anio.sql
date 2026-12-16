select
    codigo,
    anio,
    indicador,
    valor
from {{ ref('stg_indicadores') }}

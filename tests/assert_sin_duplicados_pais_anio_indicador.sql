-- Una fila por pais + anio + indicador: si hay duplicados, el join infla los promedios.
select codigo, anio, indicador, count(*) as n
from {{ ref('fct_indicador_pais_anio') }}
group by 1, 2, 3
having count(*) > 1

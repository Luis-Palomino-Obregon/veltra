with latam as (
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

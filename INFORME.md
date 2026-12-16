# Norvia · Perú frente a Latinoamérica
### Informe de hallazgos y recomendaciones · 16 de diciembre de 2026

**Datos:** 6 indicadores de Our World in Data (OWID), 238 países con código ISO3, 44 482 filas
limpias, 1990–2025. Comparación sobre **17 países de Latinoamérica**. Modelo: dbt 1.12.8 sobre DuckDB.

---

## 1 · Qué dicen los datos

| indicador | Perú | promedio LATAM | diferencia |
|---|---|---|---|
| **PIB per cápita (USD PPP)** | 16 079 | 20 308 | **−20,8 %** |
| Población | 33 845 616 | 35 103 365 | −3,6 % |
| Acceso a electricidad | 96,5 % | 97,5 % | **−1,0 %** |
| Esperanza de vida | 77,7 años | 75,7 | **+2,6 %** |
| Usuarios de internet | 82,0 % | 78,8 % | **+4,0 %** |
| Población urbana | 85,6 % | 74,9 % | **+14,3 %** |

**Ranking de PIB per cápita entre los 17:** Perú es **11.º** (Panamá 1.º con 37 516; Honduras 17.º con
6 726). Crecimiento anual compuesto 1990–2024: **2,72 %**.

**La brecha en el tiempo (% por debajo del promedio LATAM):**

| 1990 | 2000 | 2005 | 2010 | 2015 | 2020 | 2025 |
|---|---|---|---|---|---|---|
| −34,7 % | −37,3 % | −32,3 % | −22,5 % | **−18,0 %** | −19,4 % | **−20,8 %** |

Perú cerró **16,7 puntos** de brecha entre 1990 y 2015… y **luego se estancó**: desde 2015 volvió a
−20,8 %.

---

## 2 · Tres recomendaciones

### 1 · El problema no es la cobertura de servicios: es la productividad del ingreso

Perú está **20,8 % por debajo** en ingreso pero **por encima** del promedio en urbanización
(+14,3 %), internet (+4,0 %) y esperanza de vida (+2,6 %). El país ya tiene la infraestructura y el
capital humano urbano; lo que no tiene es el nivel de ingreso que corresponde a ese perfil.

**Recomendación:** orientar la política y la inversión a **productividad y formalización** (capital
por trabajador, tamaño de empresa, formalidad), no a más cobertura, que ya está por encima del
promedio regional.

### 2 · Recuperar la trayectoria de 2005–2015, no solo mantenerla

La brecha cayó de −32,3 % a −18,0 % en esos diez años y desde 2015 **se estancó** (vuelve a −20,8 %).

**Recomendación:** usar 2015 como referencia de ritmo (mejora de ~1,4 puntos por año) y medir cada año
si se retoma esa pendiente, en lugar de celebrar el nivel actual.

### 3 · Electricidad: el único indicador por debajo — y es el más barato de cerrar

El acceso a electricidad está **1 punto por debajo** del promedio (96,5 % vs 97,5 %). Es una brecha
pequeña en puntos pero **afecta al 3,5 % de la población**: es la última milla de la electrificación
rural.

**Recomendación:** priorizar la extensión rural, porque el beneficio marginal de electrificar a los
últimos millones es el más alto del conjunto de indicadores y es un problema acotado.

---

## 3 · Limitaciones (declaradas)

- **Fuente secundaria**: OWID republica cifras del Banco Mundial y de la ONU; no es el dato primario.
- **El último año difiere por indicador** (2023 para población y esperanza de vida, 2024 para
  electricidad, 2025 para PIB, internet y urbanización). El panel usa el último año disponible de cada
  uno; no compara el mismo año para todos.
- **PIB per cápita PPA** no es ingreso disponible ni mide distribución: un promedio esconde la
  desigualdad interna del país.
- **El promedio LATAM es simple, no ponderado por población**: Panamá y Honduras pesan igual.
- **17 países**: el promedio excluye Venezuela, Cuba y Haití por faltas de datos en varias series.

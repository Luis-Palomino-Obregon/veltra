# Veltra · Fase 3 · Panel, informe y README

**16 de diciembre de 2026**

## Qué se hizo

| Archivo | Qué es |
|---|---|
| `panel.py` → `panel.html` | Panel estático: KPIs, Perú vs LATAM con barras de diferencia y serie 1990–2025 en SVG |
| `INFORME.md` | Hallazgos + **3 recomendaciones** + limitaciones declaradas |
| `README.md` | Descripción del repo, cómo correrlo, pruebas, fuente y límites |
| `capturas/panel_veltra.png` | Captura del panel |

## El hallazgo que sostiene el informe

| | |
|---|---|
| Perú en PIB per cápita | **11.º de 17** países LATAM |
| Brecha 1990 | −34,7 % |
| Brecha 2015 | **−18,0 %** (mínimo) |
| Brecha 2025 | **−20,8 %** (estancada desde 2015) |
| Crecimiento anual compuesto 1990–2024 | 2,72 % |

## Las 3 recomendaciones

1. **El cuello de botella no es la cobertura, es la productividad.** Perú está 20,8 % por debajo en
   ingreso y por encima en urbanización (+14,3 %), internet (+4,0 %) y esperanza de vida (+2,6 %).
2. **Recuperar la pendiente 2005–2015** (~1,4 puntos de brecha por año), no solo mantener el nivel.
3. **Electricidad: −1,0 %**, el único indicador por debajo → última milla rural (3,5 % sin acceso).

## Pruebas y verificación

- `dbt build`: **PASS=14 WARN=0 ERROR=0**
- Perfil de la fuente: 6 CSV, 122 685 filas; el perfil detectó años imposibles (0, 1543) y agregados
  (World, regiones) que el staging filtra con ISO3 y rango 1990–2026.
- Verificación cruzada: la cifra de Perú (16 079) y el promedio LATAM (20 308) salen del mismo mart
  que alimenta el panel.

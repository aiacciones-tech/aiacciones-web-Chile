# Qatar AI Stocks: interpretación en los vídeos de resultados por empresa

Desde el 28-nov-2026 (Daniel: "dale más interpretación") los vídeos de resultados trimestrales de las empresas de la QSE no solo dan cifras:
explican si el resultado fue mejor o peor, qué lo movió, cómo está valorada la acción frente a su sector y qué riesgos hay.
Aplica desde la próxima temporada de resultados (la rutina está en pausa hasta enero de 2027).

- El generador (`make_qa.py`), el README con los pasos y las reglas de interpretación viven en la carpeta del proyecto
  `qatar-ai-stocks/pipeline/` (sección "Interpretación" del README). Escenas nuevas: `lectura`, `valoracion` y puntos con `tono`.
- Este directorio solo aporta los datos de valoración: `valoracion-qatar.py` pide a TradingView precio, PER, P/VC, dividendo y sorpresa
  frente al consenso de todas las acciones de la QSE, y calcula la mediana de cada sector (`sectores-qatar.json`) y del mercado.
  Lo ejecuta `.github/workflows/valoracion-resultados-qatar.yml` (domingo a jueves 14:40 Doha, o a mano) y deja `valoracion-qatar.json`
  en la rama `datos-resultados-qatar`.
- `sectores-qatar.json` solo lista empresas cuyo sector QSE es seguro. Si falta una del calendario, compruébala en qe.com.qa y añádela;
  mientras tanto se compara con la mediana del mercado.
- Nunca recomendaciones: "أعلى/أقل من متوسط القطاع" sí; "رخيص", "فرصة", "نوصي" no.

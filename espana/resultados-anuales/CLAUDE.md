# Resultados anuales 2026 del IBEX 35 (temporada de enero-marzo de 2027) · AIAcciones España

Preparado el 5-dic-2026 (Daniel aprobó «preparar ya la temporada de resultados anuales»). Prevalece sobre el texto de las tareas programadas
de resultados donde difieran. Las estadísticas del canal (5-dic-2026) dicen que los vídeos de resultados por empresa y sus Shorts son lo que
mejor funciona, sobre todo por búsquedas con el **nombre de la empresa**: Iberdrola 116 vistas, ACS 96; Shorts de ACS 139, Grifols 136, Repsol 112.

## Periodo y nombres
- Código del periodo: **`FY26`**. Carpeta `cola-es/<id>-FY26` y `<id>-FY26-short`; archivos `*-FY26.*` (`encolar.sh <id> FY26`).
  La lista de reproducción sale sola: «Resultados anuales 2026 del IBEX 35» (`scripts/canal-espana.py`), además de la de cada empresa.
- Calendario: `calendario-FY26.json` (esta carpeta). `fecha_2025` es solo la referencia del año pasado (Estrategias de Inversión, 14-ene-2026):
  **nunca** se publica como fecha de este año. Cuando una empresa confirme su fecha (CNMV, web de inversores o prensa), rellena `fecha`,
  `estado: "Confirmada"` y la fuente. Revisa las fechas cada lunes desde el 4-ene-2027. Las primeras, el año pasado: Bankinter (22-ene),
  CaixaBank (30-ene), Unicaja, Santander, BBVA (3-5 feb). Inditex cierra su ejercicio el 31-ene: presenta en marzo.

## Título y miniatura (lo que más tráfico trae es la búsqueda)
- El título **empieza por el nombre de la empresa y «resultados 2026»**, y luego la cifra clave:
  «Iberdrola resultados 2026: beneficio +X % y dividendo de Y € | Guía 2027». Máx. 100 caracteres; la cifra en los primeros 60.
- Short: «<Empresa> resultados 2026: <cifra clave> #Shorts».
- Miniatura: nombre de la empresa grande, «RESULTADOS 2026» y la cifra (mismo estilo que 3T26). Título B y miniatura B como en 3T26.

## Qué cambia frente a un trimestre
1. **Año completo frente a 2025** (ventas, EBITDA, beneficio neto, beneficio ajustado/ordinario, BPA). Si hay plusvalías o partidas
   puntuales, dilo y da el ajustado.
2. **Cuarto trimestre aislado** = año − nueve meses (márcalo «calculado»; los nueve meses están en nuestras fichas y vídeos 3T26).
3. **Dividendo con cargo a 2026**: el total del año (a cuenta + complementario), la fecha y si cambia la política. Añádelo a `espana/dividendos.py`
   solo con fecha y fuente de la empresa.
4. **Guía 2027 y plan estratégico** (muchas empresas presentan plan o «Capital Markets Day» con las cuentas anuales): objetivos tal cual
   los da la empresa, con fuente; nunca previsiones propias.
5. **Cumplió o no la guía de 2026** que dio la propia empresa (está en los vídeos 3T26/1S26).
6. Deuda, caja y, en bancos, ROTE, eficiencia, morosidad, CET1 y remuneración total al accionista (dividendo + recompras).
7. Próximo informe: 1T 2027 (fecha confirmada o «estimada»).

La conclusión va en los primeros 15 s (como en 3T26: el dato y si mejoró o empeoró). Resto de reglas iguales: cifras con fuente, cálculos
propios «calculado», nada de recomendaciones, precios objetivo ni «cara/barata»; LinkedIn con el Short como vídeo nativo (regla permanente);
límite de ~10 subidas de YouTube en 24 h (el diario usa 2-3): en días con muchas empresas, prioriza IBEX 35 por capitalización y deja el resto
para la mañana siguiente.

## Antes de empezar la temporada (primera semana de enero de 2027)
- Las tareas programadas de resultados (las de 3T26: 00:00 y 10:55 Madrid) usan el periodo 3T26: hay que pasarlas a FY26 con el visto
  bueno de Daniel (pregúntale en el hilo «Hacer crecer el canal de YouTube» o en el de la web).
- La web (`espana/build.py`, `resumen_hechos.py`) lee `datos/calendario-3T26.json`: cambiarla a este calendario cuando haya fechas confirmadas.

## Afiliados dentro del vídeo (Daniel, 6-dic-2026)
Lee la sección «Regla permanente: enlace a la página de herramientas» de `espana/crecimiento-youtube.md`. En resumen: en la escena de
valoración di brevemente «los múltiplos vienen de Stock Analysis» (solo si salen de ahí) y pon `"herramienta": "Múltiplos: Stock Analysis"`
en el short.json. Cierra la voz final, antes del aviso, con una sola invitación: «Los múltiplos de este análisis vienen de Stock Analysis; tienes el enlace en la descripción». Ninguna otra fuente se nombra como herramienta en la voz, y nunca suena a recomendación.

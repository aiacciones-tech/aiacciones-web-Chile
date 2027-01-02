# Short semanal «Dividendi della settimana» (@aiazioniitalia)

Daniel (22-dic-2026): publicar sin pedirle permiso. **Cada domingo, publicado entre las 12:00 y las 14:00 de Roma**, automático. Lo lanza la tarea
programada «Dividendi della settimana (Italia)». Si en la semana que empieza (lunes a viernes) no hay ningún pago verificado en dos fuentes,
**no se publica** y se avisa a Daniel en una línea. Los dividendos italianos se concentran en abril-mayo (saldo) y noviembre (acconto): habrá
muchas semanas vacías.

## Contenido
- Solo acciones del FTSE MIB primero, después otras de Euronext Milan si hacen falta. En Borsa Italiana: *stacco* (normalmente lunes),
  *record date* (día hábil siguiente) y *pagamento* (normalmente miércoles).
- `short.json` con `"plantilla": "dividendi"`, `"rango"` («22-26 MAG»), `"semana"` («25 maggio 2026»), `"fuente"`. Escenas:
  1. `gancho`: `top` (la empresa más grande que paga), `n_mas`, `foto`; voz (arranque directo, 27-dic-2026, ≤ 7 s) con
     el importe primero: «[Importe] euro per azione: questa settimana [top] paga il dividendo, e con lei altre [N] società di Piazza Affari.»
     Luca se presenta como IA en el cierre, no al inicio.
  2. `pago`, una por empresa: `dia` («mer 27 mag»), `nombre`, `ticker`, `montos` [{`lab`: «Saldo»/«Acconto»/«Straordinario», `v`: «0,37 €»}],
     `nota`, `stacco`, `record`, `pago`, `src`, `foto`.
  3. `lista` «Già annunciati» (próximas semanas) y/o «Già pagati» (semana anterior), máx. 4 filas (`nombre`, `det`, `monto`, `foto`).
  4. `fin`: «Sono Luca, presentatore con IA di AI Azioni Italia. Sono dati, non una raccomandazione. Iscriviti per i dividendi di ogni
     settimana.» Total 35-50 s; voz de cada escena de pago ≤ 7 s.
- Importes brutos por acción, en formato italiano. En la voz, en letras. Sin rentabilidad ni «sei ancora in tempo».
- Fuentes (dos por dato): Borsa Italiana (calendario dividendi / avvisi), comunicados de la empresa, Teleborsa, Il Sole 24 Ore, Milano Finanza,
  Soldionline, Borsa & Finanza. Lo no verificado va a `verificacion.fuera`.
- `youtube.description`: como la del diario (fuentes, crédito de cada foto, frase de Luca IA, aviso legal) y, antes de la frase de Luca, el
  bloque «Strumenti e pubblicità» + «Pubblicità: …» de `italia/CLAUDE.md` (obligatorio; texto vigente desde el 30-dic-2026; nunca mencionar AvaTrade).

## Pasos
1. Carpeta `italia/shorts/dividendi-<lunes>/` (AAAA-MM-DD). Preview: `AUD=<scratch> python3 italia/shorts/make_dividendi_it.py <json> preview`.
2. Commit y push a `claude/italia-arranque`; entre las 12:00 y las 14:00 de Roma, `git push origin HEAD:refs/heads/publicar-it-dividendi-<lunes>`.
3. Comprueba el run y pasa el enlace a Daniel.

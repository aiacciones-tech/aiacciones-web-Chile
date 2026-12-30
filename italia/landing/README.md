# Landing de herramientas de AI Azioni Italia — https://aiacciones.es/italia/

Página de conversión del canal (enlaces de afiliado de TradingView y anuncio de AvaTrade), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 22-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `italia/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `italia/landing/landing.py` → arma `italia/landing/web/` (no se commitea) |
| Logo del canal (copia reducida de la marca; sin banner: no tenemos el oficial de TradingView en italiano) | `italia/landing/assets/` |
| Publicación | `.github/workflows/landing-italia.yml` → rama `landing-italia-publicada` → `https://aiacciones.es/italia/actualizar.php` |
| Copia de `actualizar.php` | `italia/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `italia/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 italia/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-italia.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`) y **AvaTrade** (AvaPartner, `affid=241033`, `affsub1=ITALIA`; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad.
- AvaTrade (bróker de CFD, no herramienta): arriba, marcado «Pubblicità»; aviso de riesgo oficial en italiano y 18+ **encima y debajo** de la publicidad. Para Italia atiende AVA Trade EU Ltd (Central Bank of Ireland, C53877). No copiar datos legales de otros canales.
- El porcentaje de cuentas que pierden dinero cambia: actualizar `avatrade.porcentaje` y `textos.ava_alt`, y comprobar que coincide con el que llevan escrito el banner y el vídeo (el vídeo 37621 dice 63 % y el banner 66 %).
- Banner alojado en `assets/` y vídeo solo tras pulsar «Carica il video»: al abrir la página no hay peticiones a AvaPartner. Si eso cambia, hay que reescribir la página de privacidad y pedir consentimiento antes.
- El vídeo es cuadrado (360×360). `avatrade.video_marco`: `400x225` (entero, encogido) o `cuadrado`. Sin `avatrade.enlace` no sale la sección; sin `avatrade.video`, sale sin vídeo (así está desde el 30-dic-2026, por decisión de Daniel).
- AvaTrade **no** se menciona en los vídeos de análisis. Nada de «facile», «sicuro», «il migliore» ni promesas de ganancias.
- El CSS lleva su versión en la URL (`styles.css?v=…`), para que el navegador descargue los estilos nuevos.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/italia/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

Aviso que la acompaña (desde el 30-dic-2026, con AvaTrade en la página): «Pubblicità: la pagina contiene link di affiliazione. Se sottoscrivi un piano a pagamento o apri un conto, possiamo ricevere una commissione. Sono dati, non una raccomandazione.»

En el vídeo, la herramienta se menciona solo si el dato salió de ahí, y nunca como recomendación (Daniel, 22-dic-2026).

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `italia/` y subir ahí `italia/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/italia/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/italia» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `italia/`.

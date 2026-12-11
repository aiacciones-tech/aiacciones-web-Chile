# Landing de herramientas de UAE Stocks & Dividends — https://uaedividends.aiacciones.es

Página de conversión del canal (enlaces de afiliado de TradingView), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `uaeen/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `uaeen/landing/landing.py` → arma `uaeen/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `uaeen/landing/assets/` |
| Publicación | `.github/workflows/landing-UAEEN.yml` → rama `landing-uaedividends-publicada` → `https://uaedividends.aiacciones.es/actualizar.php` |
| Copia de `actualizar.php` | `uaeen/landing/actualizar.php` (se sube una sola vez a mano a la carpeta del subdominio) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 uaeen/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-UAEEN.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`) y **Stock Analysis** (`ref=danielES`), con `rel="sponsored"` y el aviso de publicidad.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://uaedividends.aiacciones.es/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. En el panel del hosting, crear el subdominio `uaedividends.aiacciones.es` con su propia carpeta y activar su certificado SSL.
2. Subir `uaeen/landing/actualizar.php` a esa carpeta y abrir `https://uaedividends.aiacciones.es/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing uaedividends.aiacciones.es» > Run workflow.

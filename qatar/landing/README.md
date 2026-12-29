# Landing de herramientas de Qatar AI Stocks — https://aiacciones.es/qatar/

Página de conversión del canal (enlaces de afiliado de TradingView), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `qatar/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `qatar/landing/landing.py` → arma `qatar/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `qatar/landing/assets/` |
| Publicación | `.github/workflows/landing-qatar.yml` → rama `landing-qatar-publicada` → `https://aiacciones.es/qatar//actualizar.php` |
| Copia de `actualizar.php` | `qatar/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `qatar/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 qatar/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-qatar.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`) y **Stock Analysis** (`ref=danielES`), con `rel="sponsored"` y el aviso de publicidad.
- **AvaTrade** (desde el 29-dic-2026, pedido de Daniel): sección propia con los banners de avapartner (`affid=241033`, `affsub1=QATAR`) en `config.json` > `avatrade`.
  Las imágenes se cargan desde `tracking.avapartner.com` (lo cuenta la página de privacidad). Es un bróker de CFD: la sección lleva siempre el
  aviso de riesgo (`av_riesgo`) y el de que no está autorizada en Qatar (`av_regulacion`). Banners nuevos: añadir `{click, img}` a `avatrade.banners`.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/qatar/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `qatar/` y subir ahí `qatar/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/qatar/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/qatar» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `qatar/`.

# Landing de herramientas de AI Stocks UAE — https://aiacciones.es/uae/

Página de conversión del canal (enlaces de afiliado de TradingView), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `eau/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `eau/landing/landing.py` → arma `eau/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `eau/landing/assets/` |
| Publicación | `.github/workflows/landing-eau.yml` → rama `landing-uae-publicada` → `https://aiacciones.es/uae//actualizar.php` |
| Copia de `actualizar.php` | `eau/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `uae/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 eau/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-eau.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`) y **Stock Analysis** (`ref=danielES`), con `rel="sponsored"` y el aviso de publicidad.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `uae/` y subir ahí `eau/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/uae/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/uae» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `uae/`.

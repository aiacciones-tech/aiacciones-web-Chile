# Landing de herramientas de Bahrain AI Stocks — https://aiacciones.es/bahrain/

Página de conversión del canal (diseño azul marino y rojo desde el 29-dic-2026; sección AvaTrade desde el mismo día con el vídeo oficial de AvaPartner, `affsub1=BAHAREIN`, que solo se carga al pulsar play para no poner cookies de terceros; más banners o enlace de clic van en `avatrade` de config.json) (enlaces de afiliado de TradingView), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `bahrain/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `bahrain/landing/landing.py` → arma `bahrain/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `bahrain/landing/assets/` |
| Publicación | `.github/workflows/landing-bahrain.yml` → rama `landing-bahrain-publicada` → `https://aiacciones.es/bahrain//actualizar.php` |
| Copia de `actualizar.php` | `bahrain/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `bahrain/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 bahrain/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-bahrain.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **AvaTrade** (affid 241033, siempre con su aviso de riesgo CFD), **TradingView** (`aff_id=1176842`) y **Stock Analysis** (`ref=danielES`), con `rel="sponsored"` y el aviso de publicidad.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/bahrain/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `bahrain/` y subir ahí `bahrain/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/bahrain/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/bahrain» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `bahrain/`.

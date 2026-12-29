# Landing de herramientas de Saudi Arabia AI Stocks — https://aiacciones.es/saudi/

Página de conversión del canal (enlaces de afiliado de TradingView), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `saudi/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `saudi/landing/landing.py` → arma `saudi/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `saudi/landing/assets/` |
| Publicación | `.github/workflows/landing-saudi.yml` → rama `landing-saudi-publicada` → `https://aiacciones.es/saudi//actualizar.php` |
| Copia de `actualizar.php` | `saudi/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `saudi/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 saudi/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-saudi.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`) **Stock Analysis** (`ref=danielES`) y **AvaTrade** (banners oficiales de AvaPartner, `affid=241033`, `affsub1=SAUDI`; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad.
- AvaTrade (bróker de CFD, no herramienta): sección marcada «إعلان», aviso de riesgo de AvaPartner en negrita junto a los banners, explicar que son CFD (no se compra el activo), +18, que AvaTrade no tiene licencia de la CMA saudí y enlace al PDF de riesgos. Nada de «fácil», «seguro», «sin experiencia», «el mejor» ni promesas de ganancias (guía de marketing de AvaPartner). Los banners se cargan desde tracking.avapartner.com: la página de privacidad lo cuenta.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/saudi/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `saudi/` y subir ahí `saudi/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/saudi/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/saudi» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `saudi/`.

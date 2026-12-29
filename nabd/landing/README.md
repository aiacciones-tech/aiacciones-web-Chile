# Landing de herramientas de Nabd Wall Street — https://aiacciones.es/nabd/

Página de conversión del canal (enlaces de afiliado de TradingView y Stock Analysis, y el anuncio de AvaTrade), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `nabd/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `nabd/landing/landing.py` → arma `nabd/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `nabd/landing/assets/` |
| Publicación | `.github/workflows/landing-Nabd.yml` → rama `landing-nabd-publicada` → `https://aiacciones.es/nabd//actualizar.php` |
| Copia de `actualizar.php` | `nabd/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `nabd/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 nabd/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-Nabd.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`), **Stock Analysis** (`ref=danielES`) y **AvaTrade** (AvaPartner `affid=241033`, `affsub1=GLOBALWSARABIC`, banner 38037 y vídeo 38459; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad. No reutilizar el enlace ni el vídeo de `saudi/`.
- AvaTrade (bróker de CFD, no herramienta) va primero, marcado «إعلان»: aviso de riesgo encima y debajo, +18, explicar que con un CFD no se compra la acción ni el índice, que no acepta residentes de EE. UU. y que sus licencias (Irlanda, Chipre, ASIC, FSCA, ADGM/FSRA, BVI…) no valen para el país del visitante. Banner cuadrado alojado en `assets/` (las imágenes de AvaPartner no cargan desde fuera); el vídeo es un iframe de `tracking.avapartner.com` (lo cuenta la página de privacidad). Nada de «fácil», «seguro», «sin experiencia», «el mejor» ni promesas de ganancias.
- **Nunca** mencionar AvaTrade en los vídeos de análisis del canal ni en sus guiones (Daniel, 29-dic-2026).
- Caché: `landing.py` pone `styles.css?v=<hash del CSS>`, así cada cambio de estilos se descarga de nuevo.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/nabd/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `nabd/` y subir ahí `nabd/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/nabd/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/nabd» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `nabd/`.

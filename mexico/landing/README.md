# Landing de herramientas de AI Acciones México — https://aiacciones.es/mexico/

Página de conversión del canal (enlaces de afiliado de TradingView y anuncio de AvaTrade), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `mexico/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `mexico/landing/landing.py` → arma `mexico/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `mexico/landing/assets/` |
| Publicación | `.github/workflows/landing-mexico.yml` → rama `landing-mexico-publicada` → `https://aiacciones.es/mexico//actualizar.php` |
| Copia de `actualizar.php` | `mexico/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `mexico/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 mexico/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-mexico.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`), **Stock Analysis** (`ref=danielES`) y **AvaTrade** (AvaPartner `affid=241033`, `affsub1=MEXICO`, banner 37453 y video 37595; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad.
- AvaTrade (bróker de CFD, no herramienta) va arriba, marcado «Publicidad»: aviso de riesgo y +18 encima y debajo, un solo banner cuadrado (en `assets/`; las imágenes de AvaPartner no cargan desde fuera), botón con el mismo enlace
  y video a 400×225, más pequeño en móvil. El aviso son frases literales de la declaración de riesgos en español de Ava Trade Markets Ltd (BVI): no traducir el de otros canales. Nada de «fácil», «seguro», «sin experiencia», «el mejor» ni promesas (guía de AvaPartner).
- México: AvaTrade no nombra a la CNBV entre sus reguladores. Entidad (`ava_entidad`) según fuentes públicas a 29-dic-2026; revisar si cambia. **Nunca** mencionar AvaTrade en los videos de análisis del canal.
- Si en `config.json` falta `avatrade.enlace`, `video` o `riesgo_pdf`, `landing.py` falla a propósito y no se publica.
- Caché: la URL de `styles.css` lleva `?v=<hash>`, así el navegador baja los estilos nuevos en cada cambio.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/mexico/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `mexico/` y subir ahí `mexico/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/mexico/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/mexico» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `mexico/`.

# Landing de herramientas de AI Stocks UAE — https://aiacciones.es/uae/

Página de conversión del canal (enlaces de afiliado de TradingView y, desde el 29-dic-2026, anuncio de AvaTrade), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `eau/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `eau/landing/landing.py` → arma `eau/landing/web/` (no se commitea) |
| Banners de TradingView y banner cuadrado de AvaTrade (alojado aquí: las imágenes de AvaPartner no cargan fuera) | `eau/landing/assets/` |
| Publicación | `.github/workflows/landing-eau.yml` → rama `landing-uae-publicada` → `https://aiacciones.es/uae//actualizar.php` |
| Copia de `actualizar.php` | `eau/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `uae/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 eau/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-eau.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`), **Stock Analysis** (`ref=danielES`) y **AvaTrade** (enlace de AvaPartner propio de EAU; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad.
- AvaTrade (bróker de CFD): arriba, marcado «إعلان»; aviso de riesgo encima y debajo de la publicidad, CFD explicados, +18 y la entidad que atiende EAU
  (`ava_entidad`: Ava Trade Middle East Ltd, FSRA de ADGM, 190018, según fuentes públicas a 29-dic-2026; revisar si cambia). Solo el banner cuadrado
  y un botón, los dos con el enlace de afiliado; vídeo de AvaPartner centrado a 400×225 (más pequeño en móvil). Nada de «fácil», «seguro», «el mejor» ni promesas.
  **No se menciona AvaTrade en los vídeos de análisis del canal.** No copiar enlace, vídeo ni datos legales de Arabia Saudí.
- Si en `config.json` falta `avatrade.enlace`, `imagen` o `video`, `landing.py` falla a propósito y el workflow no publica. Vista previa: `VISTA_PREVIA=1 python3 eau/landing/landing.py`.
- La URL de `styles.css` lleva `?v=<hash>` del CSS, así el navegador baja los estilos nuevos en cada cambio.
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

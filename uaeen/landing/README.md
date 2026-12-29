# Landing de herramientas de UAE Stocks & Dividends — https://aiacciones.es/uaedividends/

Página de conversión del canal (enlaces de afiliado de TradingView y anuncio de AvaTrade), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `uaeen/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `uaeen/landing/landing.py` → arma `uaeen/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `uaeen/landing/assets/` |
| Publicación | `.github/workflows/landing-UAEEN.yml` → rama `landing-uaedividends-publicada` → `https://aiacciones.es/uaedividends//actualizar.php` |
| Copia de `actualizar.php` | `uaeen/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `uaedividends/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 uaeen/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-UAEEN.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`), **Stock Analysis** (`ref=danielES`) y **AvaTrade** (enlace de AvaPartner propio de este canal; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad.
- AvaTrade (bróker de CFD): arriba, marcado «Advertisement»; aviso de riesgo y +18 encima y debajo. Solo el banner cuadrado (en `assets/`) y un botón,
  con el mismo enlace; vídeo a 400×225, más pequeño en móvil. **No se menciona en los vídeos de análisis.** No copiar enlace, vídeo ni datos legales de `saudi/` ni de `eau/`.
- AvaTrade se publicó el 29-dic-2026 por decisión de Daniel, informado de los riesgos. AvaPartner acepta clientes de EAU; falta que confirme por escrito si un afiliado sin licencia puede captarlos. Riesgos: ley federal 33/2025
  (promoción sin licencia de la CMA, también desde fuera de EAU) y COBS de ADGM (referidos de minoristas pagados a personas no reguladas).
- Si falta `avatrade.enlace`, `imagen` o `video`, `landing.py` falla a propósito y no se publica. Vista previa: `VISTA_PREVIA=1 python3 uaeen/landing/landing.py`.
- La URL de `styles.css` lleva `?v=<hash>`: el navegador baja los estilos nuevos en cada cambio.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/uaedividends/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `uaedividends/` y subir ahí `uaeen/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/uaedividends/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/uaedividends» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `uaedividends/`.

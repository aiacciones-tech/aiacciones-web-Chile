# Landing de herramientas de AI Azioni Italia — https://aiacciones.es/italia/

Página de conversión del canal (enlaces de afiliado de TradingView), con su aviso legal y su página de privacidad,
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
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`), con `rel="sponsored"` y el aviso de publicidad.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/italia/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

Aviso que la acompaña: «Link di affiliazione (pubblicità): se sottoscrivi un piano a pagamento, possiamo ricevere una commissione, senza costi aggiuntivi per te. Sono dati, non una raccomandazione.»

En el vídeo, la herramienta se menciona solo si el dato salió de ahí, y nunca como recomendación (Daniel, 22-dic-2026).

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `italia/` y subir ahí `italia/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/italia/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/italia» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `italia/`.

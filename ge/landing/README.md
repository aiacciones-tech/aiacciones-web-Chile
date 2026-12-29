# Landing de herramientas de Wall Street auf Deutsch — https://aiacciones.es/wallstreet/

Página de conversión del canal (enlaces de afiliado de TradingView y Stock Analysis), con su aviso legal y su página de privacidad,
en el idioma del canal. Daniel, 11-dic-2026. Es **solo de este canal**: no depende de aiacciones.es ni de las landings de los otros canales.

| Pieza | Dónde |
|---|---|
| Textos, enlaces y datos del titular | `ge/landing/config.json` |
| Generador (biblioteca estándar, sin dependencias) | `ge/landing/landing.py` → arma `ge/landing/web/` (no se commitea) |
| Banners de TradingView en el idioma del canal | `ge/landing/assets/` |
| Publicación | `.github/workflows/landing-GE.yml` → rama `landing-wallstreet-publicada` → `https://aiacciones.es/wallstreet//actualizar.php` |
| Copia de `actualizar.php` | `ge/landing/actualizar.php` (se sube una sola vez a mano a la carpeta `wallstreet/` de aiacciones.es) |

## Cambiar la landing
1. Edita `config.json` (los textos admiten HTML sencillo) y comprueba con `python3 ge/landing/landing.py`.
2. Fusiona en `main`: el workflow `landing-GE.yml` la publica solo. No toques `espana/` ni las carpetas `landing/` de otros canales.

## Reglas
- Solo enlaces de afiliado de **TradingView** (`aff_id=1176842`), **Stock Analysis** (`ref=danielES`) y **AvaTrade** (AvaPartner, `affid=241033`, `affsub1=GLOBALWSGERMAN`, banner F1 (antes 38045) y vídeo 38461; Daniel, 29-dic-2026), con `rel="sponsored"` y el aviso de publicidad.
- AvaTrade (bróker de CFD, no herramienta) va arriba, marcado «Anzeige». Para DE/AT atiende **AVA Trade EU Ltd** (Central Bank of Ireland, C53877). Aviso ESMA oficial en alemán con el porcentaje de cuentas minoristas que pierden dinero
  **encima y debajo** de la publicidad, en negrita, +18. El porcentaje cambia cada trimestre: cámbialo en `avatrade.porcentaje` y en `textos.ava_riesgo` a la vez (fuente y fecha en `porcentaje_fuente`).
  Suiza: AvaTrade no tiene licencia de la FINMA (lo dice la página). Nada de «fácil», «seguro», «sin experiencia», «el mejor» ni promesas de ganancias (guía de AvaPartner).
- Banner de AvaTrade: solo el cuadrado, alojado en `assets/` (las imágenes de tracking.avapartner.com no cargan fuera). Sin `avatrade.enlace` la sección no sale.
- Vídeo de AvaTrade con **dos clics**: el iframe de AvaPartner solo se carga al pulsar «Video laden» (§ 25 TDDDG). Sin clic, la página no hace ninguna petición a terceros.
- AvaTrade **no** se menciona dentro de los vídeos de análisis del canal.
- Caché: `styles.css?v=<hash>` y `video.js?v=<hash>` cambian solos con cada cambio de contenido.
- Nunca tono de recomendación de inversión, ni descuentos, ni «la mejor plataforma». Mantén los avisos de riesgo.
- Sin Analytics: la página no pone cookies. Si algún día se rellena `ga_id` en config.json, sale un aviso de cookies,
  pero **antes** hay que reescribir la sección de datos de `textos.privacidad.html` para contar Google Analytics.

## En los vídeos del canal
Línea para la descripción (con UTM): `https://aiacciones.es/wallstreet/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`

Desde el 11-dic-2026 la ponen solos, con el aviso «*Affiliate-Link (Werbung)», todos los generadores de descripciones del canal:
`ge/diario/gen_meta.py` (Tagesbericht y Shorts 1-3), `ge/dax/meta_dax.py`, `ge/serie20/meta_episodio.py`, `ge/educativo/meta_leccion.py`
y `ge/calendario/meta_calendario.py`. El texto está en `HERRAMIENTAS` de `ge/diario/comun.py` (copiado en `meta_dax.py` y `meta_calendario.py`).
Los vídeos ya publicados no se tocan. En el vídeo, TradingView solo se nombra si el dato salió de ahí, como fuente, nunca como recomendación.

## Puesta en marcha (una vez, la hace Daniel)
1. Por FTP, dentro de la carpeta de aiacciones.es, crear la carpeta `wallstreet/` y subir ahí `ge/landing/actualizar.php`.
2. Abrir `https://aiacciones.es/wallstreet/actualizar.php?check=1` (debe decir LISTO).
3. En GitHub, Actions > «Publicar landing aiacciones.es/wallstreet» > Run workflow.

Va en una carpeta de aiacciones.es (11-dic-2026: el SSL de los subdominios era caro). El despliegue de aiacciones.es no la toca
(su actualizar.php solo escribe los archivos de espana/web/ y nunca borra), y esta landing solo escribe en `wallstreet/`.

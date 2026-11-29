# Apoyo Beta · apoyobeta.com

Sitio estático servido con Cloudflare Pages desde este repositorio (rama `main`).

- Todo el HTML **se genera**: inicio (`/`, `/en/`) y 8 servicios por idioma (`/servicios/…`, `/en/services/…`). No lo edites a mano.
- Textos: `_fuente/es.json`, `_fuente/en.json`, `_fuente/servicios.json` y `_fuente/productos.json`. Estructura: `_fuente/plantilla.html`, `_fuente/servicio.html` y las partes `_encabezado.html` y `_pie.html`.
- Después de cambiar algo: `python _fuente/build.py`, revisa y sube.
- Estilos en `assets/css/site.css`; formulario → WhatsApp en `assets/js/site.js` (número en `WA_NUMBER`).
- Imágenes: piezas de las redes de Apoyo Beta hechas con IA (se avisa en el sitio).

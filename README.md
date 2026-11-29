# Apoyo Beta · apoyobeta.com

Sitio estático servido con Cloudflare Pages desde este repositorio (rama `main`).

- `index.html` (español) y `en/index.html` (inglés) **se generan**: no los edites a mano.
- Textos: `_fuente/es.json` y `_fuente/en.json`. Estructura: `_fuente/plantilla.html`.
- Después de cambiar algo: `python _fuente/build.py`, revisa y sube.
- Estilos en `assets/css/site.css`; formulario → WhatsApp en `assets/js/site.js` (número en `WA_NUMBER`).
- Imágenes: piezas de las redes de Apoyo Beta hechas con IA (se avisa en el sitio).

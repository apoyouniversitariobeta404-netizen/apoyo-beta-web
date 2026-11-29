# Apoyo Beta · apoyobeta.com

Sitio estático servido con Cloudflare Pages desde este repositorio (rama `main`).

- Todo el HTML **se genera** (32 páginas): inicio, 7 páginas (`/servicios/`, `/como-trabajamos/`, `/beta-y-celeste/`, `/productos/`, `/redes/`, `/preguntas/`, `/contacto/`) y 8 servicios, en español y en `/en/`. No lo edites a mano.
- Cada página tiene su imagen para compartir en `og/` (se crea sola) y botones para compartir en redes.
- Textos: `_fuente/es.json`, `_fuente/en.json`, `_fuente/servicios.json`, `_fuente/paginas.json`, `_fuente/productos.json` y `_fuente/reels.json`. Estructura: `_fuente/plantilla.html`, `_fuente/servicio.html` y las partes `_encabezado.html` y `_pie.html`.
- Después de cambiar algo: `python _fuente/build.py`, revisa y sube.
- Estilos en `assets/css/site.css`; formulario → WhatsApp en `assets/js/site.js` (número en `WA_NUMBER`).
- Imágenes: piezas de las redes de Apoyo Beta hechas con IA (se avisa en el sitio).

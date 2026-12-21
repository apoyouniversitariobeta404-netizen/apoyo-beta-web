# Auditoría SEO — apoyobeta.com — 2026-12-21

Copia previa: rama `copia-antes-auditoria-seo-2026-12-21` (desde 5d0803c).
Sin promesas de posición: esto es lo medido y lo ejecutado gratis.

## Ya estaba bien (verificado)

- 34 URLs en sitemap.xml (ES+EN, 8 servicios x2), robots.txt permite todo y declara el sitemap.
- Títulos/meta/canonical www/hreflang es-en-x-default/OG/Twitter en las páginas revisadas.
- Schema válido: LocalBusiness (ProfessionalService) + Organization en inicio; FAQPage + BreadcrumbList en /preguntas/ (0 errores). Solo falta opcional priceRange; dirección sin calle/CP/geo/horario.
- PageSpeed móvil inicio: 99 rendimiento, LCP 1.5 s, CLS 0, SEO 100. Sin datos CrUX (poco tráfico): no hay CWV de campo todavía.
- Enlaces internos: menú, pie con los 8 servicios, breadcrumbs, servicios relacionados.
- Google Business: existe, 5.0 con 6 reseñas, publicaciones activas. Apple Maps: existe sin reclamar. Bing Webmaster: sitio ya agregado (2 clics, 63 impresiones).
- GA4 instalado (G-VND07BRSL2).

## Ejecutado hoy

1. Redirecciones en el worker: apex/http -> https://www (301) y URLs viejas indexadas que daban 404 -> página nueva (/marketing-digital/, /aplicaciones-a-medida, /preguntas-frecuentes, /chatbots-ia, /extensiones, /balancea, /images, /elementor-*). /recursos 302 temporal hasta decidir blog. OJO: crear `_redirects` rompe el build de Workers; no usarlo.
2. 404.html propia con enlaces internos + not_found_handling en wrangler.jsonc.
3. llms.txt con servicios y contacto.
4. Search Console: propiedad https://www.apoyobeta.com/ verificada (archivo google9265c2dbfcdbce05.html, no borrar), sitemap enviado OK, indexación solicitada para inicio y /servicios/perfil-de-google/ (ambas ya indexadas). Informe de páginas aún procesando.
5. Bing Webmaster (cuenta apoyouniversitariobeta404@gmail.com): sitemap www enviado; antes solo había 2 sitemaps con error. IndexNow: clave apoyobeta-indexnow-20261221.txt publicada y aviso enviado para inicio y /servicios/.
6. About del repo con descripción y sitio web.

## Pendiente — necesita a Isaias (decisión/datos/acceso)

1. Search Console propiedad de DOMINIO (apoyobeta.com): requiere TXT en DNS/Cloudflare. Al intentar agregar apoyouniversitariobeta404@gmail.com como usuario, Google dijo que solo puede agregarse como propietario: esa cuenta probablemente ya es dueña; entrar con ella y revisar.
2. Google Business: confirmar dirección exacta (Google: Cra 77y #47-50s; Apple: Carrera 77Y 47-55) y horario (Apple 8:00-18:00). Con eso: completar schema (calle, CP, geo, horario, priceRange, enlace GBP en sameAs), NAP en /contacto/ con mapa y enlace a reseñas, y cambiar el sitio web del perfil a https://www.apoyobeta.com/. Dar acceso de administrador a quien opere. Meta reseñas: pedir a clientes reales con enlace directo; no inventar.
3. Instagram duplicado: el sitio enlaza @apoyo_beta (6 seguidores) y existe @apoyobeta (210). Elegir uno, unificar bios/enlaces a www y sameAs. Falta LinkedIn de empresa.
4. Apple Business Connect: reclamar la ficha (Apple ID + verificación del negocio) y corregir dirección/fotos.
5. Contenido que falta para posicionar: blog/recursos (decidir si /recursos/ vuelve), páginas por ciudad solo donde haya presencia real (Bogotá sí; Miami aparecía en el sitio viejo: confirmar si es real antes de publicar), páginas por nicho (restaurantes, clínicas, tiendas...) con casos reales, más FAQ por servicio, casos con resultados medibles en portafolio.
6. H1 de inicio y servicios son de marca, no de búsqueda; la palabra clave va en título y antetítulo. Probar H1 con servicio+ciudad sin perder la marca: decisión de copy.
7. Backlinks/directorios: Bing dice enlaces entrantes insuficientes y no registra backlinks. Gratis: directorios locales/sectoriales legítimos (Cámara de Comercio, Clutch/GoodFirms si aplica, directorios de Bogotá), clientes/proveedores que enlacen, perfiles sociales completos. Nada de comprar enlaces.
8. Accesibilidad (89): orden de encabezados, botones/enlaces sin nombre, subtítulos de video. Y render-blocking 690 ms / imagen 143 KiB si se quiere el 100.
9. Revisar en 7-14 días: cobertura en Search Console, sitemap procesado en Bing, y que las URLs viejas salgan del índice.

// Redirecciones SEO (2026-12-21): host canonico www y URLs del sitio anterior
// que Google/Bing aun tienen indexadas y daban 404. _redirects rompe el build
// de Workers, por eso van aqui. Copia previa: rama copia-antes-auditoria-seo-2026-12-21.
const RUTAS_VIEJAS = {
  "/marketing-digital": "/servicios/",
  "/aplicaciones-a-medida": "/servicios/apps-y-extensiones-a-medida/",
  "/preguntas-frecuentes": "/preguntas/",
  "/chatbots-ia": "/servicios/chatbot-whatsapp-ia/",
  "/extensiones": "/servicios/apps-y-extensiones-a-medida/",
  "/balancea": "/productos/",
  "/images": "/redes/",
  "/inicio": "/",
  "/home": "/",
};
function redireccionSeo(url) {
  const ruta = url.pathname.length > 1 ? url.pathname.replace(/\/+$/, "") : url.pathname;
  let destino = RUTAS_VIEJAS[ruta];
  let estado = 301;
  if (!destino && ruta.startsWith("/elementor-")) destino = "/";
  if (!destino && ruta === "/recursos") { destino = "/preguntas/"; estado = 302; }
  const hostViejo = url.hostname === "apoyobeta.com";
  if (!destino && !hostViejo && url.protocol === "https:") return null;
  const nueva = new URL(url);
  nueva.protocol = "https:";
  nueva.hostname = "www.apoyobeta.com";
  if (destino) nueva.pathname = destino;
  return { url: nueva.toString(), estado };
}

// Sirve los videos por partes (HTTP Range / 206).
// Safari en iPhone lo necesita para reproducir <video>, y todos los navegadores para adelantar o volver a ver.
async function servirConRango(request, env) {
  if (request.method !== "GET" && request.method !== "HEAD") {
    return new Response("Method Not Allowed", { status: 405 });
  }
  const res = await env.ASSETS.fetch(new Request(request.url, { method: "GET" }));
  const headers = new Headers(res.headers);
  headers.set("Accept-Ranges", "bytes");
  const range = request.headers.get("Range");
  if (res.status !== 200 || !range) {
    return new Response(request.method === "HEAD" ? null : res.body, { status: res.status, headers });
  }
  const buf = await res.arrayBuffer();
  const size = buf.byteLength;
  const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  let start;
  let end;
  if (!m || (m[1] === "" && m[2] === "")) {
    headers.set("Content-Length", String(size));
    return new Response(request.method === "HEAD" ? null : buf, { status: 200, headers });
  }
  if (m[1] === "") {
    start = Math.max(0, size - Number(m[2]));
    end = size - 1;
  } else {
    start = Number(m[1]);
    end = m[2] === "" ? size - 1 : Math.min(Number(m[2]), size - 1);
  }
  if (start >= size || start > end) {
    return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
  }
  headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
  headers.set("Content-Length", String(end - start + 1));
  return new Response(request.method === "HEAD" ? null : buf.slice(start, end + 1), { status: 206, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const redir = redireccionSeo(url);
    if (redir) return Response.redirect(redir.url, redir.estado);
    if (url.pathname.startsWith("/assets/video/")) return servirConRango(request, env);
    return env.ASSETS.fetch(request);
  },
};

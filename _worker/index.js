// Sirve los videos por partes (HTTP Range / 206).
// Safari en iPhone lo necesita para reproducir <video>, y todos los navegadores para adelantar o volver a ver.
// Los archivos estáticos responden 200 completo aunque se pida un rango, por eso este worker
// atiende solo /assets/video/*; todo lo demás lo sirve Cloudflare directamente.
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
    if (url.pathname.startsWith("/assets/video/")) return servirConRango(request, env);
    return env.ASSETS.fetch(request);
  },
};

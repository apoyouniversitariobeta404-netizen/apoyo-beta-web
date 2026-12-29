"""Genera todo el sitio de apoyobeta.com desde _fuente/.

  /                         inicio (español)      /en/                  inicio (inglés)
  /servicios/<slug>/        8 servicios           /en/services/<slug>/  8 servicios
  /servicios/, /portafolio/, /como-trabajamos/, /beta-y-celeste/, /productos/, /redes/, /preguntas/, /contacto/
  (y sus equivalentes en /en/...)
  /og/*.jpg                 imágenes para compartir en redes
  sitemap.xml

Uso:  python _fuente/build.py
Textos: es.json / en.json (inicio y textos comunes), servicios.json, paginas.json,
productos.json, reels.json y portafolio.json. Bloques HTML: _encabezado, _pie, _compartir y _sec_*.html.
No edites los .html generados a mano: se sobrescriben.
"""
import html
import json
import re
import shutil
import time
from pathlib import Path
from urllib.parse import quote

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_fuente"
SITE = "https://www.apoyobeta.com"
SVC_BASE = {"es": "/servicios/", "en": "/en/services/"}
HOME = {"es": "/", "en": "/en/"}
OTHER = {"es": "en", "en": "es"}
VERSION = time.strftime("%Y%m%d%H%M")

ICONS = {
    "ico_wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.4-1.5-.9-.8-1.5-1.8-1.6-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4zM12 21.5c-1.7 0-3.3-.5-4.8-1.3l-.3-.2-3.6.9 1-3.5-.2-.4A9.5 9.5 0 1 1 12 21.5zm0-21A11.5 11.5 0 0 0 2.1 17.7L.5 23.5l6-1.6A11.5 11.5 0 1 0 12 .5z"/></svg>',
    "ico_check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
}
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

# Un ícono por servicio, en el mismo orden de servicios.json
SVC_ICONS = [
    '<path d="M3 11v2a1 1 0 0 0 1 1h2l5 4V6L6 10H4a1 1 0 0 0-1 1z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/>',
    '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M10 9.5v5l4.5-2.5z"/>',
    '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9h18M7 6.5h.01M10 6.5h.01"/>',
    '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-5A8 8 0 1 1 21 12z"/><path d="M8.5 11h.01M12 11h.01M15.5 11h.01"/>',
    '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><path d="M17.5 14v7M14 17.5h7"/>',
    '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5"/>',
]


def svg(inner):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + inner + '</svg>')


def esc(t):
    return t.replace('"', "&quot;")


def load(name):
    return json.loads((SRC / name).read_text(encoding="utf-8"))


PARTIALS = {p.stem[1:]: p.read_text(encoding="utf-8") for p in SRC.glob("_*.html")}


def render(template, values):
    for _ in range(3):  # los bloques pueden incluir otros bloques
        template = re.sub(r"\{\{>(\w+)\}\}", lambda m: PARTIALS[m.group(1)], template)

    def sub(m):
        key = m.group(1)
        if key not in values:
            raise KeyError(f"Falta el texto «{key}»")
        return values[key]

    return re.sub(r"\{\{(\w+)\}\}", sub, template)


# ---------- Imágenes para compartir (1200x630): logo oficial + pieza de la marca ----------
def make_og(name, img_name):
    out = ROOT / "og" / f"{name}.jpg"
    out.parent.mkdir(exist_ok=True)
    src = ROOT / "assets" / "img" / f"{img_name}.webp"
    if not src.exists():
        src = ROOT / "assets" / "video" / f"{img_name}.webp"
    if out.exists() and out.stat().st_mtime > src.stat().st_mtime:
        return f"/og/{name}.jpg"
    import numpy as np
    og = Image.new("RGB", (1200, 630), (0, 11, 44))
    pic = Image.open(src).convert("RGB")
    tw, th = 640, 630
    r = max(tw / pic.width, th / pic.height)
    pic = pic.resize((round(pic.width * r), round(pic.height * r)), Image.LANCZOS)
    left = (pic.width - tw) // 2
    top = max(0, (pic.height - th) // 3)
    og.paste(pic.crop((left, top, left + tw, top + th)), (1200 - tw, 0))
    fade = Image.linear_gradient("L").rotate(-90).resize((170, 630))
    og.paste(Image.new("RGB", (170, 630), (0, 11, 44)), (1200 - tw, 0), fade)
    logo_png = ROOT.parent / "56_APOYO_BETA_CONTENIDO" / "LOGOS" / "LOGO_OSCURO_APOYO.png"
    lg = Image.open(logo_png).convert("RGB").crop((110, 160, 490, 400))
    a = np.asarray(lg).astype(int)
    mask = Image.fromarray(np.clip(np.abs(a - np.array([10, 10, 11])).max(axis=2) * 3, 0, 255).astype("uint8"))
    size = (int(380 * 1.18), int(240 * 1.18))
    og.paste(lg.resize(size, Image.LANCZOS), (50, 175), mask.resize(size, Image.LANCZOS))
    og.save(out, quality=84)
    return f"/og/{name}.jpg"


def og_tags(lang, title, desc, url, image, alt):
    loc = "es_CO" if lang == "es" else "en_US"
    t, d, a = esc(title), esc(desc), esc(alt)
    img = SITE + image
    return "\n".join([
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Apoyo Beta">',
        f'<meta property="og:locale" content="{loc}">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{a}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:site" content="@apoyobeta">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{img}">',
    ])


def share_vars(url, title):
    return {"share_url": url, "share_url_enc": quote(url, safe=""), "share_text_enc": quote(title, safe="")}


# ---------- URLs ----------
def svc_url(lang, s):
    return f"{SVC_BASE[lang]}{s[lang]['slug']}/"


def page_url(lang, p):
    return f"/{p[lang]['slug']}/"


def work_card(w, i, lang, strings, full):
    """Tarjeta de portafolio. Completa: problema, solución, enlace y WhatsApp. En inicio: solo la solución."""
    t, kind = w[lang], w["kind"]
    rel = "noopener nofollow" if w.get("nofollow") else "noopener"
    go = strings[{"live": "port_visit", "demo": "port_demo", "tool": "port_try"}[kind]]
    link = (f'<a class="more" href="{w["url"]}" target="_blank" rel="{rel}">{go}{ARROW}'
            f'<span class="sr-only"> {html.escape(t["name"])} ({strings["port_new_tab"]})</span></a>')
    anchor = f' id="{w["id"]}"' if full else ""
    out = (f'      <article class="work reveal{["", " d1", " d2"][i % 3]}"{anchor}>'
           f'<a class="shot" href="{w["url"]}" target="_blank" rel="{rel}"><span class="bar"><i></i><i></i><i></i><b>{w["host"]}</b></span>'
           f'<img src="/assets/img/{w["img"]}.webp" width="1200" height="750" loading="lazy" decoding="async" alt="{esc(t["alt"])}"></a>'
           f'<div class="txt"><p class="labels"><span class="sector">{html.escape(t["sector"])}</span>'
           f'<span class="badge badge--{kind}">{strings["port_b_" + kind]}</span></p>'
           f'<h3>{html.escape(t["name"])}</h3><p class="place">{html.escape(t["place"])}</p>')
    if full:
        wa = quote(strings["port_wa"].replace("{x}", t["wa"]), safe="")
        out += (f'<p><strong>{strings["port_problem"]}:</strong> {html.escape(t["problem"])}</p>'
                f'<p><strong>{strings["port_solution"]}:</strong> {html.escape(t["solution"])}</p>')
        link += (f'<a class="btn btn-wa btn-sm" href="https://wa.me/573227931667?text={wa}" target="_blank" rel="noopener">'
                 f'{ICONS["ico_wa"]}{strings["port_cta"]}<span class="sr-only">: {html.escape(t["name"])}</span></a>')
    else:
        out += f'<p>{html.escape(t["solution"])}</p>'
    tags = "".join(f"<li>{html.escape(x)}</li>" for x in t["tags"])
    return out + f'<ul class="tags">{tags}</ul>{link}</div></article>'


def works_schema(lang, url):
    """ItemList de schema.org con los trabajos, marcando los demos como borrador."""
    items = []
    for n, w in enumerate(load("portafolio.json"), 1):
        t = w[lang]
        item = {"@type": "WebApplication" if w["kind"] == "tool" or w.get("group") == "app" else "WebSite" if w["kind"] == "live" else "CreativeWork",
                "name": t["name"], "url": w["url"], "description": t["solution"], "about": t["sector"],
                "image": f'{SITE}/assets/img/{w["img"]}.webp'}
        if w["kind"] == "demo":
            item["creativeWorkStatus"] = "Draft"
        if w["kind"] == "tool":
            item.update({"applicationCategory": "BusinessApplication", "operatingSystem": "Web", "isAccessibleForFree": True,
                         "creator": {"@type": "Organization", "name": "Apoyo Beta", "url": SITE + "/"}})
        items.append({"@type": "ListItem", "position": n, "item": item})
    return {"@type": "ItemList", "@id": url + "#lista", "numberOfItems": len(items), "itemListElement": items}


def common(lang, strings, services, pages, products, reels):
    v = {k: esc(x) for k, x in strings.items()}
    v.update(ICONS)
    v["version"] = VERSION
    v["home"] = HOME[lang]
    for p in pages:
        v["u_" + p["id"]] = page_url(lang, p)
    v["footer_services"] = "\n".join(
        f'          <li><a href="{svc_url(lang, s)}">{html.escape(s[lang]["name"])}</a></li>' for s in services)
    v["nav_services_menu"] = "\n".join(
        f'          <a href="{svc_url(lang, s)}"><span class="ico">{svg(SVC_ICONS[i])}</span>{html.escape(s[lang]["name"])}</a>'
        for i, s in enumerate(services))
    cards = []
    for i, s in enumerate(services):
        t = s[lang]
        d = ["", " d1", " d2", " d3"][i % 4]
        cards.append(
            f'      <a class="service reveal{d}" href="{svc_url(lang, s)}"><div class="ico">{svg(SVC_ICONS[i])}</div>'
            f'<h3>{html.escape(t["name"])}</h3><p>{html.escape(t["card"])}</p>'
            f'<span class="more">{strings["see_more"]}{ARROW}</span></a>')
    v["services_cards"] = "\n".join(cards)
    prods = []
    for i, p in enumerate(products):
        name, desc = p[lang]
        d = ["", " d1", " d2"][i % 3]
        prods.append(
            f'      <a class="product reveal{d}" href="{svc_url(lang, services[p["svc"]])}"><span class="dot" aria-hidden="true"></span>'
            f'<div><h3>{html.escape(name)}</h3><p>{html.escape(desc)}</p><span class="more">{strings["see_more"]}{ARROW}</span></div></a>')
    v["products_cards"] = "\n".join(prods)
    rc = []
    for i, r in enumerate(reels):
        audio = "no" if r.get("audio") is False else "si"
        rc.append(
            f'      <figure class="reel-card reveal{["", " d1", " d2"][i % 3]}"><div class="frame">'
            f'<video class="bg-video" data-auto data-manual data-audio="{audio}" muted playsinline preload="none" poster="/assets/video/{r["v"]}.webp">'
            f'<source data-src="/assets/video/{r["v"]}.mp4" type="video/mp4"></video><span class="ai-tag">{strings["ai_tag"]}</span></div>'
            f'<figcaption>{html.escape(r[lang])}</figcaption></figure>')
    v["reels_cards"] = "\n".join(rc)
    works = load("portafolio.json")
    cards = lambda items, full: "\n".join(work_card(w, i, lang, strings, full) for i, w in enumerate(items))
    v["portfolio_home"] = cards([w for w in works if w.get("home")], False)
    v["portfolio_sites"] = cards([w for w in works if w["kind"] != "tool" and w.get("group") != "app"], True)
    v["portfolio_apps"] = cards([w for w in works if w.get("group") == "app"], True)
    v["portfolio_tools"] = cards([w for w in works if w["kind"] == "tool"], True)
    return v


def build_home(lang, strings, ctx):
    v = common(lang, strings, *ctx)
    url = SITE + HOME[lang]
    v["og_tags"] = og_tags(lang, strings["meta_title"], strings["meta_desc"], url, "/og-image.jpg", "Apoyo Beta · " + strings["agency"])
    v.update(share_vars(url, strings["meta_title"]))
    v["other_home"] = HOME[OTHER[lang]]
    return render((SRC / "plantilla.html").read_text(encoding="utf-8"), v)


def build_service(lang, strings, ctx, idx):
    services = ctx[0]
    s = services[idx]
    t = s[lang]
    v = common(lang, strings, *ctx)
    url = SITE + svc_url(lang, s)
    v.update({
        "s_meta_title": esc(t["meta_title"]), "s_meta_desc": esc(t["meta_desc"]),
        "s_url": url, "s_url_es": SITE + svc_url("es", s), "s_url_en": SITE + svc_url("en", s),
        "s_name": html.escape(t["name"]), "s_h1": html.escape(t["h1"]), "s_lead": html.escape(t["lead"]),
        "s_img": s["img"], "s_img_alt": esc(t["img_alt"]), "s_video": s["video"],
        "s_audio": "no" if s["video"] == "v-apps" else "si",
        "s_wa": quote(t["wa"]),
        "other_home": svc_url(OTHER[lang], s),
    })
    v["og_tags"] = og_tags(lang, t["meta_title"], t["meta_desc"], url, make_og("svc-" + s["es"]["slug"], s["img"]), t["img_alt"])
    v.update(share_vars(url, t["meta_title"]))
    v["s_pains"] = "\n".join(
        f'      <div class="svc-pain reveal{["", " d1", " d2"][i]}"><span class="q" aria-hidden="true">“</span><p>{html.escape(p)}</p></div>'
        for i, p in enumerate(t["pains"]))
    v["s_steps"] = "\n".join(
        f'        <li class="step reveal{["", " d1", " d2"][i]}"><span class="n">{i + 1}</span><div><h3>{html.escape(h)}</h3><p>{html.escape(p)}</p></div></li>'
        for i, (h, p) in enumerate(t["steps"]))
    li = lambda items: "\n".join(f'          <li>{ICONS["ico_check"]}{html.escape(x)}</li>' for x in items)
    v["s_includes"] = li(t["includes"])
    v["s_ai"] = li(t["ai"])
    v["s_you"] = li(t["you"])
    v["s_faqs"] = "\n".join(
        f'      <details class="reveal"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in t["faqs"])
    v["s_others"] = "\n".join(
        f'      <a class="other reveal" href="{svc_url(lang, o)}"><span class="ico">{svg(SVC_ICONS[j])}</span><span>{html.escape(o[lang]["name"])}</span>{ARROW}</a>'
        for j, o in enumerate(services) if j != idx)
    # trabajos del portafolio relacionados con este servicio (clave "works" en servicios.json)
    rel = [w for w in load("portafolio.json") if w["id"] in s.get("works", [])]
    v["s_works"] = "" if not rel else (
        f'    <h2 class="reveal">{strings["svc_works_h"]}</h2>\n    <div class="other-grid works-links">\n' + "\n".join(
            f'      <a class="other reveal" href="{v["u_portafolio"]}#{w["id"]}"><span>{html.escape(w[lang]["name"])}</span>{ARROW}</a>'
            for w in rel) + f'\n      <a class="other reveal" href="{v["u_portafolio"]}"><span>{strings["port_all"]}</span>{ARROW}</a>\n    </div>')
    org = {"@type": "ProfessionalService", "name": "Apoyo Beta", "url": SITE + HOME[lang],
           "telephone": "+57 322 793 1667", "email": "contacto@apoyobeta.com"}
    graph = [
        {"@type": "Service", "name": t["name"], "description": t["meta_desc"], "url": url,
         "provider": org, "areaServed": ["United States", "Colombia"], "availableLanguage": ["es", "en"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": strings["breadcrumb_home"], "item": SITE + HOME[lang]},
            {"@type": "ListItem", "position": 2, "name": strings["nav_services"], "item": SITE + v["u_servicios"]},
            {"@type": "ListItem", "position": 3, "name": t["name"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faqs"]]},
    ]
    v["s_jsonld"] = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return render((SRC / "servicio.html").read_text(encoding="utf-8"), v)


def build_page(lang, strings, ctx, p):
    t = p[lang]
    v = common(lang, strings, *ctx)
    url = SITE + page_url(lang, p)
    v.update({
        "p_meta_title": esc(t["meta_title"]), "p_meta_desc": esc(t["meta_desc"]),
        "p_url_es": SITE + page_url("es", p), "p_url_en": SITE + page_url("en", p),
        "p_name": html.escape(t["name"]), "p_h1": html.escape(t["h1"]), "p_lead": html.escape(t["lead"]),
        "other_home": page_url(OTHER[lang], p),
    })
    v["og_tags"] = og_tags(lang, t["meta_title"], t["meta_desc"], url, make_og("pg-" + p["es"]["slug"], p["og"]), t["h1"])
    v.update(share_vars(url, t["meta_title"]))
    graph = [
        {"@type": "WebPage", "name": t["meta_title"], "description": t["meta_desc"], "url": url, "inLanguage": lang},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": strings["breadcrumb_home"], "item": SITE + HOME[lang]},
            {"@type": "ListItem", "position": 2, "name": t["name"], "item": url}]},
    ]
    if p["id"] == "portafolio":
        items = works_schema(lang, url)
        items["name"] = t["h1"]
        graph[0].update({"@type": "CollectionPage", "mainEntity": {"@id": items["@id"]}})
        graph.append(items)
    if p["id"] == "preguntas":
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strings[f"q{i}"], "acceptedAnswer": {"@type": "Answer", "text": strings[f"a{i}"]}}
            for i in range(1, 7)]})
    v["p_jsonld"] = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    # las secciones se insertan antes de reemplazar los textos
    sections = "\n".join("{{>sec_" + s + "}}" for s in p["sections"])
    tpl = (SRC / "pagina.html").read_text(encoding="utf-8").replace("{{p_sections}}", sections)
    return render(tpl, v)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sitemap(pairs):
    today = time.strftime("%Y-%m-%d")
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for es_url, en_url in pairs:
        for loc in (es_url, en_url):
            out += ["  <url>", f"    <loc>{loc}</loc>", f"    <lastmod>{today}</lastmod>",
                    f'    <xhtml:link rel="alternate" hreflang="es" href="{es_url}"/>',
                    f'    <xhtml:link rel="alternate" hreflang="en" href="{en_url}"/>', "  </url>"]
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def main():
    es, en = load("es.json"), load("en.json")
    missing = set(es) ^ set(en)
    if missing:
        raise SystemExit(f"Textos que no están en los dos idiomas: {sorted(missing)}")
    services, pages, products, reels = load("servicios.json"), load("paginas.json"), load("productos.json"), load("reels.json")
    ctx = (services, pages, products, reels)
    # borra lo generado antes para no dejar páginas viejas
    for d in [ROOT / "servicios", ROOT / "en" / "services"] + [ROOT / p[l]["slug"] for p in pages for l in ("es", "en")]:
        if d.exists():
            shutil.rmtree(d)
    n = 0
    for lang, strings in (("es", es), ("en", en)):
        write(ROOT / HOME[lang].strip("/") / "index.html", build_home(lang, strings, ctx)); n += 1
        for i, s in enumerate(services):
            write(ROOT / svc_url(lang, s).strip("/") / "index.html", build_service(lang, strings, ctx, i)); n += 1
        for p in pages:
            write(ROOT / page_url(lang, p).strip("/") / "index.html", build_page(lang, strings, ctx, p)); n += 1
    pairs = [(SITE + "/", SITE + "/en/")]
    pairs += [(SITE + page_url("es", p), SITE + page_url("en", p)) for p in pages]
    pairs += [(SITE + svc_url("es", s), SITE + svc_url("en", s)) for s in services]
    write(ROOT / "sitemap.xml", sitemap(pairs))
    print(f"Listo: {n} paginas + sitemap.xml ({len(pairs) * 2} URL)")


if __name__ == "__main__":
    main()

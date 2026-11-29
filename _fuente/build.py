"""Genera todo el sitio desde _fuente/:

  index.html                       inicio en español
  en/index.html                    inicio en inglés
  servicios/<slug>/index.html      8 páginas de servicio en español
  en/services/<slug>/index.html    8 páginas de servicio en inglés
  sitemap.xml

Uso:  python _fuente/build.py
Textos: es.json / en.json (inicio), servicios.json (páginas de servicio), productos.json.
No edites los .html generados a mano: se sobrescriben.
"""
import html
import json
import re
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_fuente"
SITE = "https://www.apoyobeta.com"
BASE = {"es": "/servicios/", "en": "/en/services/"}
HOME = {"es": "/", "en": "/en/"}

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


PARTIALS = {p: (SRC / f"_{p}.html").read_text(encoding="utf-8") for p in ("encabezado", "pie")}


def render(template, values):
    template = re.sub(r"\{\{>(\w+)\}\}", lambda m: PARTIALS[m.group(1)], template)

    def sub(m):
        key = m.group(1)
        if key not in values:
            raise KeyError(f"Falta el texto «{key}»")
        return values[key]

    return re.sub(r"\{\{(\w+)\}\}", sub, template)


def svc_url(lang, s):
    return f"{BASE[lang]}{s[lang]['slug']}/"


def common(lang, strings, services):
    v = {k: esc(x) for k, x in strings.items()}
    v.update(ICONS)
    v["version"] = time.strftime("%Y%m%d%H%M")
    v["footer_services"] = "\n".join(
        f'          <li><a href="{svc_url(lang, s)}">{html.escape(s[lang]["name"])}</a></li>' for s in services)
    v["nav_services_menu"] = "\n".join(
        f'          <a href="{svc_url(lang, s)}"><span class="ico">{svg(SVC_ICONS[i])}</span>{html.escape(s[lang]["name"])}</a>'
        for i, s in enumerate(services))
    return v


def build_home(lang, strings, services, products):
    v = common(lang, strings, services)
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
    v["home"] = HOME[lang]
    return render((SRC / "plantilla.html").read_text(encoding="utf-8"), v)


def build_service(lang, strings, services, idx):
    s = services[idx]
    t = s[lang]
    other = "en" if lang == "es" else "es"
    v = common(lang, strings, services)
    url = SITE + svc_url(lang, s)
    v.update({
        "s_meta_title": esc(t["meta_title"]), "s_meta_desc": esc(t["meta_desc"]),
        "s_url": url, "s_url_es": SITE + svc_url("es", s), "s_url_en": SITE + svc_url("en", s),
        "s_name": html.escape(t["name"]), "s_h1": html.escape(t["h1"]), "s_lead": html.escape(t["lead"]),
        "s_img": s["img"], "s_video": s["video"], "s_img_alt": esc(t["img_alt"]),
        "s_wa": __import__("urllib.parse").parse.quote(t["wa"]),
        # el botón de idioma lleva a la misma página en el otro idioma
        "other_home": svc_url(other, s),
    })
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
    org = {"@type": "ProfessionalService", "name": "Apoyo Beta", "url": SITE + HOME[lang],
           "telephone": "+57 322 793 1667", "email": "contacto@apoyobeta.com"}
    graph = [
        {"@type": "Service", "name": t["name"], "description": t["meta_desc"], "url": url,
         "provider": org, "areaServed": ["United States", "Colombia"], "availableLanguage": ["es", "en"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": strings["breadcrumb_home"], "item": SITE + HOME[lang]},
            {"@type": "ListItem", "position": 2, "name": t["name"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faqs"]]},
    ]
    v["s_jsonld"] = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    v["home"] = HOME[lang]
    return render((SRC / "servicio.html").read_text(encoding="utf-8"), v)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sitemap(services):
    today = time.strftime("%Y-%m-%d")
    pairs = [(SITE + "/", SITE + "/en/")] + [(SITE + svc_url("es", s), SITE + svc_url("en", s)) for s in services]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for es_url, en_url in pairs:
        for loc in (es_url, en_url):
            out += [f"  <url>", f"    <loc>{loc}</loc>", f"    <lastmod>{today}</lastmod>",
                    f'    <xhtml:link rel="alternate" hreflang="es" href="{es_url}"/>',
                    f'    <xhtml:link rel="alternate" hreflang="en" href="{en_url}"/>', "  </url>"]
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def main():
    es, en = load("es.json"), load("en.json")
    missing = set(es) ^ set(en)
    if missing:
        raise SystemExit(f"Textos que no están en los dos idiomas: {sorted(missing)}")
    services, products = load("servicios.json"), load("productos.json")
    for d in (ROOT / "servicios", ROOT / "en" / "services"):
        if d.exists():
            shutil.rmtree(d)
    for lang, strings in (("es", es), ("en", en)):
        write(ROOT / HOME[lang].strip("/") / "index.html", build_home(lang, strings, services, products))
        for i, s in enumerate(services):
            write(ROOT / svc_url(lang, s).strip("/") / "index.html", build_service(lang, strings, services, i))
    write(ROOT / "sitemap.xml", sitemap(services))
    print(f"Listo: 2 inicios + {len(services) * 2} páginas de servicio + sitemap.xml")


if __name__ == "__main__":
    main()

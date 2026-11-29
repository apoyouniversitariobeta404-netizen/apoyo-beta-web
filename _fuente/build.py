"""Genera index.html (español) y en/index.html (inglés) desde una sola plantilla.

Uso:  python _fuente/build.py
Para cambiar un texto, edita _fuente/es.json o _fuente/en.json y vuelve a correr el script.
"""
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_fuente"

ICONS = {
    "ico_wa": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.4-1.5-.9-.8-1.5-1.8-1.6-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.3-.7.3-1.3.2-1.4-.1-.2-.3-.2-.6-.4zM12 21.5c-1.7 0-3.3-.5-4.8-1.3l-.3-.2-3.6.9 1-3.5-.2-.4A9.5 9.5 0 1 1 12 21.5zm0-21A11.5 11.5 0 0 0 2.1 17.7L.5 23.5l6-1.6A11.5 11.5 0 1 0 12 .5z"/></svg>',
    "ico_check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
}


def render(template: str, strings: dict) -> str:
    values = dict(strings)
    values = {k: v.replace('"', "&quot;") for k, v in values.items()}
    values.update(ICONS)
    values["version"] = time.strftime("%Y%m%d%H%M")

    def sub(m):
        key = m.group(1)
        if key not in values:
            raise KeyError(f"Falta el texto «{key}»")
        return values[key]

    return re.sub(r"\{\{(\w+)\}\}", sub, template)


def main():
    template = (SRC / "plantilla.html").read_text(encoding="utf-8")
    es = json.loads((SRC / "es.json").read_text(encoding="utf-8"))
    en = json.loads((SRC / "en.json").read_text(encoding="utf-8"))
    missing = set(es) ^ set(en)
    if missing:
        raise SystemExit(f"Textos que no están en los dos idiomas: {sorted(missing)}")
    (ROOT / "index.html").write_text(render(template, es), encoding="utf-8")
    (ROOT / "en").mkdir(exist_ok=True)
    (ROOT / "en" / "index.html").write_text(render(template, en), encoding="utf-8")
    print("Listo: index.html y en/index.html")


if __name__ == "__main__":
    main()

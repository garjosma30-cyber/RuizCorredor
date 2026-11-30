#!/usr/bin/env python3
"""Aplica a las páginas interiores la cabecera, el pie y los estilos de la portada.

La portada (www/index.html) es la referencia: los bloques marcados con
<!-- comun:iconos:... -->, <!-- comun:cabecera:... --> y <!-- comun:pie:... -->
se copian en cada página. Si cambias el menú o el pie en la portada, vuelve a
ejecutar este script para que todas las páginas queden iguales:

    python3 herramientas/unificar_paginas.py
"""
import re
import sys
from pathlib import Path

WWW = Path(__file__).resolve().parent.parent / "www"
VERSION = "20261130-1"

PAGINAS = {
    "sobre-mi.html": "sobre-mi.html",
    "seguro-salud-preexistencias.html": "seguro-salud-preexistencias.html",
    "seguro-impago-alquiler.html": "seguro-impago-alquiler.html",
    "seguros-empresas-autonomos.html": "seguros-empresas-autonomos.html",
    "otros-seguros.html": "otros-seguros.html",
    "contacto.html": "contacto.html",
    "mi-cuenta.html": None,
    "informacion-previa.html": None,
    "aviso-legal.html": None,
    "privacidad.html": None,
    "cookies.html": None,
    "reclamaciones.html": None,
    "servicios-complementarios.html": None,
}
SCRIPTS_EXTRA = {"contacto.html": ["contacto.js"]}


def bloque(texto, nombre):
    m = re.search(r"[ \t]*<!-- comun:%s:inicio -->.*?<!-- comun:%s:fin -->" % (nombre, nombre), texto, re.S)
    if not m:
        sys.exit(f"No encuentro el bloque común «{nombre}» en index.html")
    return m.group(0)


def cabecera_para(cabecera, activo):
    cabecera = cabecera.replace(' aria-current="page"', "")
    if activo:
        enlace = f'<a href="{activo}">'
        if enlace not in cabecera:
            sys.exit(f"El menú no tiene enlace a {activo}")
        cabecera = cabecera.replace(enlace, f'<a href="{activo}" aria-current="page">', 1)
    return cabecera


def cabeza(html, nombre):
    quitar = [
        r'\s*<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>',
        r'\s*<link href="https://fonts\.googleapis\.com[^>]*>',
        r'\s*<link rel="stylesheet" href="(styles|gc-updates|home-one-page|web|paginas)\.css[^"]*">',
        r'\s*<link rel="preload" href="assets/fonts/[^>]*>',
        r'\s*<script src="(script|cookie-notice|web|contacto)\.js[^"]*"( defer)?></script>',
        r'\s*<link rel="icon" href="assets/[^"]*"[^>]*>',
        r'\s*<link rel="preload" as="image"[^>]*>',
    ]
    for patron in quitar:
        html = re.sub(patron, "", html)
    html = html.replace('content="width=device-width, initial-scale=1"', 'content="width=device-width, initial-scale=1, viewport-fit=cover"')
    html = html.replace("assets/ruiz-corredor-mark.png", "assets/gc-logo.png")
    lineas = [
        '<link rel="icon" href="assets/gc-icon.svg" type="image/svg+xml">',
        '<link rel="preload" href="assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="web.css?v={VERSION}">',
        f'<link rel="stylesheet" href="paginas.css?v={VERSION}">',
        '<script src="cookie-notice.js?v=20261005-1" defer></script>',
        f'<script src="web.js?v={VERSION}" defer></script>',
    ] + [f'<script src="{js}?v={VERSION}" defer></script>' for js in SCRIPTS_EXTRA.get(nombre, [])]
    html = re.sub(r"\s*</head>", "\n" + "".join(f"    {l}\n" for l in lineas) + "  </head>", html, count=1)
    return html


def cuerpo(html, nombre, iconos, cabecera, pie):
    clase = "page page-" + nombre.removesuffix(".html")
    html = re.sub(r"<body[^>]*>", f'<body class="{clase}">', html, count=1)
    inicio = html.index(">", html.index("<body")) + 1
    main = html.index("<main", inicio)
    html = html[:inicio] + "\n" + iconos + "\n\n" + cabecera + "\n\n    " + html[main:]
    fin_main = html.index("</main>") + len("</main>")
    fin_body = html.index("</body>")
    html = html[:fin_main] + "\n\n" + pie + "\n  " + html[fin_body:]
    return html


def contenido(html, nombre):
    if nombre == "sobre-mi.html":
        html = re.sub(
            r'<figure class="profile-portrait">.*?</figure>',
            '<figure class="profile-portrait">\n'
            '              <img src="assets/jose-garcia.webp" alt="José M. García Ruiz, corredor de seguros" width="800" height="800" decoding="async">\n'
            '              <figcaption><strong>José M. García Ruiz</strong>Corredor de seguros · Clave DGSFP F3506</figcaption>\n'
            '            </figure>',
            html, count=1, flags=re.S)
    if nombre == "otros-seguros.html":
        html = re.sub(r'\s*<a class="catalog-secondary-link"[^>]*>.*?</a>', "", html, count=1, flags=re.S)
    return html


def main():
    portada = (WWW / "index.html").read_text(encoding="utf-8")
    iconos, cabecera, pie = (bloque(portada, n) for n in ("iconos", "cabecera", "pie"))
    for nombre, activo in PAGINAS.items():
        ruta = WWW / nombre
        html = ruta.read_text(encoding="utf-8")
        html = cabeza(html, nombre)
        html = cuerpo(html, nombre, iconos, cabecera_para(cabecera, activo), pie)
        html = contenido(html, nombre)
        ruta.write_text(html, encoding="utf-8")
        print("actualizada", nombre)


if __name__ == "__main__":
    main()

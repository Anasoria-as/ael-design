#!/usr/bin/env python3
"""Genera las páginas propias de cada proyecto para Google y para compartir.

Crea, a partir de index.html y de content/*.json:
  - index.html                   · la portada, ya pintada (para que la lean Google y los bots de IA)
  - sobre-mi/index.html          · la página «Sobre mí», ya pintada
  - proyectos/<slug>/index.html  · una página por proyecto, ya pintada, con su título,
                                   descripción, imagen al compartir y datos estructurados
  - en/…                         · las mismas páginas en inglés: en/, en/about/ y en/projects/<slug>/
  - 404.html                     · respaldo: un proyecto nuevo funciona aunque aún no tenga página
  - assets/img/og/<slug>.jpg     · imagen 1200×630 para WhatsApp, LinkedIn, etc.
  - sitemap.xml                  · mapa de la web con todas las páginas y sus imágenes

Uso, desde la carpeta de la web:   python3 tools/generar_paginas.py
Necesita Python 3 con Pillow y Playwright (pip install pillow playwright && playwright install chromium).
Vuelve a ejecutarlo cuando añadas, quites o cambies un proyecto, y siempre que cambien style.css o app.js:
también les pone un número de versión para que los navegadores no usen una copia antigua.
"""
import datetime
import hashlib
import html
import json
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = 'https://anasoriaael.com/'
ANA = SITE_URL + '#ana'
WEB = SITE_URL + '#web'

# Resumen para quien no tiene JavaScript, en las páginas que no van ya pintadas (la 404)
NOSCRIPT = '''
  <noscript>
    <div class="wrap" style="padding-block:4rem">
      <h1>Ana Soria Ael</h1>
      <p>Directora de arte y especialista UX/UI en Madrid. Más de 6 años de experiencia en diseño, en estudio y dentro de empresa, dando forma a marcas y tiendas online: branding e identidad visual, diseño UX/UI en Figma, e-commerce, diseño editorial y dirección de arte, y maquetación con HTML, CSS y JavaScript.</p>
      <h2>Proyectos</h2>
      <!--proyectos--><ul>
        <li><a href="proyectos/vaukura/">Vaukura</a> · Dirección de arte · Branding · UX/UI e-commerce</li>
        <li><a href="proyectos/cashdisplay/">Cashdisplay</a> · Rediseño web · E-commerce B2B · Dirección de arte</li>
        <li><a href="proyectos/eventos-ferias/">Eventos, ferias y gran formato</a> · Producción de eventos · Gran formato · Preimpresión</li>
        <li><a href="proyectos/coches-eventos/">Coches para eventos</a> · Diseño web · Imagen con IA</li>
        <li><a href="proyectos/books-ia/">IA generativa para creación de contenido</a> · Dirección de arte · IA generativa</li>
      </ul><!--/proyectos-->
      <p><a href="sobre-mi/">Sobre mí</a>: experiencia, formación e idiomas.</p>
      <p>Contacto: <a href="mailto:anasoria.as@gmail.com">anasoria.as@gmail.com</a> · <a href="https://www.linkedin.com/in/anasoriaael">LinkedIn</a></p>
    </div>
  </noscript>
'''


def t(v, lang='es'):
    if isinstance(v, dict):
        return v.get(lang) if v.get(lang) is not None else v.get('es', '')
    return v if v is not None else ''


# Direcciones en cada idioma
HOME = {'es': '', 'en': 'en/'}
ABOUT = {'es': 'sobre-mi/', 'en': 'en/about/'}
PROJ = {'es': 'proyectos/', 'en': 'en/projects/'}

# Datos de Ana en inglés (lo que no está aquí se copia de los de index.html)
PERSON_EN = {
    'jobTitle': 'Art Director & UX/UI Specialist',
    'description': 'Art director and UX/UI specialist in Madrid with more than 6 years of experience in design: branding, visual identity, e-commerce and web design.',
    'knowsAbout': ['Graphic design', 'Branding', 'Visual identity', 'UX/UI design', 'Web design', 'E-commerce', 'Art direction',
                   'Editorial design', 'Figma', 'HTML', 'CSS', 'JavaScript', 'Generative AI'],
}
OG_ALT_EN = 'Portfolio of Ana Soria Ael, Art Director & UX/UI Specialist: the website on desktop and mobile'


def alternates(es, en):
    """Etiquetas que le dicen a Google que las dos páginas son la misma en otro idioma."""
    return ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE_URL}{u}">\n' for h, u in (('es', es), ('en', en), ('x-default', es)))


def write(url, text):
    d = ROOT / url
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(text, encoding='utf-8')


def absurl(path):
    return SITE_URL + str(path).lstrip('/')


def og_image(src, dest):
    """Portada completa encajada sobre una versión ampliada y desenfocada de sí misma."""
    W, H = 1200, 630
    im = Image.open(ROOT / src).convert('RGB')
    s = max(W / im.width, H / im.height)
    bg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    s = H / im.height
    fg = im.resize((round(im.width * s), H), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, 0))
    dest.parent.mkdir(parents=True, exist_ok=True)
    bg.save(dest, quality=84, optimize=True, progressive=True)


def sub1(pattern, repl, text, flags=re.S):
    """Sustituye exactamente una vez (si el patrón no está, avisa en vez de fallar en silencio)."""
    new, n = re.subn(pattern, lambda m: repl, text, count=1, flags=flags)
    if n != 1:
        raise SystemExit('No encuentro en index.html: ' + pattern)
    return new


def build(tpl, *, title, desc=None, canonical=None, og=None, jsonld=None, robots='index, follow, max-image-preview:large',
          skip_href='#app', app_html=None, app_hash=None, footer_html=None,
          lang='es', alt=None, header_html=None):
    e = lambda s: html.escape(s, quote=True)
    s = sub1(r'<meta charset="utf-8">\n', '<meta charset="utf-8">\n<base href="/">\n', tpl)
    s = sub1(r'<title>.*?</title>', '<title>' + e(title) + '</title>', s)
    s = sub1(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="' + robots + '">', s)
    if desc is not None:
        s = sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + e(desc) + '">', s)
    s = sub1(r'<link rel="canonical" href="[^"]*">\n', ('<link rel="canonical" href="' + canonical + '">\n' + (alternates(*alt) if alt else '')) if canonical else '', s)
    if lang == 'en':
        s = sub1(r'<html lang="es">', '<html lang="en">', s)
        s = sub1(r'(?<=<meta property="og:locale" content=")es_ES', 'en_GB', s)
        s = sub1(r'(?<=<meta property="og:locale:alternate" content=")en_GB', 'es_ES', s)
        s = sub1(r'(?<=<a class="skip" href="#app">)[^<]*', 'Skip to content', s)
    if header_html is not None:
        s = sub1(r'(?<=<header class="topbar" id="topbar">).*?(?=</header>)', header_html, s)
    if og:
        for k, v in og.items():
            s = sub1(r'<meta property="og:' + re.escape(k) + r'" content="[^"]*">',
                     '<meta property="og:' + k + '" content="' + e(v) + '">', s)
    ld = ('<script type="application/ld+json">\n' + json.dumps(jsonld, ensure_ascii=False, indent=1) + '\n</script>\n') if jsonld else ''
    s = sub1(r'<script type="application/ld\+json">.*?</script>\n', ld, s)
    s = sub1(r'<a class="skip" href="#app">', '<a class="skip" href="' + skip_href + '">', s)
    if app_html is not None:
        s = sub1(r'<main id="app" tabindex="-1">.*?</main>',
                 '<main id="app" tabindex="-1" data-prerender="' + app_hash + '">' + app_html + '</main>', s)
    if footer_html is not None:
        s = sub1(r'<footer class="footer" id="footer"></footer>', '<footer class="footer" id="footer">' + footer_html + '</footer>', s)
    return s


def free_port():
    with socket.socket() as so:
        so.bind(('127.0.0.1', 0))
        return so.getsockname()[1]


def main():
    projects = [p for p in json.loads((ROOT / 'content/projects.json').read_text(encoding='utf-8')) if not p.get('soon') and not p.get('hidden')]

    # 0 · número de versión de los estilos y del código (cambia cuando cambia el archivo),
    #     así el navegador descarga siempre la versión publicada y no una copia antigua
    ver = lambda f: hashlib.md5((ROOT / f).read_bytes()).hexdigest()[:8]
    css_v, js_v = ver('assets/css/style.css'), ver('assets/js/app.js')
    tpl = (ROOT / 'index.html').read_text(encoding='utf-8')
    tpl = sub1(r'href="assets/css/style\.css(\?v=[^"]*)?"', f'href="assets/css/style.css?v={css_v}"', tpl)
    tpl = sub1(r'src="assets/js/app\.js(\?v=[^"]*)?"', f'src="assets/js/app.js?v={js_v}"', tpl)
    # la portada se guarda ya pintada: aquí se vacía para usarla de plantilla
    tpl = sub1(r'<main id="app"[^>]*>.*?</main>', '<main id="app" tabindex="-1">' + NOSCRIPT + '</main>', tpl)
    tpl = sub1(r'<footer class="footer" id="footer">.*?</footer>', '<footer class="footer" id="footer"></footer>', tpl)
    tpl = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n', '', tpl)
    uc = ROOT / 'en-construccion/index.html'
    if uc.exists():
        uc.write_text(sub1(r'href="/assets/css/style\.css(\?v=[^"]*)?"', f'href="/assets/css/style.css?v={css_v}"',
                           uc.read_text(encoding='utf-8')), encoding='utf-8')

    # lista de proyectos con enlaces en el resumen sin JavaScript de la portada
    items = ''.join('\n        <li><a href="proyectos/' + p['slug'] + '/">' + html.escape(t(p['title'])) + '</a>'
                    + (' · ' + html.escape(t(p.get('kind'))) if t(p.get('kind')) else '') + '</li>' for p in projects)
    tpl = sub1(r'<!--proyectos-->.*?<!--/proyectos-->', '<!--proyectos--><ul>' + items + '\n      </ul><!--/proyectos-->', tpl)
    (ROOT / 'index.html').write_text(tpl, encoding='utf-8')

    # 1 · página 404 de respaldo (no se indexa)
    (ROOT / '404.html').write_text(build(tpl, title='Ana Soria Ael', robots='noindex'), encoding='utf-8')

    # 2 · imágenes para compartir y páginas sin pintar (para poder pintarlas después)
    for p in projects:
        og_image(p['cover'], ROOT / 'assets/img/og' / (p['slug'] + '.jpg'))
        for l in ('es', 'en'):
            write(PROJ[l] + p['slug'], build(tpl, title=t(p['title'], l)))

    for u in (ABOUT['es'], HOME['en'], ABOUT['en']):
        write(u, build(tpl, title='Ana Soria Ael'))

    # datos de Ana (los mismos de la portada), para reutilizarlos en las demás páginas
    home_ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S).group(1))
    person = next(n for n in home_ld['@graph'] if n.get('@type') == 'Person')

    # quita páginas de proyectos que ya no existen
    keep = {p['slug'] for p in projects}
    for d in [*(ROOT / PROJ['es']).iterdir(), *(ROOT / PROJ['en']).iterdir()]:
        if d.is_dir() and d.name not in keep:
            (d / 'index.html').unlink(missing_ok=True)
            try:
                d.rmdir()
            except OSError:
                pass

    # 3 · se abre cada página en un navegador, se copia lo pintado y se guarda ya pintada
    port = free_port()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '-d', str(ROOT)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            def capture(url):
                page.goto(f'http://localhost:{port}/{url}', wait_until='networkidle')
                page.wait_for_function("document.getElementById('app').hasAttribute('data-h')")
                h = page.evaluate('document.body.scrollHeight')
                for y in range(0, h + 900, 700):          # baja poco a poco para que carguen todas las fotos
                    page.evaluate(f'scrollTo(0, {y})')
                    page.wait_for_timeout(40)
                page.evaluate("""() => Promise.all([...document.images].filter(i => !i.complete).map(i =>
                    new Promise(r => { i.addEventListener('load', r); i.addEventListener('error', r); setTimeout(r, 8000); })))""")
                page.wait_for_timeout(200)
                got = page.evaluate("""() => ({
                    app: document.getElementById('app').innerHTML,
                    hash: document.getElementById('app').getAttribute('data-h'),
                    footer: document.getElementById('footer').innerHTML,
                    header: document.getElementById('topbar').innerHTML,
                    title: document.title,
                    desc: document.querySelector('meta[name=description]').content })""")
                return got

            for lang in ('es', 'en'):
                ctx = browser.new_context(viewport={'width': 1280, 'height': 900}, locale='es-ES' if lang == 'es' else 'en-GB')
                page = ctx.new_page()
                who = person if lang == 'es' else {**person, **PERSON_EN}
                site_node = {'@type': 'WebSite', '@id': WEB, 'url': SITE_URL, 'name': 'Ana Soria Ael'}

                def crumbs(name, full):
                    return {'@type': 'BreadcrumbList', 'itemListElement': [
                        {'@type': 'ListItem', 'position': 1, 'name': 'Ana Soria Ael', 'item': SITE_URL + ('en/' if lang == 'en' else '')},
                        {'@type': 'ListItem', 'position': 2, 'name': name, 'item': full}]}

                # portada (se quitan las medidas que app.js calcula para esta pantalla)
                got = capture(HOME[lang])
                home = re.sub(r'(<canvas\b[^>]*?) width="\d+" height="\d+"', r'\1', got['app'])
                home = re.sub(r'(<canvas\b[^>]*?) style="[^"]*"', r'\1', home)
                home = home.replace('quotes-slider is-scrollable', 'quotes-slider')
                home = re.sub(r'(<span class="quotes-bar" aria-hidden="true"><i)[^>]*>', r'\1>', home)
                if lang == 'es':
                    out = sub1(r'<main id="app" tabindex="-1">.*?</main>',
                               '<main id="app" tabindex="-1" data-prerender="' + got['hash'] + '">' + home + '</main>', tpl)
                    out = sub1(r'<footer class="footer" id="footer"></footer>',
                               '<footer class="footer" id="footer">' + got['footer'] + '</footer>', out)
                    out = sub1(r'(?<=<link rel="canonical" href="' + re.escape(SITE_URL) + r'">\n)', alternates('', 'en/'), out)
                    home_out = out   # se escribe al final: las demás páginas salen de la plantilla
                else:
                    full = SITE_URL + 'en/'
                    out = build(tpl, title=got['title'], desc=got['desc'], canonical=full, lang=lang, alt=('', 'en/'), header_html=got['header'],
                                og={'url': full, 'title': 'Ana Soria Ael', 'description': got['desc'],
                                    'image': absurl('assets/img/og-ael-en.png'), 'image:alt': OG_ALT_EN},
                                jsonld={'@context': 'https://schema.org', '@graph': [
                                    who, {**site_node, 'inLanguage': ['es', 'en'], 'author': {'@id': ANA}}]},
                                skip_href='/en/#app', app_html=home, app_hash=got['hash'], footer_html=got['footer'])
                    write('en/', out)
                print('✓', '/' + HOME[lang], '·', got['title'])

                # «Sobre mí»
                url = ABOUT[lang]
                got = capture(url)
                full = SITE_URL + url
                name = 'Sobre mí' if lang == 'es' else 'About me'
                jsonld = {'@context': 'https://schema.org', '@graph': [
                    {'@type': 'ProfilePage', '@id': full + '#perfil', 'url': full, 'name': got['title'],
                     'description': got['desc'], 'inLanguage': lang, 'mainEntity': {'@id': ANA}, 'isPartOf': {'@id': WEB}},
                    who, site_node, crumbs(name, full)]}
                og = {'url': full, 'title': name + ' · Ana Soria Ael', 'description': got['desc']}
                if lang == 'en':
                    og['image'] = absurl('assets/img/og-ael-en.png')
                    og['image:alt'] = OG_ALT_EN
                write(url, build(tpl, title=got['title'], desc=got['desc'], canonical=full, lang=lang, alt=(ABOUT['es'], ABOUT['en']),
                                 header_html=got['header'] if lang == 'en' else None, og=og, jsonld=jsonld, skip_href='/' + url + '#app',
                                 app_html=got['app'], app_hash=got['hash'], footer_html=got['footer']))
                print('✓', url, '·', got['title'])

                # proyectos
                for p in projects:
                    url = PROJ[lang] + p['slug'] + '/'
                    got = capture(url)
                    full = SITE_URL + url
                    title, summary = t(p['title'], lang), t(p.get('summary'), lang)
                    gallery = [g.get('src') if isinstance(g, dict) else g for g in (p.get('gallery') or [])]
                    keywords = [k for k in t(p.get('kind'), lang).split(' · ') if k]
                    if lang == 'es':   # las etiquetas de los proyectos solo están en español
                        keywords += [k for k in (t(p.get('tags')) or []) if k]
                    jsonld = {'@context': 'https://schema.org', '@graph': [
                        {'@type': 'CreativeWork', '@id': full + ('#proyecto' if lang == 'es' else '#project'), 'name': title, 'description': summary, 'url': full,
                         'image': [absurl(p['cover'])] + [absurl(g) for g in gallery[:6]],
                         'keywords': ', '.join(dict.fromkeys(keywords)), 'inLanguage': lang,
                         'author': {'@id': ANA}, 'creator': {'@id': ANA}, 'isPartOf': {'@id': WEB}},
                        who, site_node, crumbs(title, full)]}
                    write(url, build(tpl, title=got['title'], desc=got['desc'], canonical=full, lang=lang,
                                     alt=(PROJ['es'] + p['slug'] + '/', PROJ['en'] + p['slug'] + '/'),
                                     header_html=got['header'] if lang == 'en' else None,
                                     og={'url': full, 'title': title + ' · Ana Soria Ael', 'description': summary,
                                         'image': absurl('assets/img/og/' + p['slug'] + '.jpg'),
                                         'image:alt': title + ' · Ana Soria Ael'},
                                     jsonld=jsonld, skip_href='/' + url + '#app',
                                     app_html=got['app'], app_hash=got['hash'], footer_html=got['footer']))
                    print('✓', url, '·', got['title'])
                ctx.close()
            browser.close()
    finally:
        srv.terminate()

    (ROOT / 'index.html').write_text(home_out, encoding='utf-8')

    # 4 · mapa de la web
    today = datetime.date.today().isoformat()

    def entry(es, en, images):
        return one(es, es, en, images) + one(en, es, en, images)

    def one(loc, es, en, images):
        loc = SITE_URL + loc
        alts = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE_URL}{u}"/>' for h, u in (('es', es), ('en', en), ('x-default', es)))
        imgs = ''.join('\n    <image:image><image:loc>' + html.escape(i) + '</image:loc></image:image>' for i in dict.fromkeys(images))
        return f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>{alts}{imgs}\n  </url>\n'

    site = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml" '
           'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
    xml += entry(HOME['es'], HOME['en'], [absurl('assets/img/og-ael.png')])
    xml += entry(ABOUT['es'], ABOUT['en'], [absurl(site['about']['photo'])] if site.get('about', {}).get('photo') else [])
    for p in projects:
        gallery = [g.get('src') if isinstance(g, dict) else g for g in (p.get('gallery') or [])]
        after = [c['after'] for c in (p.get('compare') or []) if c.get('after')]
        xml += entry(PROJ['es'] + p['slug'] + '/', PROJ['en'] + p['slug'] + '/', [absurl(p['cover'])] + [absurl(x) for x in gallery + after])
    xml += '</urlset>\n'
    (ROOT / 'sitemap.xml').write_text(xml, encoding='utf-8')
    print('✓ sitemap.xml ·', 2 * (len(projects) + 2), 'páginas')


if __name__ == '__main__':
    if 'uc-main' in (ROOT / 'index.html').read_text(encoding='utf-8'):
        sys.exit('La web está en construcción: quítalo antes (git revert del commit «Web en construcción»).')
    main()

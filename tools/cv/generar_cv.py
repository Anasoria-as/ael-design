#!/usr/bin/env python3
"""Genera los CV en PDF (español e inglés) de Ana Soria Ael.

Uso, desde la carpeta de la web:   python3 tools/cv/generar_cv.py
Crea cv/CV_Ana_Soria_Ael_ES.pdf y cv/CV_Ana_Soria_Ael_EN.pdf (una página A4 cada uno), con el logo.
Versión con foto (en lugar del logo):   python3 tools/cv/generar_cv.py --foto RUTA_FOTO.png --salida CARPETA
(la foto, cuadrada y recortada en círculo; los PDF se guardan en CARPETA con «_foto» en el nombre).
Para cambiar textos, edita el diccionario CONTENT de abajo y vuelve a ejecutarlo.
Necesita Playwright (Chromium) y conexión a internet para las fuentes de Google (DM Serif Display, Inter y DM Mono, las de la web).
"""
import html
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
e = html.escape


def tx(s):
    """Texto escapado en el que «e-commerce» no se parte en dos líneas."""
    out = e(s)
    for w in ('e-commerce', 'E-commerce'):
        out = out.replace(w, f'<span class="nw">{w}</span>')
    return out

CONTACT = {
    'email': 'anasoria.as@gmail.com',
    'phone_es': '699 85 74 78', 'phone_en': '+34 699 85 74 78', 'tel': '+34699857478',
    'linkedin': 'linkedin.com/in/anasoriaael', 'web': 'anasoriaael.com',
}

CONTENT = {
    'es': {
        'file': 'CV_Ana_Soria_Ael_ES.pdf',
        'title': 'Ana Soria Ael · Directora de Arte & Especialista UX/UI',
        'role': 'Directora de Arte & Especialista UX/UI', 'chip': '+6 años en diseño',
        'h': {'contact': 'Contacto', 'skills': 'Habilidades', 'languages': 'Idiomas', 'profile': 'Perfil',
              'experience': 'Experiencia', 'projects': 'Proyectos destacados', 'education': 'Formación'},
        'labels': {'email': 'Email', 'phone': 'Teléfono', 'linkedin': 'LinkedIn', 'web': 'Portfolio', 'place': 'Ubicación'},
        'place': 'Madrid, España',
        'skills': [
            ('Diseño', ['Figma', 'UX/UI', 'Wireframes', 'Prototipado', 'Diseño responsive', 'E-commerce', 'Branding', 'Dirección de arte']),
            ('Frontend', ['HTML5', 'CSS3', 'Sass', 'Flexbox', 'Grid', 'JavaScript', 'GSAP', 'WordPress', 'Git · GitHub', 'VS Code']),
            ('IA generativa', ['Gemini · Nano Banana', 'ChatGPT', 'Claude', 'GitHub Copilot']),
            ('Marketing digital', ['SEO on-page', 'Google Analytics', 'Tag Manager', 'Mailchimp', 'Mailrelay']),
            ('Adobe, vídeo e impresión', ['Photoshop', 'Illustrator', 'InDesign', 'Lightroom', 'Premiere', 'Final Cut', 'Preimpresión', 'Gran formato']),
        ],
        'languages': [('Español', 'Nativo'), ('Inglés', 'B2')],
        'qr': ('anasoriaael.com', 'Escanea para ver mis proyectos'),
        'profile': 'Directora de arte y especialista UX/UI con más de 6 años de experiencia en diseño: branding, '
                   'e-commerce y, en los últimos años, diseño web y UX/UI. '
                   'Diseño interfaces en Figma, de la estructura al prototipo, para que sean bonitas pero sobre todo '
                   'fáciles de usar, y sé maquetarlas con HTML, CSS y JavaScript. Mi base es '
                   'la dirección de arte y la identidad visual: la IA generativa produce rápido, pero necesita criterio '
                   'estético para definir el concepto, mantener la coherencia de marca y corregir errores, y ahí entra mi perfil.',
        'jobs': [{
            'role': 'Responsable de Diseño Gráfico y Digital', 'dates': '2021 — 2026',
            'org': 'Vaukura / Cashdisplay · Grupo Herme', 'place': 'Madrid',
            'summary': 'De redes sociales a la web y el e-commerce, hasta llevar el diseño de las dos marcas.',
            'points': [
                'Diseño completo en Figma de vaukura.com (~400 productos) y rediseño de cashdisplay.com (~3.000) sobre '
                'la versión de la agencia de desarrollo, coordinando la implementación con equipos externos.',
                'Mantenimiento de WordPress: temas, páginas, fichas e incidencias resueltas con código.',
                'Dirección de arte de ambas marcas: identidad y logotipo de Vaukura, fotografía de producto con un método '
                'de edición propio, ambientes con IA generativa (Nano Banana), banners, newsletters, redes y SEO on-page.',
                'Gráfica para ferias y eventos: visual del stand, gran formato (roll-ups, pop-ups, expositores), '
                'preimpresión, presupuestos y organización del montaje.',
                'Coordinación de un equipo de diseño de hasta 4 personas: reparto y revisión de tareas.',
            ]}, {
            'role': 'Diseñadora Gráfica Junior', 'dates': '2020',
            'org': 'Hawork Studio', 'place': 'Madrid',
            'points': [
                'Identidades corporativas desde cero y cartelería para grandes eventos en Callao.',
            ]}, {
            'role': 'Diseñadora Gráfica · Prácticas', 'dates': '2018',
            'org': 'H2H', 'place': 'Milán, Italia',
            'points': [
                'Formatos, cartelería y piezas gráficas para campañas publicitarias, ferias y eventos.',
            ]}],
        'projects': [
            {'tag': 'P/01 · Diseño web · Figma', 'title': 'Web e-commerce de Vaukura',
             'text': 'Tienda online diseñada entera en Figma; es la que está publicada hoy.',
             'chips': ['Figma', 'UX/UI', 'E-commerce'], 'url': 'anasoriaael.com/proyectos/vaukura/'},
            {'tag': 'P/02 · Rediseño web · B2B', 'title': 'Web de Cashdisplay',
             'text': 'Refresh de marca y rediseño de una tienda B2B con unos 3.000 productos.',
             'chips': ['UX/UI', 'Rediseño', 'E-commerce B2B'], 'url': 'anasoriaael.com/proyectos/cashdisplay/'},
        ],
        'more': ('Más en mi portfolio', ['Eventos y gran formato', 'Coches para eventos', 'IA generativa']),
        'education': [
            ('2024 — 2025', 'Máster en Programación para Creativos', 'LABASAD'),
            ('2018 — 2020', 'CFGS Diseño y Edición de Publicaciones Impresas y Multimedia', 'IES Puerta Bonita'),
            ('2016 — 2018', 'CFGS Producción de Audiovisuales y Espectáculos', 'IES Puerta Bonita'),
        ],
    },
    'en': {
        'file': 'CV_Ana_Soria_Ael_EN.pdf',
        'title': 'Ana Soria Ael · Art Director & UX/UI Specialist',
        'role': 'Art Director & UX/UI Specialist', 'chip': '6+ years in design',
        'h': {'contact': 'Contact', 'skills': 'Skills', 'languages': 'Languages', 'profile': 'Profile',
              'experience': 'Experience', 'projects': 'Selected projects', 'education': 'Education'},
        'labels': {'email': 'Email', 'phone': 'Phone', 'linkedin': 'LinkedIn', 'web': 'Portfolio', 'place': 'Location'},
        'place': 'Madrid, Spain',
        'skills': [
            ('Design', ['Figma', 'UX/UI', 'Wireframes', 'Prototyping', 'Responsive design', 'E-commerce', 'Branding', 'Art direction']),
            ('Frontend', ['HTML5', 'CSS3', 'Sass', 'Flexbox', 'Grid', 'JavaScript', 'GSAP', 'WordPress', 'Git · GitHub', 'VS Code']),
            ('Generative AI', ['Gemini · Nano Banana', 'ChatGPT', 'Claude', 'GitHub Copilot']),
            ('Digital marketing', ['On-page SEO', 'Google Analytics', 'Tag Manager', 'Mailchimp', 'Mailrelay']),
            ('Adobe, video & print', ['Photoshop', 'Illustrator', 'InDesign', 'Lightroom', 'Premiere', 'Final Cut', 'Prepress', 'Large format']),
        ],
        'languages': [('Spanish', 'Native'), ('English', 'B2')],
        'qr': ('anasoriaael.com', 'Scan to see my projects'),
        'profile': 'Art director and UX/UI specialist with more than 6 years of experience in design: branding, '
                   'e-commerce and, in recent years, web and UX/UI design. '
                   'I design interfaces in Figma, from structure to prototype, so they look good but above all are easy '
                   'to use, and I can build them with HTML, CSS and JavaScript. My background is '
                   'art direction and visual identity: generative AI is fast, but it needs an eye for aesthetics to define '
                   'the concept, keep the brand consistent and fix mistakes, and that’s where I come in.',
        'jobs': [{
            'role': 'Graphic & Digital Design Lead', 'dates': '2021 — 2026',
            'org': 'Vaukura / Cashdisplay · Grupo Herme', 'place': 'Madrid',
            'summary': 'From social media to web and e-commerce, and on to leading design for both brands.',
            'points': [
                'Designed vaukura.com (~400 products) end to end in Figma and redesigned cashdisplay.com (~3,000) on '
                'top of the development agency’s version, coordinating the build with external teams.',
                'Hands-on WordPress maintenance: themes, pages, product listings and code-level fixes.',
                'Art direction for both brands: Vaukura’s identity and logo, product photography with my own editing '
                'method, generative AI room scenes (Nano Banana), banners, newsletters, social media and on-page SEO.',
                'Trade fair and event graphics: stand visuals, large format (roll-ups, pop-ups, displays), prepress, '
                'budgets and set-up planning.',
                'Coordinated a design team of up to 4 people: assigning and reviewing tasks.',
            ]}, {
            'role': 'Junior Graphic Designer', 'dates': '2020',
            'org': 'Hawork Studio', 'place': 'Madrid',
            'points': [
                'Corporate identities from scratch and signage for large events in central Madrid (Callao).',
            ]}, {
            'role': 'Graphic Designer · Internship', 'dates': '2018',
            'org': 'H2H', 'place': 'Milan, Italy',
            'points': [
                'Formats, posters and graphic pieces for advertising campaigns, trade fairs and events.',
            ]}],
        'projects': [
            {'tag': 'P/01 · Web design · Figma', 'title': 'Vaukura e-commerce website',
             'text': 'Online store designed end to end in Figma (structure, navigation, interface), now live.',
             'chips': ['Figma', 'UX/UI', 'E-commerce'], 'url': 'anasoriaael.com/proyectos/vaukura/'},
            {'tag': 'P/02 · Web redesign · B2B', 'title': 'Cashdisplay website',
             'text': 'Brand refresh and redesign of a B2B store with around 3,000 products.',
             'chips': ['UX/UI', 'Redesign', 'B2B e-commerce'], 'url': 'anasoriaael.com/proyectos/cashdisplay/'},
        ],
        'more': ('More in my portfolio', ['Events, trade fairs & large format', 'Cars for events', 'Generative AI']),
        'education': [
            ('2024 — 2025', 'Master’s in Creative Programming', 'LABASAD'),
            ('2018 — 2020', 'Higher Diploma in Print & Multimedia Publishing Design', 'IES Puerta Bonita'),
            ('2016 — 2018', 'Higher Diploma in Audiovisual & Live Events Production', 'IES Puerta Bonita'),
        ],
    },
}

CSS = """
/* Mismo estilo que anasoriaael.com: DM Serif Display (titulares), Inter (texto), DM Mono (etiquetas),
   barra lateral oscura y los pasteles de la web (amarillo, lila, rosa, azul y melocotón; dic 2026, sin coral ni verde). */
@page { size: 210mm 297mm; margin: 0; }   /* la hoja mide exactamente lo mismo que el diseño (sin línea blanca) */
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --ink: #1B1B1F; --muted: #5F6166; --side: #1B1B1F; --side-ink: #F4F3EF; --side-muted: #A9AAB0; --line: #D9D9D4;
        --y: #FFF480; --lav: #A5A1FF; --pink: #FAADD6; --peach: #FFC48C; --sky: #91E8F3; --cream: #FBF9F4;
        --serif: 'DM Serif Display', Georgia, serif; --sans: 'Inter', Arial, sans-serif; --mono: 'DM Mono', 'DejaVu Sans Mono', monospace; }
html, body { width: 210mm; height: 297mm; }
body { font-family: var(--sans); color: var(--ink); background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; -webkit-font-smoothing: antialiased; }
a { color: inherit; text-decoration: none; }
.page { display: grid; grid-template-columns: 234px 1fr; width: 210mm; height: 297mm; overflow: hidden; }

/* ---- barra lateral (oscura, como el pie de la web) ---- */
.side { background: var(--side); color: var(--side-ink); padding: 36px 28px 32px 30px; display: flex; flex-direction: column; }
.logo { font-family: var(--serif); font-size: 64px; line-height: .8; display: flex; align-items: flex-end; gap: 4px; color: var(--side-ink); }
.logo i { display: block; width: 12px; height: 12px; background: var(--y); margin-bottom: 2px; }
.foto { width: 104px; height: 104px; border-radius: 50%; object-fit: cover; display: block; box-shadow: 0 0 0 3px var(--y); }
.side h2 { font-family: var(--mono); font-weight: 500; font-size: 9.2px; line-height: 1.2; letter-spacing: .12em; text-transform: uppercase; color: var(--y); margin: 22px 0 8px; }
.side h2::before { content: '// '; color: var(--side-muted); }
.contact dt { font-size: 8.4px; color: var(--side-muted); line-height: 1.2; }
.contact dd { font-size: 10.2px; line-height: 1.3; margin-bottom: 6px; }
.group { font-family: var(--mono); font-size: 8.2px; letter-spacing: .06em; text-transform: uppercase; line-height: 1.2; color: var(--side-muted); margin: 9px 0 5px; display: flex; align-items: center; gap: 5px; }
.group::before { content: ''; width: 7px; height: 7px; background: var(--y); flex: none; }
.group:nth-of-type(5n+2)::before { background: var(--lav); }
.group:nth-of-type(5n+3)::before { background: var(--peach); }
.group:nth-of-type(5n+4)::before { background: var(--sky); }
.group:nth-of-type(5n)::before { background: var(--pink); }
.chips { display: flex; flex-wrap: wrap; gap: 4px 3px; }
.chip { font-size: 8.5px; line-height: 1; padding: 4px 6.5px 3.5px; border: 1px solid rgba(244,243,239,.38); border-radius: 999px; white-space: nowrap; }
.langs div { display: flex; justify-content: space-between; font-size: 10.2px; padding: 5px 0 6px; border-bottom: 1px solid rgba(244,243,239,.16); }
.langs div span:last-child { font-family: var(--mono); font-size: 9px; color: var(--side-muted); }
.qr { margin-top: auto; display: flex; align-items: center; gap: 12px; }
.qr-img { width: 80px; height: 80px; background: #fff; border-radius: 10px; padding: 7px; flex: none; }
.qr-img img { width: 100%; height: 100%; display: block; image-rendering: pixelated; }
.qr strong { display: block; color: var(--y); font-weight: 600; font-size: 11.2px; margin-bottom: 3px; }
.qr span { display: block; font-size: 8.9px; color: var(--side-muted); line-height: 1.35; }

/* ---- columna principal ---- */
.main { padding: 34px 42px 30px 38px; display: flex; flex-direction: column; }
.name { font-family: var(--serif); font-weight: 400; font-size: 46px; line-height: .95; letter-spacing: -.01em; }
.name span { display: flex; align-items: flex-end; gap: 3px; }
.name i { display: block; width: 8px; height: 8px; background: var(--y); box-shadow: inset 0 0 0 1px var(--ink); margin-bottom: 5px; }
.headline { display: flex; align-items: center; gap: 10px; margin-top: 12px; padding-bottom: 14px; border-bottom: 1px solid var(--ink); }
.role { font-size: 15.4px; font-weight: 600; letter-spacing: -.02em; }
/* subrayado «hecho a mano» como en la web: franja amarilla en la mitad de abajo del texto que asoma por los lados */
.role span { background: linear-gradient(transparent 55%, var(--y) 55%, var(--y) 92%, transparent 92%); padding: 0 .15em; -webkit-box-decoration-break: clone; box-decoration-break: clone; }
.badge { font-family: var(--mono); font-size: 9.2px; letter-spacing: .06em; text-transform: uppercase; background: var(--lav); color: var(--ink); border: 1px solid var(--ink); border-radius: 999px; padding: 4px 10px 3px; white-space: nowrap; }   /* recta */
.sec { margin-top: 18px; }
.sec-h { display: flex; align-items: center; gap: 8px; margin-bottom: 7px; }
.sq { width: 11px; height: 11px; border: 1px solid var(--ink); border-radius: 0; flex: none; }   /* recto, como el punto de «Ael.» */
.sec-h h2 { font-family: var(--serif); font-weight: 400; font-size: 19px; line-height: 1; letter-spacing: -.005em; }
.profile { font-size: 11.4px; line-height: 1.6; }
.nw { white-space: nowrap; }
/* trayectoria dentro de la empresa, en una línea debajo de la empresa */
.sum { font-size: 10.6px; line-height: 1.45; font-style: italic; margin-top: 3px; }
.job-top { display: grid; grid-template-columns: 1fr auto; align-items: start; column-gap: 10px; }
.job h3 { font-family: var(--serif); font-weight: 400; font-size: 15px; line-height: 1.15; }
/* fechas con el mismo subrayado «hecho a mano» que el título: franja amarilla en la mitad de abajo */
.dates { font-family: var(--mono); font-size: 8.8px; background: linear-gradient(transparent 55%, var(--y) 55%, var(--y) 92%, transparent 92%); padding: 0 .3em; justify-self: end; }
.org { font-size: 10.6px; color: var(--muted); font-weight: 500; margin-top: 2px; }
.place { font-family: var(--mono); font-size: 8.6px; color: var(--muted); text-align: right; margin-top: 3px; }
.job ul { list-style: none; margin-top: 7px; display: grid; gap: 4px; }
.job li { position: relative; padding-left: 14px; font-size: 11px; line-height: 1.52; }
.job + .job { margin-top: 7px; }
.job + .job ul { margin-top: 4px; }
.job li::before { content: ''; position: absolute; left: 0; top: .52em; width: 6px; height: 6px; background: var(--peach); box-shadow: inset 0 0 0 1px var(--ink); }
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
/* tarjetas «pegatina», como las recomendaciones de la web: borde fino que abajo es más grueso */
.card { border: 1px solid var(--ink); border-bottom-width: 4px; border-radius: 10px; padding: 11px 13px 11px; display: flex; flex-direction: column; }
.card:nth-child(1) { background: var(--peach); }
.card:nth-child(2) { background: var(--pink); }
.card .tag { font-family: var(--mono); font-size: 8.4px; letter-spacing: .04em; color: #3A3A40; }
.card h3 { font-family: var(--serif); font-weight: 400; font-size: 15px; line-height: 1.1; margin-top: 3px; }
.card p { font-size: 10.3px; line-height: 1.5; margin-top: 4px; }
.card .chips { margin-top: 8px; gap: 4px; }
.card .chip { border-color: rgba(27,27,31,.4); color: var(--ink); background: rgba(255,255,255,.35); font-size: 8.4px; padding: 4px 7px 3.5px; }
.card .link { font-family: var(--mono); font-size: 7.4px; letter-spacing: -.01em; margin-top: auto; padding-top: 9px; text-decoration: underline; text-underline-offset: 2px; word-break: break-all; }
.more { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; margin-top: 9px; font-size: 10.2px; line-height: 1.4; }
.more-l { font-family: var(--mono); font-size: 8.4px; letter-spacing: .04em; text-transform: uppercase; color: var(--muted); }
.more-i { display: inline-flex; align-items: center; gap: 5px; color: inherit; text-decoration: none; }
.more-i i { width: 7px; height: 7px; border: 1px solid var(--ink); display: inline-block; }
.edu { display: grid; gap: 10px; }
.edu div { display: grid; grid-template-columns: 96px 1fr; align-items: baseline; }
.edu .y { font-family: var(--mono); font-size: 8.8px; color: var(--muted); }
.edu b { display: block; font-size: 11.2px; font-weight: 600; letter-spacing: -.01em; }
.edu small { display: block; font-size: 10px; color: var(--muted); }
"""


def build(lang, photo=None):
    c = CONTENT[lang]
    h, L = c['h'], c['labels']
    phone = CONTACT['phone_es' if lang == 'es' else 'phone_en']
    skills = ''.join(f'<p class="group">{e(g)}</p><div class="chips">' + ''.join(f'<span class="chip">{e(s)}</span>' for s in items) + '</div>'
                     for g, items in c['skills'])
    langs = ''.join(f'<div><span>{e(a)}</span><span>{e(b)}</span></div>' for a, b in c['languages'])
    jobs = ''.join(
        f'<div class="job"><div class="job-top"><h3>{e(j["role"])}</h3><span class="dates">{e(j["dates"])}</span>'
        f'<span class="org">{e(j["org"])}</span><span class="place">{e(j["place"])}</span></div>'
        + (f'<p class="sum">{e(j["summary"])}</p>' if j.get('summary') else '') +
        '<ul>' + ''.join(f'<li>{tx(p)}</li>' for p in j['points']) + '</ul></div>' for j in c['jobs'])
    # resto de proyectos de la web, en una línea: «Más en mi portfolio: ■ Eventos… ■ Coches… ■ IA…»
    more = ''
    if c.get('more'):
        lab, items = c['more']
        more = (f'<p class="more"><span class="more-l">{e(lab)}</span>' +
                ''.join(f'<a class="more-i" href="https://anasoriaael.com/proyectos/{slug}/"><i style="background:var(--{col})"></i>{e(it)}</a>'
                        for it, col, slug in zip(items, ['peach', 'sky', 'pink'], ['eventos-ferias', 'coches-eventos', 'books-ia'])) + '</p>')
    cards = ''.join(
        f'<div class="card"><span class="tag">{e(p["tag"])}</span><h3>{e(p["title"])}</h3><p>{tx(p["text"])}</p>'
        '<div class="chips">' + ''.join(f'<span class="chip">{e(x)}</span>' for x in p['chips']) + '</div>'
        f'<a class="link" href="https://{e(p["url"])}">↗ {e(p["url"].rstrip("/"))}</a></div>' for p in c['projects'])
    edu = ''.join(f'<div><span class="y">{e(y)}</span><span><b>{e(t)}</b><small>{e(s)}</small></span></div>' for y, t, s in c['education'])
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{e(c['title'])}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Serif+Display&family=Inter:wght@400;500;600&display=swap">
<style>{CSS}</style></head>
<body><div class="page">
<aside class="side">
  {f'<img class="foto" src="{photo}" alt="Ana Soria Ael">' if photo else '<div class="logo" aria-label="Ael.">Ael<i></i></div>'}
  <h2>{e(h['contact'])}</h2>
  <dl class="contact">
    <dt>{e(L['email'])}</dt><dd><a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a></dd>
    <dt>{e(L['phone'])}</dt><dd><a href="tel:{CONTACT['tel']}">{e(phone)}</a></dd>
    <dt>{e(L['linkedin'])}</dt><dd><a href="https://www.{CONTACT['linkedin']}">{CONTACT['linkedin']}</a></dd>
    <dt>{e(L['web'])}</dt><dd><a href="https://{CONTACT['web']}/">{CONTACT['web']}</a></dd>
    <dt>{e(L['place'])}</dt><dd>{e(c['place'])}</dd>
  </dl>
  <h2>{e(h['skills'])}</h2>{skills}
  <h2>{e(h['languages'])}</h2><div class="langs">{langs}</div>
  <a class="qr" href="https://{CONTACT['web']}/"><span class="qr-img"><img src="qr-anasoriaael.png" alt=""></span>
    <span><strong>{e(c['qr'][0])}</strong><span>{e(c['qr'][1])}</span></span></a>
</aside>
<main class="main">
  <h1 class="name"><span>Ana Soria</span><span>Ael<i></i></span></h1>
  <div class="headline"><span class="role"><span>{e(c['role'])}</span></span><span class="badge">{e(c['chip'])}</span></div>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--y)"></span><h2>{e(h['profile'])}</h2></div><p class="profile">{tx(c['profile'])}</p></section>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--lav)"></span><h2>{e(h['experience'])}</h2></div>{jobs}</section>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--pink)"></span><h2>{e(h['projects'])}</h2></div><div class="cards">{cards}</div>{more}</section>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--sky)"></span><h2>{e(h['education'])}</h2></div><div class="edu">{edu}</div></section>
</main>
</div></body></html>"""


def main():
    args = sys.argv[1:]
    photo = Path(args[args.index('--foto') + 1]).resolve().as_uri() if '--foto' in args else None
    outdir = Path(args[args.index('--salida') + 1]).resolve() if '--salida' in args else ROOT / 'cv'
    outdir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 794, 'height': 1123})
        for lang in ('es', 'en'):
            src = HERE / (f'cv_{lang}_foto.html' if photo else f'cv_{lang}.html')
            src.write_text(build(lang, photo), encoding='utf-8')
            page.goto(src.as_uri())
            page.wait_for_load_state('networkidle')
            page.evaluate('document.fonts.ready')
            page.wait_for_timeout(300)
            # lo último de cada columna tiene que quedar dentro de la hoja (1123 px de alto)
            over = page.evaluate("""() => ({ main: Math.round(document.querySelector('.main > :last-child').getBoundingClientRect().bottom - 1093),
                side: Math.round(document.querySelector('.qr').getBoundingClientRect().bottom - 1093) })""")
            print('  margen libre abajo (px):', {k: -v for k, v in over.items()})
            if over['main'] > 0 or over['side'] > 0:
                print(f'⚠ {lang}: el contenido no cabe en una página', over)
            out = outdir / (CONTENT[lang]['file'].replace('.pdf', '_foto.pdf') if photo else CONTENT[lang]['file'])
            page.pdf(path=str(out), prefer_css_page_size=True, print_background=True, margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'})
            print('✓', out)
        browser.close()


if __name__ == '__main__':
    main()

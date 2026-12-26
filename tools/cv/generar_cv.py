#!/usr/bin/env python3
"""Genera los CV en PDF (español e inglés) de Ana Soria Ael.

Uso, desde la carpeta de la web:   python3 tools/cv/generar_cv.py
Crea cv/CV_Ana_Soria_Ael_ES.pdf y cv/CV_Ana_Soria_Ael_EN.pdf (una página A4 cada uno), con el logo.
Versión con foto (en lugar del logo):   python3 tools/cv/generar_cv.py --foto RUTA_FOTO.png --salida CARPETA
(la foto, cuadrada y recortada en círculo; los PDF se guardan en CARPETA con «_foto» en el nombre).
Para cambiar textos, edita el diccionario CONTENT de abajo y vuelve a ejecutarlo.
Necesita Playwright (Chromium). Las fuentes de la web (DM Serif Display, Inter y DM Mono) van en tools/cv/fonts, sin internet.
Versión ATS con diseño (una columna, la leen bien los programas de selección):   python3 tools/cv/generar_cv.py --ats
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

# Fuentes locales (estáticas, para que el PDF no lleve fuentes Type 3 y los programas de selección lean bien el texto)
FONTS = [('Inter', 400, 'Inter-Regular.ttf'), ('Inter', 500, 'Inter-Medium.ttf'), ('Inter', 600, 'Inter-SemiBold.ttf'),
         ('DM Serif Display', 400, 'DMSerifDisplay-Regular.ttf'), ('DM Mono', 400, 'DMMono-Regular.ttf'), ('DM Mono', 500, 'DMMono-Medium.ttf')]
FONT_CSS = ''.join(f"@font-face {{ font-family: '{fam}'; font-weight: {w}; font-style: normal; src: url('{(HERE / 'fonts' / f).as_uri()}') format('truetype'); }}\n"
                   for fam, w, f in FONTS)
# Logo «Ael» dibujado como trazado (DM Serif Display): así los programas no leen «Ael» antes del nombre
LOGO_SVG = ('<div class="logo" aria-hidden="true"><svg class="logo-svg" viewBox="8 -701 1411 716" width="90" height="46">'
            '<path fill="currentColor" d="M8 0V-10L33 -19Q53 -27 64.0 -38.5Q75 -50 82 -71L288 -662H373L576 -67Q584 -45 594.0 -33.5Q604 -22 625 -14L637 -10V0H383V-10L398 -15Q419 -23 423.5 -37.5Q428 -52 422 -72L375 -216H153L105 -75Q98 -53 100.5 -40.0Q103 -27 124 -19L146 -10V0ZM160 -236H369L268 -547ZM921 -496Q986 -496 1032.0 -469.5Q1078 -443 1102.5 -397.5Q1127 -352 1127 -294Q1127 -283 1126.0 -271.5Q1125 -260 1122 -251H824Q825 -143 862.5 -95.5Q900 -48 974 -48Q1024 -48 1055.0 -64.0Q1086 -80 1113 -111L1123 -102Q1092 -47 1040.5 -16.0Q989 15 917 15Q846 15 791.0 -15.5Q736 -46 705.0 -103.0Q674 -160 674 -239Q674 -321 710.0 -378.5Q746 -436 802.5 -466.0Q859 -496 921 -496ZM918 -476Q889 -476 868.5 -458.5Q848 -441 836.5 -396.5Q825 -352 824 -271H995Q1005 -380 987.0 -428.0Q969 -476 918 -476ZM1180 0V-10L1192 -14Q1228 -26 1228 -64V-599Q1228 -619 1220.0 -629.5Q1212 -640 1192 -645L1179 -648V-658L1362 -701L1374 -692L1370 -552V-210Q1370 -173 1370.5 -136.5Q1371 -100 1371 -64Q1371 -44 1379.0 -31.5Q1387 -19 1406 -13L1419 -10V0Z"/></svg><i></i></div>')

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
/* en el HTML va primero la columna principal (para que se lea antes), pero se ve a la derecha */
.page > .side { grid-column: 1; grid-row: 1; } .page > .main { grid-column: 2; grid-row: 1; } .logo-svg { display: block; }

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
.role span { background: linear-gradient(var(--y), var(--y)) no-repeat 0 87% / 100% 37%; padding: 0 .15em; -webkit-box-decoration-break: clone; box-decoration-break: clone; }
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
.dates { font-family: var(--mono); font-size: 8.8px; background: linear-gradient(var(--y), var(--y)) no-repeat 0 87% / 100% 37%; padding: 0 .3em; justify-self: end; }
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
<style>{FONT_CSS}{CSS}</style></head>
<body><div class="page">
<main class="main">
  <h1 class="name"><span>Ana Soria</span><span>Ael<i></i></span></h1>
  <div class="headline"><span class="role"><span>{e(c['role'])}</span></span><span class="badge">{e(c['chip'])}</span></div>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--y)"></span><h2>{e(h['profile'])}</h2></div><p class="profile">{tx(c['profile'])}</p></section>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--lav)"></span><h2>{e(h['experience'])}</h2></div>{jobs}</section>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--pink)"></span><h2>{e(h['projects'])}</h2></div><div class="cards">{cards}</div>{more}</section>
  <section class="sec"><div class="sec-h"><span class="sq" style="background:var(--sky)"></span><h2>{e(h['education'])}</h2></div><div class="edu">{edu}</div></section>
</main>
<aside class="side">
  {f'<img class="foto" src="{photo}" alt="Ana Soria Ael">' if photo else LOGO_SVG}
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
</div></body></html>"""


# Versión «ATS con diseño»: una columna, texto real y sin tablas ni iconos, para que la lean bien los programas de
# selección, pero con la identidad «Ael.»: tipografías de la web, cuadraditos de color y subrayado amarillo.
ATS_DESIGN_CSS = """
@page { size: 210mm 297mm; margin: 13mm 16mm 12mm; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --y: #FFF480; --lav: #A5A1FF; --pink: #FAADD6; --sky: #91E8F3; --peach: #FFC48C; --ink: #1B1B1F; --grey: #66666c; }
body { font-family: 'Inter', Arial, sans-serif; font-size: 9.4pt; line-height: 1.38; color: var(--ink); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
a { color: inherit; text-decoration: none; }
.head { padding-bottom: 8pt; border-bottom: 1.2pt solid var(--ink); }
h1 { font-family: 'DM Serif Display', serif; font-weight: 400; font-size: 28pt; line-height: 1; letter-spacing: -.01em; }
h1 .sq { display: inline-block; width: 7pt; height: 7pt; margin-left: 2pt; background: var(--y); border: .8pt solid var(--ink); }
.role { display: inline-block; margin-top: 7pt; font-size: 11.5pt; font-weight: 600;
        background: linear-gradient(var(--y), var(--y)) no-repeat 0 87% / 100% 37%; }
.contact { margin-top: 5pt; font-family: 'DM Mono', monospace; font-size: 7.9pt; color: var(--grey); white-space: nowrap; }
h2 { display: flex; align-items: center; gap: 6pt; font-family: 'DM Serif Display', serif; font-weight: 400; font-size: 14.5pt;
     line-height: 1.1; margin: 10pt 0 4pt; }
h2::before { content: ''; width: 7.5pt; height: 7.5pt; border: .8pt solid var(--ink); background: var(--c, var(--y)); flex: none; }
.s1 { --c: var(--y); } .s2 { --c: var(--lav); } .s3 { --c: var(--pink); } .s4 { --c: var(--sky); } .s5 { --c: var(--peach); } .s6 { --c: var(--y); }
.job { margin-bottom: 7pt; page-break-inside: avoid; }
.jh { display: flex; justify-content: space-between; align-items: baseline; gap: 10pt; }
.jh h3 { font-family: 'DM Serif Display', serif; font-weight: 400; font-size: 12pt; }
.dates { font-family: 'DM Mono', monospace; font-size: 8.4pt; white-space: nowrap;
         background: linear-gradient(var(--y), var(--y)) no-repeat 0 100% / 100% 42%; padding: 0 2pt; }
.meta { font-size: 9pt; color: var(--grey); }
ul { list-style: none; margin-top: 3pt; }
li { position: relative; padding-left: 12pt; margin-bottom: 1.6pt; }
li::before { content: ''; position: absolute; left: 1pt; top: .52em; width: 4.5pt; height: 4.5pt; border: .7pt solid var(--ink); background: var(--peach); }
.proj { padding: 3pt 0 3pt 9pt; margin-bottom: 5pt; border-left: 4pt solid var(--c); page-break-inside: avoid; }
.proj b { font-family: 'DM Serif Display', serif; font-weight: 400; font-size: 11.5pt; }
.proj a { font-family: 'DM Mono', monospace; font-size: 8.2pt; color: var(--grey); }
.p1 { --c: var(--y); } .p2 { --c: var(--lav); } .p3 { --c: var(--pink); }
.edu { display: flex; justify-content: space-between; gap: 10pt; margin-bottom: 2.5pt; }
.edu span:last-child { font-family: 'DM Mono', monospace; font-size: 8.4pt; color: var(--grey); white-space: nowrap; }
.skill { margin-bottom: 2.5pt; }
.skill b { font-family: 'DM Mono', monospace; font-weight: 500; font-size: 8.4pt; letter-spacing: .04em; text-transform: uppercase; }
"""


def build_ats_design(lang):
    c = CONTENT[lang]
    h = c['h']
    d = lambda s: s.replace('—', '-').replace('–', '-')
    contact = ' | '.join([
        e(c['place']),
        f'<a href="mailto:{CONTACT["email"]}">{CONTACT["email"]}</a>',
        f'<a href="tel:{CONTACT["tel"]}">{e(CONTACT["phone_en"])}</a>',
        f'<a href="https://www.{CONTACT["linkedin"]}">{CONTACT["linkedin"]}</a>',
        f'<a href="https://{CONTACT["web"]}/">{CONTACT["web"]}</a>'])
    jobs = ''.join(
        f'<div class="job"><div class="jh"><h3>{e(j["role"])}</h3><span class="dates">{e(d(j["dates"]))}</span></div>'
        f'<p class="meta">{e(j["org"])} | {e(j["place"])}</p>'
        '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in j['points']) + '</ul></div>' for j in c['jobs'])
    projects = ''.join(
        f'<div class="proj p{i}"><b>{e(x["title"])}</b><p>{e(x["text"])} <a href="https://{e(x["url"])}">{e(x["url"].rstrip("/"))}</a></p></div>'
        for i, x in enumerate(c['projects'], 1))
    edu = ''.join(f'<p class="edu"><span><b>{e(t)}</b> | {e(s)}</span><span>{e(d(y))}</span></p>' for y, t, s in c['education'])
    skills = ''.join(f'<p class="skill"><b>{e(g)}:</b> {e(", ".join(items))}</p>' for g, items in c['skills'])
    langs = ', '.join(f'{e(a)} ({e(b)})' for a, b in c['languages'])
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{e(c['title'])}</title>
<style>{FONT_CSS}{ATS_DESIGN_CSS}</style></head><body>
<div class="head"><h1>Ana Soria Ael<span class="sq"></span></h1>
<p class="role">{e(c['role'])}</p>
<p class="contact">{contact}</p></div>
<h2 class="s1">{e(h['profile'])}</h2><p>{e(c['profile'])}</p>
<h2 class="s2">{e(h['experience'])}</h2>{jobs}
<h2 class="s3">{e(h['projects'])}</h2>{projects}
<h2 class="s4">{e(h['skills'])}</h2>{skills}
<h2 class="s5">{e(h['education'])}</h2>{edu}
<h2 class="s6">{e(h['languages'])}</h2><p>{langs}</p>
</body></html>"""


def render_ats(lang, outdir, page, design=True):
    """Crea la versión ATS con diseño (CV_…_ATS.pdf) con el contenido que tenga CONTENT[lang] en ese momento."""
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    name = CONTENT[lang]['file'].replace('.pdf', '_ATS.pdf')
    src = outdir / name.replace('.pdf', '.html')
    src.write_text(build_ats_design(lang), encoding='utf-8')
    page.goto(src.as_uri())
    page.wait_for_load_state('networkidle')
    page.evaluate('document.fonts.ready')
    page.wait_for_timeout(300)
    page.pdf(path=str(outdir / name), prefer_css_page_size=True, print_background=True)
    return outdir / name


def main():
    args = sys.argv[1:]
    photo = Path(args[args.index('--foto') + 1]).resolve().as_uri() if '--foto' in args else None
    outdir = Path(args[args.index('--salida') + 1]).resolve() if '--salida' in args else ROOT / 'cv'
    outdir.mkdir(parents=True, exist_ok=True)
    if '--ats' in args:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(); page = browser.new_page()
            for lang in ('es', 'en'):
                print('✓', render_ats(lang, outdir, page))
            browser.close()
        return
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

#!/usr/bin/env python3
"""Boflex header (dark bar: logo, menu, Pedir orçamento) and footer. Runs from the workspace root on the dev machine.
Keeps the Wix ids of the header/footer sections, the logo and the menu so the editor keeps its mapping."""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

G = 'packages/site-app/src/global'
H = G + '/components/Header_mb7ogqqn'
FT = G + '/components/Footer_kbgakgyt'
MEDIA = load_media()
MQL = '@media (--variants-mqxfr2bo1) {\n'


def flat_blocks(css, ind=''):
    return re.findall(r'(%s\.[\w-]+[^{\n]*\{.*?\n%s\})' % (ind, ind), css, re.S)


def split_css(path):
    css = open(path).read()
    i = css.find('@media')
    return (css, '') if i < 0 else (css[:i], css[i:])


def dedent(s, n):
    return '\n'.join(l[n:] if l.startswith(' ' * n) else l for l in s.split('\n'))


# ---------------- header
src = open(H + '/structure.jsx').read()
mm = re.search(r'^( *)<Menu\b.*?^\1/>', src, re.S | re.M)
MENU_JSX = dedent(mm.group(0), len(mm.group(1)))
LOGO_JSX = """<SiteLogo
    id="comp-mvjn9k3a"
    className="comp-mvjn9k3a"
    mediaType={'image'}
    image={{ name: 'logo-boflex-branco.png', uri: '%s', width: %d, height: %d, alt: 'Boflex Componentes Elétricos' }}
    a11y={{ ariaLabel: 'Boflex, página inicial' }}
    link={{ target: '_self', href: '/' }}
/>""" % MEDIA['logo-boflex-branco']

P = Page(MEDIA)
AR = [('aspect-ratio', '800 / 289')]
root = El('Root', 'comp-mdr142kt', children=[
    raw('comp-mvjn9k3a', LOGO_JSX, ["import { SiteLogo } from '@origami-wrappers/wixEditorElements/sitelogo'"],
        w=138, wm=111, al='center', xcss=AR, xcssm=AR),
    raw('comp-mu1byz6d', MENU_JSX, ["import { Menu } from '@origami-wrappers/wixEditorElements/menu'",
                                    "import CUSTOM_MAIN_MENU from '../../../global/menus/CUSTOM_MAIN_MENU'"],
        w='max-content', wm='max-content', js='end', jsm='end', al='center', mr=34, mrm=0),
    btn('hdr-cta', 'Pedir orçamento', 'header', link='/contactos', w='max-content', js='end', al='center', hidem=True,
        xs=[('padding-top', 11), ('padding-bottom', 11), ('padding-inline-start', 20), ('padding-inline-end', 20)]),
], section=True, bg=DARKER, cols=['max-content', FR, 'max-content'], colsm=[FR, 'max-content'], cgap=0, cgapm=16, gap=0, gapm=0,
    pad=(23, SIDE, 23, SIDE), padm=(14, SIDEM, 14, SIDEM))
inner = P.container(root, 'comp-mdr142kt', 12)

imps = P.imports(["import { Header } from '@wix/origami-system-components/Header'",
                  "import { HeaderSection } from '@wix/origami-system-components/HeaderSection'",
                  "import { Background } from '@origami-wrappers/wixSystemElements/background'",
                  "import InternalContainer from '@wix/origami-system-components/InternalContainer'",
                  "import { media } from '@wix/sdk'", "import { svg } from '@wix/origami-runtime'"])
jsx = '\n'.join(imps) + '\n\nexport const Structure = ({ id, className }) => (\n    <Header id={id} className={className}>\n' \
      '        {/** @name "Header" */}\n        <HeaderSection id="comp-mb7ogqqn" className="comp-mb7ogqqn">\n' \
      + inner + '\n        </HeaderSection>\n    </Header>\n)\n'

lay_d, lay_m = split_css(H + '/layout.css')
KEEP_L = ('comp-mb7ogqqn', 'comp-mu1byz6q2', 'comp-mu1byz6q3')
keep_d = [b for b in flat_blocks(lay_d) if b.split(' ')[0][1:] in KEEP_L]
keep_m = [b for b in flat_blocks(lay_m, '    ') if b.strip().split(' ')[0][1:] in KEEP_L]
layout = '\n'.join(keep_d + P.L) + '\n' + MQL + '\n'.join(keep_m) + '\n' + indent('\n'.join(P.LM)) + '\n}\n'

sty_d, sty_m = split_css(H + '/style.css')
DROP = ('.navbar', '.item', '.dropdown', '.item-label')


def keep_style(b):
    sel = b.strip().split(' {')[0].split('{')[0].strip()
    if not sel.startswith('.comp-mu1byz6d'):
        return False
    parts = sel.split(' ')
    return len(parts) == 1 or not any(parts[1].startswith(x) for x in DROP)


ITEM = 'normal normal 500 --spx(15)/1.2em barlow-v2'
MENU_D = """.comp-mu1byz6d .navbar {
    --spx-ref-width: 1440;
    --spx-resolver-type: scale;
    background-color: transparent;
    box-shadow: none;
    padding-top: --spx(0);
    padding-bottom: --spx(0);
    padding-inline-start: --spx(0);
    padding-inline-end: --spx(0);
    --container-align: center;
    --menu-items-column-gap: --spx(15);
    --menu-items-row-gap: 6px;
    --vertical-dropdown-display: expandCollapse;
    --items-width: fitToText;
    --item-divider-width: 0px
}
.comp-mu1byz6d .item {
    --spx-ref-width: 1440;
    --spx-resolver-type: scale;
    background-color: transparent;
    text-transform: none;
    column-gap: --spx(8);
    padding-top: --spx(12);
    padding-bottom: --spx(10);
    padding-inline-start: --spx(0);
    padding-inline-end: --spx(0);
    border-bottom: --spx(2) solid transparent;
    color: var(--wst-base-1-color);
    font: %(item)s;
    letter-spacing: 0.03em;
    --item-icon-size: --spx(9);
    --item-icon-color: var(--wst-base-1-color)
}
.comp-mu1byz6d .item-label {
    --spx-ref-width: 1440;
    --spx-resolver-type: scale;
    text-decoration-line: none;
    text-transform: none;
    color: var(--wst-base-1-color);
    font: %(item)s;
    letter-spacing: 0.03em
}
.comp-mu1byz6d .item.menu__item--selected {
    border-bottom: --spx(2) solid var(--wst-accent-1-color)
}
.comp-mu1byz6d .item.menu__item--hover {
    border-bottom: --spx(2) solid var(--wst-accent-1-color)
}
.comp-mu1byz6d .item.menu__item--selected .item-label {
    text-decoration-line: none
}
.comp-mu1byz6d .item.menu__item--hover .item-label {
    text-decoration-line: none
}
.comp-mu1byz6d .dropdown {
    --spx-ref-width: 1440;
    --spx-resolver-type: scale;
    --anchor: menuItem;
    --align: start;
    --item-position: start;
    --columns-number: 1;
    --items-width: fitToText;
    --space-above: 8px;
    --dropdown-container-background: var(--wst-accent-2-color);
    --dropdown-container-border-top-style: solid;
    --dropdown-container-border-bottom-style: solid;
    --dropdown-container-border-inline-start-style: solid;
    --dropdown-container-border-inline-end-style: solid;
    --dropdown-container-border-top-width: 2px;
    --dropdown-container-border-bottom-width: 0px;
    --dropdown-container-border-inline-start-width: 0px;
    --dropdown-container-border-inline-end-width: 0px;
    --dropdown-container-border-top-color: var(--wst-accent-1-color);
    --dropdown-container-border-bottom-color: transparent;
    --dropdown-container-border-inline-start-color: transparent;
    --dropdown-container-border-inline-end-color: transparent;
    --dropdown-container-border-start-start-radius: --spx(0);
    --dropdown-container-border-start-end-radius: --spx(0);
    --dropdown-container-border-end-start-radius: --spx(0);
    --dropdown-container-border-end-end-radius: --spx(0);
    --dropdown-container-padding-top: --spx(16);
    --dropdown-container-padding-bottom: --spx(16);
    --dropdown-container-padding-inline-start: --spx(20);
    --dropdown-container-padding-inline-end: --spx(28);
    --dropdown-menu-item-vertical-spacing: 14px;
    --dropdown-menu-item-horizontal-spacing: 0px;
    --dropdown-menu-item-container-align: start
}
.comp-mu1byz6d .dropdown-item {
    --spx-ref-width: 1440;
    --spx-resolver-type: scale;
    background-color: transparent;
    text-transform: none;
    color: var(--wst-base-1-color);
    font: normal normal 400 --spx(16)/1.3em barlow-v2;
    letter-spacing: 0.01em;
    --dropdown-menu-item-padding-top: --spx(0);
    --dropdown-menu-item-padding-bottom: --spx(0);
    --dropdown-menu-item-padding-inline-start: --spx(0);
    --dropdown-menu-item-padding-inline-end: --spx(0)
}
.comp-mu1byz6d .dropdown-sub-item {
    --spx-ref-width: 1440;
    --spx-resolver-type: scale;
    text-transform: none;
    color: var(--wst-base-1-color);
    font: normal normal 400 --spx(16)/1.3em barlow-v2
}""" % {'item': ITEM}

MENU_M = """.comp-mu1byz6d .navbar {
    --spx-ref-width: 390;
    --spx-resolver-type: scale;
    background-color: transparent;
    --container-align: start;
    --menu-items-row-gap: --spx(6);
    --vertical-dropdown-display: alwaysOpen
}
.comp-mu1byz6d .item {
    --spx-ref-width: 390;
    --spx-resolver-type: scale;
    padding-top: --spx(8);
    padding-bottom: --spx(8);
    border-bottom: --spx(0) solid transparent;
    color: var(--wst-base-1-color);
    font: normal normal 400 --spx(24)/1.25em barlow-v2;
    --item-icon-color: var(--wst-base-1-color)
}
.comp-mu1byz6d .item-label {
    --spx-ref-width: 390;
    --spx-resolver-type: scale;
    color: var(--wst-base-1-color);
    font: normal normal 400 --spx(24)/1.25em barlow-v2
}
.comp-mu1byz6d .dropdown {
    --spx-ref-width: 390;
    --spx-resolver-type: scale;
    --dropdown-container-background: transparent;
    --dropdown-container-border-top-width: 0px;
    --dropdown-container-padding-top: --spx(4);
    --dropdown-container-padding-bottom: --spx(8);
    --dropdown-container-padding-inline-start: --spx(18);
    --dropdown-container-padding-inline-end: --spx(0)
}
.comp-mu1byz6d .dropdown-item {
    --spx-ref-width: 390;
    --spx-resolver-type: scale;
    color: var(--wst-accent-3-color);
    font: normal normal 400 --spx(18)/1.3em barlow-v2
}"""

sd = [b for b in flat_blocks(sty_d) if keep_style(b)]
sm = [b for b in flat_blocks(sty_m, '    ') if keep_style(b)]


def tidy(b):
    """Template menu on a dark bar: white icons, dark full-screen panel, no hairline frames, 44px touch areas."""
    sel = b.strip().split(' {')[0]
    b = b.replace('--overlay-background: #FFFFFF', '--overlay-background: #0E1114')
    b = b.replace('--fill: var(--wst-base-2-color)', '--fill: var(--wst-base-1-color)').replace('--fill: #31190F', '--fill: #FFFFFF')
    for name, isz, py, ps in (('open', 26, 9, 18), ('close', 22, 11, 22)):
        r = '.comp-mu1byz6d .button.hamburger-%s-button' % name
        if sel == r:
            b = b.replace('solid rgba(49, 25, 15, 1)', 'solid transparent')
            b = b.replace('padding-top: --spx(0);', 'padding-top: --spx(%d);' % py)
            b = b.replace('padding-bottom: --spx(0);', 'padding-bottom: --spx(%d);' % py)
            b = b.replace('padding-inline-start: --spx(0);', 'padding-inline-start: --spx(%d);' % ps)
        elif sel == r + ' .animated-icon.animated-icon':
            b = re.sub(r'--size: --spx\(\d+\)', '--size: --spx(%d)' % isz, b)
    return b


sd = [tidy(b) if '.hamburger-menu' in b.split('{')[0] else b for b in sd]
sm = [tidy(b) for b in sm]
style = '\n'.join(sd + [MENU_D] + P.S) + '\n' + MQL + '\n'.join(sm) + '\n' + indent('\n'.join([MENU_M] + P.SM)) + '\n}\n'
for name, s in (('structure.jsx', jsx), ('layout.css', layout), ('style.css', style)):
    open(H + '/' + name, 'w').write(s.replace('comp-mdr142kt-bg', 'comp-mlj8v94e'))

R = lambda href: {'target': '_self', 'href': href}
menu = {'name': 'Custom Main Menu', 'items': [
    {'label': 'Início', 'link': R('/')},
    {'label': 'Sobre nós', 'link': R('/sobre-nos')},
    {'label': 'Produtos', 'link': R('/produtos'), 'items': [
        {'label': 'Caminhos de cabos', 'link': R('/caminhos-de-cabos')},
        {'label': 'Fixação', 'link': R('/fixacao')},
        {'label': 'Tubos', 'link': R('/tubos')},
    ]},
    {'label': 'Sustentabilidade', 'link': R('/sustentabilidade')},
    {'label': 'Guias técnicos', 'link': R('/guias-tecnicos')},
    {'label': 'Contactos', 'link': R('/contactos')},
]}
if '--home-only' in sys.argv:   # before the other pages exist, the menu can only point at Home
    menu['items'] = menu['items'][:1]
json.dump(menu, open(G + '/menus/CUSTOM_MAIN_MENU.json', 'w'), ensure_ascii=False)
print('header ok', len(jsx), len(layout), len(style))

# ---------------- footer
P2 = Page(MEDIA)
W16 = 'rgba(255, 255, 255, 0.16)'


def col(cid, title, links):
    kids = [text(cid + '-h', '<p>%s</p>' % title, 'p3', color=WHITE, fz=(15, 15, 1.4, 500), ls='0.04em', mb=6, mbm=4)]
    for n, (label, href) in enumerate(links):
        kids.append(text('%s-%d' % (cid, n + 1), '<p>%s</p>' % (a(href, label) if href else label), 'p2',
                         color=ONDARK, fz=(16, 16, 1.5, 400)))
    return box(cid, kids, gap=10, gapm=10)


top = box('ftr-top', [
    box('ftr-brand', [
        img('ftr-logo', 'logo-boflex-branco', 'Boflex Componentes Elétricos', w=155, h=56, wm=133, hm=48, mode='fit', link='/'),
        text('ftr-about', '<p>Caminhos de cabos, fixação e tubos para instalações elétricas.</p>', 'p2',
             color=ONDARK, fz=(16, 16, 1.55, 400), w=300, wm='100%'),
    ], gap=20, gapm=16),
    col('ftr-prod', 'Produtos', [('Caminhos de cabos', '/caminhos-de-cabos'), ('Fixação', '/fixacao'), ('Tubos', '/tubos')]),
    col('ftr-emp', 'Empresa', [('Sobre nós', '/sobre-nos'), ('Sustentabilidade', '/sustentabilidade'),
                               ('Guias técnicos', '/guias-tecnicos'), ('Contactos', '/contactos')]),
    box('ftr-cont', [
        text('ftr-cont-h', '<p>Contactos</p>', 'p3', color=WHITE, fz=(15, 15, 1.4, 500), ls='0.04em', mb=6, mbm=4),
        text('ftr-cont-1', '<p>Gondomar, Portugal</p>', 'p2', color=ONDARK, fz=(16, 16, 1.5, 400)),
        text('ftr-cont-2', '<p>%s</p>' % a('mailto:comercial@boflex.pt', 'comercial@boflex.pt'), 'p2', color=ONDARK, fz=(16, 16, 1.5, 400)),
        text('ftr-cont-3', '<p>%s</p>' % a('tel:+351911703615', '(+351) 911 703 615'), 'p2', color=ONDARK, fz=(16, 16, 1.5, 400)),
        text('ftr-cont-4', '<p>Chamada para rede móvel nacional</p>', 'p3', color=ONDARK, fz=(13, 13, 1.4, 400), mt=-6, mtm=-6),
        text('ftr-soc', '<p>%s&nbsp; &nbsp; %s&nbsp; &nbsp; %s</p>' % (
            a('https://www.facebook.com/boflex.pt', 'Facebook'), a('https://www.linkedin.com/company/boflex2018', 'LinkedIn'),
            a('https://www.instagram.com/boflex.pt', 'Instagram')), 'p3', color=WHITE, fz=(15, 15, 1.4, 400), mt=8, mtm=8),
    ], gap=10, gapm=10),
], cols=['minmax(0px, 1.5fr)', FR, FR, 'minmax(0px, 1.3fr)'], colsm=[FR], cgap=48, gap=0, gapm=36)
bot = box('ftr-bot', [
    text('ftr-copy', '<p>© 2027 Boflex Componentes Elétricos, Unip. Lda.</p>', 'p3', color=ONDARK, fz=(14, 14, 1.4, 400), al='center'),
    text('ftr-legal', '<p>%s&nbsp; &nbsp; &nbsp;%s&nbsp; &nbsp; &nbsp;%s</p>' % (
        a('/politica-privacidade', 'Política de privacidade'), a('/politica-de-cookies', 'Política de cookies'),
        a('https://www.livroreclamacoes.pt/Inicio/', 'Livro de reclamações')), 'p3', color=ONDARK, fz=(14, 14, 1.4, 400),
        w='max-content', wm='100%', js='end', jsm='start', al='center'),
], cols=[FR, 'max-content'], colsm=[FR], cgap=32, gap=0, gapm=10, pad=(18, 0, 0, 0), padm=(18, 0, 0, 0), bd={'t': (1, W16)})
body = box('ftr-body', [top, bot], gap=56, gapm=40, pad=(56, SIDE, 36, SIDE), padm=(44, SIDEM, 28, SIDEM), cap=True)
froot = El('Root', 'comp-mdr13kdg', children=[strip('ftr-strip', dark=True), body], section=True, bleed=True, bg=DARKER, gap=0, gapm=0)
finner = P2.container(froot, 'comp-mdr13kdg', 12)
fjsx = '\n'.join(P2.imports(["import { Footer } from '@wix/origami-system-components/Footer'",
                             "import { FooterSection } from '@wix/origami-system-components/FooterSection'",
                             "import { Background } from '@origami-wrappers/wixSystemElements/background'",
                             "import InternalContainer from '@wix/origami-system-components/InternalContainer'"])) \
       + '\n\nexport const Structure = ({ id, className }) => (\n    <Footer id={id} className={className}>\n' \
       '        <FooterSection id="comp-kbgakgyt" className="comp-kbgakgyt">\n' + finner + \
       '\n        </FooterSection>\n    </Footer>\n)\n'
fl_d, fl_m = split_css(FT + '/layout.css')
fkeep_d = [b for b in flat_blocks(fl_d) if b.split(' ')[0][1:] == 'comp-kbgakgyt']
fkeep_m = [b for b in flat_blocks(fl_m, '    ') if b.strip().split(' ')[0][1:] == 'comp-kbgakgyt']
flayout = '\n'.join(fkeep_d + P2.L) + '\n' + MQL + '\n'.join(fkeep_m) + '\n' + indent('\n'.join(P2.LM)) + '\n}\n'
fstyle = '\n'.join(P2.S) + ('\n' + MQL + indent('\n'.join(P2.SM)) + '\n}\n' if P2.SM else '\n')
for name, s in (('structure.jsx', fjsx), ('layout.css', flayout), ('style.css', fstyle)):
    open(FT + '/' + name, 'w').write(s.replace('comp-mdr13kdg-bg', 'comp-mdr17w8k'))
print('footer ok', len(fjsx), len(flayout), len(fstyle))

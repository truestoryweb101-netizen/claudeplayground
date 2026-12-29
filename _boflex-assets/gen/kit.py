#!/usr/bin/env python3
"""Page writer and shared Boflex pieces for the Studio Two generator.
Runs on the dev machine from the workspace root (/user-code)."""
import os, re, json, shutil, sys
GEN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, GEN)
from gen import *

PAGES = 'packages/site-app/src/pages'
HOME = PAGES + '/(home)'
HOME_ID = 'c1dmp'
KEEP = (HOME_ID, 'comp-mb7ogqrp', 'comp-kbgakxmn', 'comp-muxt9fxx')
SIDE = 140     # desktop side padding: 1160 content on the 1440 canvas
SIDEM = 20
SEC = (112, SIDE, 112, SIDE)
SECM = (72, SIDEM, 72, SIDEM)
W22 = 'rgba(255, 255, 255, 0.22)'


def load_media(path=os.path.join(GEN, 'media-ids.txt')):
    media = {}
    for line in open(path):
        if not line.strip():
            continue
        k, uri, size = line.split()
        w, h = size.split('x')
        media[k] = (uri, int(w), int(h))
    return media


def _pascal(slug):
    return ''.join(p.capitalize() for p in re.split(r'[^A-Za-z0-9]+', slug) if p)


def write_interactions(P, pdir):
    """Write the page's entrances beside structure.jsx, and the import the preview needs."""
    if not P.I:
        return
    sc = pdir + '/servicesConfigs'
    os.makedirs(sc, exist_ok=True)
    open(sc + '/interactions.ts', 'w').write(P.interactions_ts())
    idx = open(sc + '/index.ts').read() if os.path.exists(sc + '/index.ts') else 'export default {}\n'
    if "'./interactions'" not in idx:
        body = re.search(r'export default \{(.*)\}\s*$', idx, re.S).group(1).strip()
        rows = ["    '@wix/site-service-interactions': interactions"] + (['    ' + body] if body else [])
        idx = "import {interactions} from './interactions'\n" + idx[:idx.index('export default')] + 'export default {\n' + ',\n'.join(rows) + '\n}\n'
        open(sc + '/index.ts', 'w').write(idx)


def write_page(P, sections, slug=None, page_id=HOME_ID, title='Home', seo_title='', seo_desc=''):
    """slug None = home page. Other slugs create or overwrite pages/<slug>/."""
    src = open(HOME + '/structure.jsx').read()
    head = src[src.index('    <Page'):src.index('    >\n', src.index('backgroundLayer')) + 6].rstrip('\n')
    pdir = HOME if slug is None else PAGES + '/' + slug
    if slug is not None:
        head = head.replace('id="%s"' % HOME_ID, 'id="%s"' % page_id)
        head = head.replace('className="%s"' % HOME_ID, 'className="%s"' % page_id)
        head = head.replace("id: '%s'" % HOME_ID, "id: '%s'" % page_id)
        head = re.sub(r"title: '[^']*'", lambda m: "title: %s" % json.dumps(title, ensure_ascii=False), head, count=1)
        uri = slug.split('/')[-1]
        if 'pageUriSEO' in head:
            head = re.sub(r"pageUriSEO: '[^']*'", "pageUriSEO: '%s'" % uri, head)
        else:
            head = head.replace("hideTitle:", "pageUriSEO: '%s',\n            hideTitle:" % uri, 1)
    head = re.sub(r"pageTitleSEO: '[^']*'", lambda m: "pageTitleSEO: %s" % json.dumps(seo_title, ensure_ascii=False), head)
    head = re.sub(r"descriptionSEO: '[^']*'", lambda m: "descriptionSEO: %s" % json.dumps(seo_desc, ensure_ascii=False), head)
    header_id = re.search(r"import (Header_\w+)", src).group(1)
    footer_id = re.search(r"import (Footer_\w+)", src).group(1)
    P.tag = (slug or 'home').replace('/', '-')
    jsx, nrows = P.build(head, sections, header_id, footer_id)
    if slug is not None and '/' in slug:
        jsx = jsx.replace("'../../global/", "'" + '../' * (2 + slug.count('/')) + "global/")

    lay = open(HOME + '/layout.css').read()
    blocks = re.findall(r'(\.[\w-]+ \{.*?\n\})', lay.split('@media')[0], re.S)
    keep = []
    for b in blocks:
        sel = b.split(' ')[0][1:]
        if sel not in KEEP:
            continue
        if sel == HOME_ID:
            b = re.sub(r'grid-template-rows: [^;]+;', 'grid-template-rows: %s;' % ' '.join(['auto'] * nrows), b)
            b = b.replace('.%s ' % HOME_ID, '.%s ' % page_id, 1)
        if sel == 'comp-kbgakxmn':
            b = re.sub(r'grid-row: [^;]+;', 'grid-row: %d / %d;' % (nrows, nrows + 1), b)
        keep.append(b)
    sty = open(HOME + '/style.css').read()
    sblocks = re.findall(r'(\.[\w-]+ \{.*?\n\})', sty, re.S)
    sty_keep = '\n'.join(b for b in sblocks if b.startswith('.comp-muxt9fxx '))
    layout, style = P.css('\n'.join(keep), sty_keep)

    um = json.load(open(HOME + '/unmapped.json'))
    if slug is None:
        um['components'] = {k: v for k, v in um['components'].items() if not k.startswith('comp-mv6f7ikg')}
    else:
        um['components'] = {}
        if not os.path.isdir(pdir):
            os.makedirs(pdir + '/servicesConfigs')
            os.makedirs(pdir + '/_generated')
            shutil.copy(HOME + '/version', pdir + '/version')
            open(pdir + '/servicesConfigs/index.ts', 'w').write('export default {}\n')
            name = _pascal(slug.split('/')[-1])
            for f in os.listdir(HOME + '/_generated'):
                s = open(HOME + '/_generated/' + f).read()
                s = s.replace('./Home.jsx', './%s.jsx' % name).replace('./Home.css', './%s.css' % name)
                s = s.replace('function Home()', 'function %s()' % name)
                if '/' in slug:
                    s = s.replace("'../../../global/", "'" + '../' * (3 + slug.count('/')) + "global/")
                open(pdir + '/_generated/' + f.replace('Home', name), 'w').write(s)
    write_interactions(P, pdir)
    open(pdir + '/structure.jsx', 'w').write(jsx)
    open(pdir + '/layout.css', 'w').write(layout)
    open(pdir + '/style.css', 'w').write(style)
    json.dump(um, open(pdir + '/unmapped.json', 'w'), indent=4, ensure_ascii=False)
    print('ok', slug or 'home', nrows, len(jsx), len(layout), len(style), 'motion', len(P.I))


# ---------- shared pieces

def a(href, label, ext=False):
    if href.startswith('http') or ext:
        return '<a href="%s" target="_blank" rel="noreferrer noopener">%s</a>' % (href, label)
    return '<a href="%s">%s</a>' % (href, label)


def strip(sid, dark=False, **kw):
    """Perforation strip, 62 high: the slotted holes of a perforated cable tray."""
    return img(sid, 'strip-footer' if dark else 'strip-light', '', h=62, hm=62, **kw)


def ruled(rid, kids, last=False, color=LINE, **kw):
    """A row with a 1px line above (and below when it closes the list)."""
    bd = {'t': (1, color)}
    if last:
        bd['b'] = (1, color)
    return box(rid, kids, bd=bd, **kw)



# ---------- shared sections and rows

def crumbs(cid, trail, dark=True):
    """trail: [(label, href or None)], last one is the current page."""
    sep = ' <span style="color:#F07D00;">/</span> '
    last = '#FFFFFF' if dark else '#14171A'
    parts = [a(h, l) if h else '<span style="color:%s;">%s</span>' % (last, l) for l, h in trail]
    return text(cid, '<p>%s</p>' % sep.join(parts), 'p3', color='#D7DCE1' if dark else MUTED, fz=(15, 14, 1.5, 400))


def head(title, line, media, trail, extra=None, h1m=44, focal=(70, 50)):
    """Dark page head with the treated photo as background and the perforation strip below."""
    kids = [crumbs('hd-cr', trail),
            text('hd-h1', '<h1>%s</h1>' % title, 'h1', color=WHITE, fz=(76, h1m, 0.98, 300)),
            text('hd-p', '<p>%s</p>' % line, 'p1', color=SOFT, fz=(20, 18, 1.5, 400), w=600, wm='100%')]
    if extra is not None:
        kids.append(extra)
    return El('Section', 'sec-head', bleed=True, bg=DARKER, bgimg=media, bgfocal=focal, bgopm=0.35, children=[
        box('hd-main', kids, gap=22, gapm=16, pad=(132, SIDE, 52, SIDE), padm=(64, SIDEM, 40, SIDEM), cap=True),
        box('hd-strip', [strip('hd-strip-i')], bg='#0E1114', bgo=0.6),
    ], gap=0, gapm=0)


def plainhead(title, line, trail, h1m=44):
    """Dark head without photo, for Read and Operate pages."""
    return El('Section', 'sec-head', bg=DARKER, children=[
        crumbs('hd-cr', trail),
        text('hd-h1', '<h1>%s</h1>' % title, 'h1', color=WHITE, fz=(76, h1m, 0.98, 300)),
        text('hd-p', '<p>%s</p>' % line, 'p1', color=SOFT, fz=(20, 18, 1.5, 400), w=640, wm='100%'),
    ], gap=22, gapm=16, pad=(56, SIDE, 64, SIDE), padm=(40, SIDEM, 44, SIDEM))


def crow(r, label, small, value, href, last=False, dark=True):
    """Contact row: label on the left, linked value on the right."""
    lc = '#D7DCE1' if dark else MUTED
    lab = [text(r + '-l', '<p>%s</p>' % label, 'p3', color=lc, fz=(15, 15, 1.4, 400))]
    if small:
        lab.append(text(r + '-s', '<p>%s</p>' % small, 'p3', color=lc, fz=(13, 13, 1.4, 400)))
    return ruled(r, [
        box(r + '-lab', lab, gap=2, gapm=2, al='center'),
        text(r + '-v', '<p>%s</p>' % a(href, value), 'p1', color=WHITE if dark else INK, fz=(21 if dark else 20, 19, 1.3, 500),
             al='center', w='max-content', wm='max-content', js='end', jsm='start'),
    ], last=last, color=W24 if dark else LINE, cols=[FR, 'max-content'], colsm=[FR], cgap=24, gap=0, gapm=4,
        pad=(20 if dark else 14, 0, 20 if dark else 14, 0), padm=(14, 0, 14, 0))


W24 = 'rgba(255, 255, 255, 0.24)'
MAPS = 'https://www.google.com/maps/search/?api=1&query=Boflex+Componentes+El%C3%A9tricos%2C+Rua+das+Mimosas%2C+S%C3%A3o+Pedro+da+Cova'


def contacto_sec():
    """Visite-nos em Gondomar: closes the homepage and Sobre nós."""
    return El('Section', 'sec-ctc', bg=DARKER, bgimg='contacto-bg', bgfocal=(80, 60), bgopm=0.3, children=[
        box('ctc-txt', [
            text('ctc-h2', '<h2>Visite-nos em Gondomar</h2>', 'h2', color=WHITE),
            text('ctc-p', '<p>Marque uma visita às nossas instalações ou peça uma proposta para a sua obra.</p>', 'p1', color=SOFT),
            box('ctc-list', [
                crow('ctc1', 'Propostas e orçamentos', None, 'comercial@boflex.pt', 'mailto:comercial@boflex.pt'),
                crow('ctc2', 'Telefone', 'Chamada para rede móvel nacional', '(+351) 911 703 615', 'tel:+351911703615', last=True),
            ], gap=0, gapm=0),
            box('ctc-btns', [
                btn('ctc-b1', 'Pedir orçamento', 'primary', link='/contactos', w='max-content'),
                btn('ctc-b2', 'Ver localização', 'ondark', w='max-content', link=MAPS),
            ], cols=['max-content', 'max-content'], colsm=['max-content'], cgap=14, gap=14, gapm=12, w='max-content', wm='max-content'),
        ], gap=28, gapm=22, w=520, wm='100%'),
    ], pad=(104, SIDE, 104, SIDE), padm=(72, SIDEM, 72, SIDEM))


def cta(title, body, label='Pedir orçamento'):
    """Closing band of the inner pages: title and text on the left, direct contacts and the button on the right."""
    return El('Section', 'sec-cta', bg=PAPER, children=[
        box('cta-txt', [
            text('cta-h', '<h2>%s</h2>' % title, 'h2', fz=(44, 32, 1.05, 300)),
            text('cta-p', '<p>%s</p>' % body, 'p1', w=560, wm='100%'),
        ], gap=16, gapm=14, al='center'),
        box('cta-side', [
            box('cta-list', [
                crow('cta1', 'Propostas e orçamentos', None, 'comercial@boflex.pt', 'mailto:comercial@boflex.pt', dark=False),
                crow('cta2', 'Telefone', 'Chamada para rede móvel nacional', '(+351) 911 703 615', 'tel:+351911703615',
                     last=True, dark=False),
            ], gap=0, gapm=0),
            btn('cta-b', label, 'primary', link='/contactos', w='max-content'),
        ], gap=18, gapm=18, al='center'),
    ], cols=['minmax(0px, 1.2fr)', FR], colsm=[FR], cgap=80, gap=0, gapm=28, pad=(88, SIDE, 88, SIDE), padm=(64, SIDEM, 64, SIDEM))


def band(body, label, link=None):
    """Dark one-line band with a text link."""
    kw = {'link': link} if link else {}
    return El('Section', 'sec-band', bg=INK, children=[
        text('band-p', '<p>%s</p>' % body, 'p1', color=WHITE, fz=(26, 21, 1.3, 400), w=720, wm='100%', al='center'),
        btn('band-b', label, 'linkdark', w='max-content', al='center', js='end', jsm='start', **kw),
    ], cols=[FR, 'max-content'], colsm=[FR], cgap=48, gap=0, gapm=18, pad=(56, SIDE, 56, SIDE), padm=(44, SIDEM, 44, SIDEM))


def sechead(pid, title, body, big=True):
    """Section opener in two columns: title left, short text right."""
    return box(pid, [
        text(pid + '-h', '<h2>%s</h2>' % title, 'h2', al='end', **({} if big else {'fz': (44, 32, 1.05, 300)})),
        text(pid + '-p', '<p>%s</p>' % body, 'p2', fz=(18, 17, 1.55, 400), w=540, wm='100%', al='end'),
    ], cols=[FR, FR], colsm=[FR], cgap=64, gap=0, gapm=14)


# ---------- product cards
SHORT = {'Galvanizado Sendzimir': 'Sendzimir', 'Alta Resistência': 'HR', 'Galvanizado a Quente': 'Galvanizado a quente'}
ALL = (1, LINE)


def load_products(path=os.path.join(GEN, 'produtos.csv')):
    import csv
    return list(csv.DictReader(open(path, encoding='utf-8-sig')))


def nb(t):
    return re.sub(r'(\d) (mm|m)\b', '\\1\u00a0\\2', t)


def acab(p, sep=' · '):
    return sep.join(SHORT.get(x.strip(), x.strip()) for x in p['acabamentos'].split(',') if x.strip())


def product_links(prods):
    """slug -> link of each product's page: the CMS item page of the Produtos collection, whatever its URL prefix is."""
    import glob
    for rj in glob.glob(PAGES + '/*/*/route.json'):
        if 'Produtos' in open(rj).read():
            prefix = os.path.basename(os.path.dirname(os.path.dirname(rj)))
            return {p['slug']: '/%s/%s' % (prefix, p['slug']) for p in prods}
    return {}


def pcard(r, p, link=None):
    med = nb(p['medidas_resumo'] or p['aplicacoes'] or p['tipo'])
    ac = acab(p)
    title = a(link, p['titulo']) if link else p['titulo']
    info = [text(r + '-t', '<h3>%s</h3>' % title, 'h6', fz=(19, 17, 1.25, 500)),
            text(r + '-m', '<p>%s</p>' % med, 'p3', fz=(15, 14, 1.45, 400))]
    if ac:
        info.append(text(r + '-a', '<p>%s</p>' % ac, 'p3', fz=(14, 13, 1.4, 400)))
    return box(r, [
        box(r + '-ph', [img(r + '-i', 'p-' + p['slug'], p['titulo'], h=206, hm=127, mode='fit', **({'link': link} if link else {}))],
            bg=WHITE, bd={'b': ALL}),
        box(r + '-tx', info, gap=6, gapm=4, pad=(18, 20, 20, 20), padm=(14, 14, 16, 14)),
    ], gap=0, gapm=0, bg=WHITE, bd={'t': ALL, 'b': ALL, 'l': ALL, 'r': ALL}, al='stretch',
        rows=['auto', '1fr'], rowsm=['auto', '1fr'])


def pgrid(gid, prefix, ps, links=None):
    return box(gid, [pcard('%s%d' % (prefix, i + 1), p, (links or {}).get(p['slug'])) for i, p in enumerate(ps)],
               cols=[FR] * 4, colsm=[FR, FR], cgap=20, cgapm=12, gap=20, gapm=12)

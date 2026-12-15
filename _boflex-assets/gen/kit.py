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
    head = re.sub(r"pageTitleSEO: '[^']*'", lambda m: "pageTitleSEO: %s" % json.dumps(seo_title, ensure_ascii=False), head)
    head = re.sub(r"descriptionSEO: '[^']*'", lambda m: "descriptionSEO: %s" % json.dumps(seo_desc, ensure_ascii=False), head)
    header_id = re.search(r"import (Header_\w+)", src).group(1)
    footer_id = re.search(r"import (Footer_\w+)", src).group(1)
    jsx, nrows = P.build(head, sections, header_id, footer_id)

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
            name = _pascal(slug)
            for f in os.listdir(HOME + '/_generated'):
                s = open(HOME + '/_generated/' + f).read()
                s = s.replace('./Home.jsx', './%s.jsx' % name).replace('./Home.css', './%s.css' % name)
                s = s.replace('function Home()', 'function %s()' % name)
                open(pdir + '/_generated/' + f.replace('Home', name), 'w').write(s)
    open(pdir + '/structure.jsx', 'w').write(jsx)
    open(pdir + '/layout.css', 'w').write(layout)
    open(pdir + '/style.css', 'w').write(style)
    json.dump(um, open(pdir + '/unmapped.json', 'w'), indent=4, ensure_ascii=False)
    print('ok', slug or 'home', nrows, len(jsx), len(layout), len(style))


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


def cta(P=None, sid='sec-cta'):
    """Closing band of every inner page: dark, title, text and the two buttons."""
    return El('Section', sid, bg=DARKER, children=[
        box('cta-txt', [
            text('cta-h', '<h2>Precisa de uma proposta para a sua obra?</h2>', 'h2', color=WHITE),
            text('cta-p', '<p>Envie-nos a lista de material ou o projeto e respondemos com preços e prazos de entrega.</p>',
                 'p1', color=SOFT, w=560, wm='100%'),
        ], gap=18),
        box('cta-btns', [
            btn('cta-b1', 'Pedir orçamento', 'primary', link='/contactos', w='max-content'),
            btn('cta-b2', 'Ligar 911 703 615', 'ondark', link='tel:+351911703615', w='max-content', noicon=True),
        ], cols=['max-content', 'max-content'], colsm=['max-content'], cgap=14, gap=14, gapm=14,
            w='max-content', wm='max-content', al='end', js='end', jsm='start'),
    ], cols=[FR, 'max-content'], colsm=[FR], cgap=64, gap=0, gapm=28, pad=(88, SIDE, 88, SIDE), padm=(64, SIDEM, 64, SIDEM))

#!/usr/bin/env python3
"""Boflex product page: the one dynamic item page of the Produtos collection (a router page,
pages/<prefix>/[<slug>]/, created in the editor on 29 Dec 2026). Every product text, the photo, the
references table and the PDF come from the CMS; the layout is the design approved on 15 Dec 2026.
Run from the workspace root: python3 .northflow-gen/produto.py"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

MEDIA = load_media()
PROVIDER = ('cmspageprovider_produtos', 'CmsPageProvider_Produtos')
H2 = (44, 32, 1.05, 300)
PH = {   # placeholders: the editor shows these while no item is loaded
    'titulo': 'Chapa Perfurada - Aba 35',
    'lead': 'Calha perfurada de aço com aba de 35 mm e encaixe direto entre troços, para suporte e encaminhamento de cabos elétricos.',
    'tipo': 'Calha perfurada',
    'medidas': 'Largura 100 a 300 mm, aba 35 mm, comprimento 3 m',
    'acabamentos': 'Galvanizado Sendzimir, Alta Resistência',
    'descricao': 'Calha de chapa de aço laminado, estampada, embutida e dobrada, com nível de perfuração B segundo a UNE-EN 61537.',
    'material': 'Chapa de aço laminado.',
    'aplicacoes': 'Interiores secos sem contaminantes agressivos.',
    'normas': 'UNE-EN 61537 (nível de perfuração B)',
    'car': 'Aba 35 mm · Comprimento 3000 mm · Encaixe direto entre troços, sem uniões',
    'nota': '12 referências. Para pedir orçamento, indique as referências e as quantidades.',
    'tabela': '| Referência | Medidas | Acabamento | Peso (kg/m) |\n| --- | --- | --- | --- |\n| P0310S | 100 x 35 mm | Sendzimir | 0,92 |\n| P0315S | 150 x 35 mm | Sendzimir | 1,21 |',
    'rel': '- [Tampa](/produto/tampa)\n- [Curva 90º](/produto/curva-90)',
    'pdf': 'https://01e580d9-04cf-4e5a-8f76-b9cea2df6fb2.usrfiles.com/ugd/3b1b2f_215140fec9334b1a8481664cda5cc818.pdf',
}


def js(v):
    return json.dumps(v, ensure_ascii=False)


def bt(tid, key, tag, ph, slot='p2', **kw):
    """Text bound to a CMS text field."""
    return text(tid, '<%s>%s</%s>' % (tag, ph, tag), slot, bind=(key, tag), **kw)


def md(mid, key, ph, hide=None, theme='brand', **kw):
    """Markdown block bound to a CMS text field: tables and lists, which a text element cannot hold."""
    cls = 'className="%s"' % mid
    if hide:
        cls = "className={['%s', { 'wix-visibility-collapsed': %s }]}" % (mid, cx(hide))
    jsx = '<MarkdownBlock id="%s" %s theme="%s" content={%s} />' % (mid, cls, theme, cx(key, js(ph)))
    sides = ''.join('    border-%s: 0px solid;\n' % s for s in ('top', 'bottom', 'inline-start', 'inline-end'))
    pads = ''.join('    padding-%s: 0px;\n' % s for s in ('top', 'bottom', 'inline-start', 'inline-end'))
    rads = ''.join('    border-%s-radius: 0px;\n' % s for s in ('start-start', 'start-end', 'end-start', 'end-end'))
    style = '.%s {\n    font-family: %s;\n%s%s%s    box-shadow: none;\n}' % (mid, FONT, pads, sides, rads)
    return raw(mid, jsx, imports=["import { MarkdownBlock } from '@origami-wrappers/wixEditorElements/markdownblock'"],
               style=style, js='stretch', **kw)


def fact(r, label, key, ph, hide=None):
    """Short fact beside the photo: label left, value right, a line above."""
    kw = {'hidewhen': hide} if hide else {}
    return ruled(r, [
        text(r + '-l', '<p>%s</p>' % label, 'p3', color=MUTED, fz=(15, 14, 1.45, 400)),
        bt(r + '-v', key, 'p', ph, 'p2', color=INK, fz=(17, 16, 1.45, 400)),
    ], cols=['minmax(0px, 0.3fr)', FR], colsm=['minmax(0px, 0.42fr)', FR], cgap=20, cgapm=14, gap=0, gapm=0,
        pad=(13, 0, 13, 0), padm=(12, 0, 12, 0), **kw)


def frow(r, label, value, hide=None, last=False):
    """Row of the technical sheet."""
    kw = {'hidewhen': hide} if hide else {}
    return ruled(r, [
        text(r + '-l', '<p>%s</p>' % label, 'p2', color=INK, fz=(17, 16, 1.4, 500)),
        value,
    ], last=last, cols=['minmax(0px, 0.34fr)', FR], colsm=[FR], cgap=32, gap=0, gapm=4,
        pad=(22, 0, 22, 0), padm=(16, 0, 16, 0), **kw)


def fval(r, key, ph, **kw):
    return bt(r + '-v', key, 'p', ph, 'p2', color=MUTED, fz=(17, 16, 1.6, 400), **kw)


def sections():
    sep = ' <span style="color:#F07D00;">/</span> '
    crumb_css = ('.pr-cr-b .label {\n    font: %s;\n    color: %s;\n    text-decoration-line: none;\n}\n'
                 '.pr-cr-b:hover .label {\n    color: %s;\n}' % (F(15, 1.5, 400), INK, ORANGE))
    crumb_cssm = '.pr-cr-b .label {\n    font: %s;\n}' % F(14, 1.5, 400)
    nopad = [('padding-top', 0), ('padding-bottom', 0), ('padding-inline-start', 0), ('padding-inline-end', 0)]
    top = El('Section', 'sec-top', children=[
        box('pr-cr', [
            text('pr-cr-a', '<p>%s%s%s%s</p>' % (a('/', 'Início'), sep, a('/produtos', 'Produtos'), sep.rstrip()), 'p3',
                 color=MUTED, fz=(15, 14, 1.5, 400), w='max-content', wm='max-content', al='center'),
            btn('pr-cr-b', 'Caminhos de cabos', 'link', noicon=True, bindlabel='categoria', bindlink='categoriaUrl',
                link='/caminhos-de-cabos', w='max-content', wm='max-content', al='center', xs=nopad,
                style=crumb_css, stylem=crumb_cssm),
        ], cols=['max-content', 'max-content'], colsm=['max-content', 'max-content'], cgap=7, cgapm=6, gap=0, gapm=0,
            w='max-content', wm='max-content'),
        box('pr-main', [
            box('pr-ph', [img('pr-img', 'p-chapa-perfurada-aba-35', 'Fotografia do produto', h=430, hm=250, mode='fit',
                              bind='imagem')],
                pad=(32, 32, 32, 32), padm=(20, 20, 20, 20), bg=WHITE, bd={'t': ALL, 'b': ALL, 'l': ALL, 'r': ALL},
                al='center'),
            box('pr-info', [
                bt('pr-h1', 'titulo', 'h1', PH['titulo'], 'h1', fz=(54, 34, 1.04, 300), tt='uppercase', ls='0.01em'),
                bt('pr-lead', 'descricaoCurta', 'p', PH['lead'], 'p1', color=MUTED, fz=(19, 17, 1.55, 400), w=520, wm='100%'),
                box('pr-facts', [
                    fact('pr-f1', 'Tipo', 'tipo', PH['tipo']),
                    fact('pr-f2', 'Medidas', 'medidas', PH['medidas'], 'semMedidas'),
                    fact('pr-f3', 'Acabamentos', 'acabamentos', PH['acabamentos'], 'semAcabamentos'),
                ], gap=0, gapm=0, bd={'b': (1, LINE)}),
                box('pr-btns', [
                    btn('pr-b1', 'Pedir orçamento', 'primary', link='/contactos', w='max-content'),
                    btn('pr-b2', 'Descarregar ficha técnica (PDF)', 'link', bindlabel='pdfTexto', bindlink='pdfUrl',
                        link=PH['pdf'], w='max-content'),
                ], gap=18, gapm=16, w='max-content', wm='max-content'),
            ], gap=24, gapm=18, al='center'),
        ], cols=['minmax(0px, 1.1fr)', FR], colsm=[FR], cgap=72, gap=0, gapm=28),
    ], gap=28, gapm=20, pad=(36, SIDE, 96, SIDE), padm=(24, SIDEM, 56, SIDEM))

    ficha = El('Section', 'sec-ficha', bg=PAPER, children=[
        box('pr-fi-hd', [
            text('pr-fi-h', '<h2>Ficha técnica</h2>', 'h2', fz=H2),
            text('pr-fi-n', '<p>Dados do fabricante. Em caso de dúvida, confirme connosco antes de encomendar.</p>', 'p3',
                 color=MUTED, fz=(16, 15, 1.5, 400), w=300, wm='100%'),
        ], gap=14, gapm=10),
        box('pr-fi-rows', [
            frow('pr-r1', 'Descrição', fval('pr-r1', 'descricao', PH['descricao'])),
            frow('pr-r2', 'Material', fval('pr-r2', 'material', PH['material']), hide='semMaterial'),
            frow('pr-r3', 'Aplicações', fval('pr-r3', 'aplicacoes', PH['aplicacoes'])),
            frow('pr-r4', 'Normas e ensaios', fval('pr-r4', 'normas', PH['normas']), hide='semNormas'),
            frow('pr-r5', 'Características', fval('pr-r5', 'caracteristicasLista', PH['car']), last=True),
        ], gap=0, gapm=0, enter=False),
    ], cols=[FR, 'minmax(0px, 2.2fr)'], colsm=[FR], cgap=72, gap=0, gapm=24,
        pad=(104, SIDE, 104, SIDE), padm=(64, SIDEM, 64, SIDEM))

    refs = El('Section', 'sec-refs', children=[
        box('pr-rf-hd', [
            text('pr-rf-h', '<h2>Referências e medidas</h2>', 'h2', fz=H2, al='end'),
            bt('pr-rf-n', 'tabelaNota', 'p', PH['nota'], 'p2', fz=(18, 17, 1.55, 400), w=540, wm='100%', al='end'),
        ], cols=[FR, FR], colsm=[FR], cgap=64, gap=0, gapm=12),
        # the table keeps a readable width; on a narrow screen its box scrolls sideways
        box('pr-tabw', [md('pr-tab', 'tabela', PH['tabela'], minw='920px')], scrollx=True, hidewhen='semTabela',
            gap=0, gapm=0),
    ], gap=44, gapm=26, pad=(104, SIDE, 104, SIDE), padm=(64, SIDEM, 64, SIDEM))

    rel = El('Section', 'sec-rel', bg=PAPER, children=[
        text('pr-rl-h', '<h2>Produtos relacionados</h2>', 'h2', fz=H2),
        md('pr-rel', 'relacionadosLista', PH['rel']),
    ], cols=[FR, 'minmax(0px, 2.2fr)'], colsm=[FR], cgap=72, gap=0, gapm=18,
        pad=(88, SIDE, 24, SIDE), padm=(56, SIDEM, 8, SIDEM))

    return [top, ficha, refs, rel,
            cta('Pedir orçamento deste produto',
                'Indique as referências e as quantidades. Respondemos com a proposta e o prazo de entrega.')]


def page_dir():
    """The router page of the Produtos collection, wherever its prefix and slug folder are."""
    for rj in glob.glob(PAGES + '/*/*/route.json'):
        if 'Produtos' in open(rj).read():
            return os.path.dirname(rj)
    sys.exit('no router page for the Produtos collection')


def blocks(css):
    return re.findall(r'(\.[\w-]+ \{.*?\n\})', css.split('@media')[0], re.S)


def main():
    pdir = page_dir()
    src = open(pdir + '/structure.jsx').read()
    head = re.search(r'<Page\b.*?(?<![/=])>', src, re.S).group(0)
    head = re.sub(r"title: '[^']*'", "title: 'Produto'", head, count=1)
    page_id = re.search(r'<Page\s+id="([\w-]+)"', head).group(1)
    hdr = re.search(r'header=\{<(Header_\w+) id="([\w-]+)"', head)
    ftr = re.search(r'footer=\{<(Footer_\w+) id="([\w-]+)"', head)
    bgid = re.search(r'backgroundLayer=\{\[<Background id="([\w-]+)"', head).group(1)

    P = Page(MEDIA)
    P.provider = PROVIDER
    P.bound = True
    P.tag = 'produto'
    jsx, nrows = P.build('    <%s>\n    %s' % (PROVIDER[1], head), sections(), hdr.group(1), ftr.group(1))
    jsx = jsx.replace("'../../global/", "'../../../global/")
    tail = '\n    </Page>\n)\n'
    assert jsx.endswith(tail)
    jsx = jsx[:-len(tail)] + '\n    </Page>\n    </%s>\n)\n' % PROVIDER[1]

    keep = []
    for b in blocks(open(pdir + '/layout.css').read()):
        sel = b.split(' ')[0][1:]
        if sel == page_id:
            b = re.sub(r'grid-template-rows: [^;\n]+', 'grid-template-rows: %s' % ' '.join(['auto'] * nrows), b)
        elif sel == ftr.group(2):
            b = re.sub(r'grid-row: [^;\n]+', 'grid-row: %d / %d' % (nrows, nrows + 1), b)
        elif sel not in (hdr.group(2), bgid):
            continue
        keep.append(b)
    assert len(keep) == 4, [b.split(' ')[0] for b in keep]
    sty = [b for b in re.findall(r'(\.[\w-]+ \{.*?\n\})', open(pdir + '/style.css').read(), re.S) if b.startswith('.%s ' % bgid)]
    layout, style = P.css('\n'.join(keep), '\n'.join(sty[:1]))

    um = json.load(open(pdir + '/unmapped.json'))
    um['components'] = {}
    write_interactions(P, pdir)
    open(pdir + '/structure.jsx', 'w').write(jsx)
    open(pdir + '/layout.css', 'w').write(layout)
    open(pdir + '/style.css', 'w').write(style)
    json.dump(um, open(pdir + '/unmapped.json', 'w'), indent=4, ensure_ascii=False)
    print('ok', pdir, nrows, len(jsx), len(layout), len(style), 'motion', len(P.I))


if __name__ == '__main__':
    main()

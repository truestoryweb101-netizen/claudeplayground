#!/usr/bin/env python3
"""Boflex inner pages (design delivered 15 Dec 2026): Produtos, the three categories, Sobre nós, Sustentabilidade.
Run from the workspace root: python3 .northflow-gen/pages.py [slug ...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

MEDIA = load_media()
PRODS = load_products()
BY = {p['slug']: p for p in PRODS}
ONLY = set(sys.argv[1:])
W22B = 'rgba(255, 255, 255, 0.22)'
G_ACAB = '/guias-tecnicos/acabamentos-caminhos-de-cabos'
G_TIPOS = '/guias-tecnicos/tipos-de-caminho-de-cabos'
G_UV = '/guias-tecnicos/tubos-para-exterior-uv'
HOME_T = ('Início', '/')
PLINKS = {}   # slug -> product page link, filled once the product pages exist


def want(slug):
    return not ONLY or slug in ONLY


def pill(pid, label):
    return box(pid, [text(pid + '-c', '<p>%s</p>' % label, 'p3', color=WHITE, fz=(14, 14, 1.3, 500), ls='0.04em')],
               pad=(7, 12, 7, 12), padm=(7, 12, 7, 12), bg='#0E1114', bgo=0.78, rad=2, w='max-content', wm='max-content')


# ---------------------------------------------------------------- Produtos (índice)
def pg_produtos():
    P = Page(MEDIA)
    fams = [
        ('Caminhos de cabos', '24 produtos', 'fam-caminhos', '/caminhos-de-cabos',
         'Calhas para suportar e encaminhar cabos elétricos, com os acessórios para as montar.',
         ['Calhas de chapa perfurada e lisa, abas de 35 a 110 mm', 'Calhas em varão, abas de 30 a 110 mm',
          'Calhas em escada, abas de 60 e 100 mm', 'Tampas, separadores, curvas, derivações e uniões']),
        ('Fixação', '12 produtos', 'cat-fixacao', '/fixacao',
         'Suportes e ferragens para fixar os caminhos de cabos a paredes, tetos e vigas.',
         ['Suportes de parede, de teto, omega e distanciadores', 'Perfil de suspensão e varão roscado',
          'Grampos, parafusos, porcas-guia, buchas e anilhas']),
        ('Tubos', '11 produtos', 'cat-tubos', '/tubos',
         'Tubos flexíveis e rígidos para proteger cabos em máquinas, quadros e instalações.',
         ['Tubos anelados em poliamida e polipropileno', 'Tubos metálicos, revestidos e plásticos',
          'Tubos rígidos em inox e aço galvanizado', 'Conectores, distribuidores, porcas e anéis de vedação']),
    ]
    rows = []
    for k, (n, c, im, href, d, inc) in enumerate(fams):
        r = 'fam%d' % (k + 1)
        flip = k % 2 == 1
        photo = box(r + '-img', [pill(r + '-pill', c)], pad=(20, 20, 20, 20), padm=(16, 16, 16, 16),
                    bg=DARKER, bgimg=im, h=356, hm=219, al='center')
        lis = [ruled('%s-li%d' % (r, i), [text('%s-lt%d' % (r, i), '<p>%s</p>' % x, 'p2', color=INK, fz=(17, 16, 1.4, 400))],
                     last=(i == len(inc) - 1), pad=(13, 0, 13, 0), padm=(12, 0, 12, 0)) for i, x in enumerate(inc)]
        txt = box(r + '-txt', [
            text(r + '-h', '<h2>%s</h2>' % a(href, n), 'h2', fz=(44, 32, 1.05, 300)),
            text(r + '-p', '<p>%s</p>' % d, 'p1', w=500, wm='100%'),
            box(r + '-ul', lis, gap=0, gapm=0, w=500, wm='100%'),
            btn(r + '-b', 'Ver ' + n.lower(), 'secondary', link=href, w='max-content'),
        ], gap=20, gapm=16, al='center')
        kw = {'order': [1, 0]} if flip else {}
        rows.append(box(r, [photo, txt], cols=[FR, 'minmax(0px, 1.1fr)'] if flip else ['minmax(0px, 1.1fr)', FR],
                        colsm=[FR], cgap=72, gap=0, gapm=24, **kw))
    familias = El('Section', 'sec-fam', children=rows, gap=104, gapm=64, pad=SEC, padm=SECM)

    fin = [('Galvanizado Sendzimir', 'S', 'Interiores secos sem contaminantes agressivos.'),
           ('Zincado', 'Z', 'Interiores normais. Usado nas calhas de varão e no varão roscado.'),
           ('Alta Resistência', 'HR', 'Exteriores industriais, rurais e marítimos, interiores húmidos e ambientes agressivos.'),
           ('Galvanizado a quente', 'G', 'Exteriores industriais, rurais e marítimos e interiores agressivos.'),
           ('Inox', 'AISI 304 ou 316', 'Todos os ambientes, incluindo a indústria alimentar.')]
    frows = [ruled('fin%d' % i, [
        text('fin%d-n' % i, '<h3>%s</h3>' % n, 'h6'),
        text('fin%d-c' % i, '<p>%s</p>' % c, 'p3'),
        text('fin%d-u' % i, '<p>%s</p>' % u, 'p2'),
    ], last=(i == len(fin)), cols=['minmax(0px, 1.1fr)', '--spx(150)', 'minmax(0px, 2fr)'], colsm=[FR], cgap=28, gap=0, gapm=4,
        pad=(18, 0, 18, 0), padm=(16, 0, 16, 0)) for i, (n, c, u) in enumerate(fin, 1)]
    acabamentos = El('Section', 'sec-fin', bg=PAPER, children=[
        box('fin-txt', [
            text('fin-h2', '<h2>Acabamentos</h2>', 'h2', fz=(44, 32, 1.05, 300)),
            text('fin-p', '<p>O acabamento certo depende do ambiente onde a instalação vai ficar.</p>', 'p2',
                 fz=(18, 17, 1.6, 400), w=360, wm='100%'),
            btn('fin-b', 'Ler o guia de acabamentos', 'link', link=G_ACAB, w='max-content'),
        ], gap=20, gapm=14),
        box('fin-list', frows, gap=0, gapm=0),
    ], cols=[FR, 'minmax(0px, 2fr)'], colsm=[FR], cgap=80, gap=0, gapm=28, pad=SEC, padm=SECM)

    cats = [('caminhos de cabos', 'cat1', 'Catalogo-Calha'), ('fixação', 'cat2', 'Catalogo-Fixacao'), ('tubos', 'cat3', 'Catalogo-Tubo')]
    ccols = [box('cat%d' % i, [
        img('cat%d-i' % i, im, 'Catálogo de %s' % n, h=228, hm=225, mode='fit'),
        ruled('cat%d-r' % i, [btn('cat%d-b' % i, 'Catálogo de %s (PDF)' % n, 'linkdark', w='max-content', **PDF(key))],
              color=W22B, pad=(14, 0, 0, 0), padm=(12, 0, 0, 0)),
    ], gap=14, gapm=12) for i, (n, im, key) in enumerate(cats, 1)]
    catalogos = El('Section', 'sec-cat', bg=INK, children=[
        text('cat-h2', '<h2>Catálogos</h2>', 'h2', color=WHITE),
        box('cat-grid', ccols, cols=[FR, FR, FR], colsm=[FR], cgap=48, gap=0, gapm=40),
    ], gap=48, gapm=32, pad=SEC, padm=SECM)

    write_page(P, [
        head('Produtos', 'Caminhos de cabos, fixação e tubos para instalações elétricas, com ficha técnica por produto.',
             'head-produtos', [HOME_T, ('Produtos', None)]),
        familias, acabamentos, catalogos,
        cta('Precisa de ajuda a escolher?', 'Diga-nos o que vai instalar e onde. Indicamos as referências e enviamos a proposta.'),
    ], slug='produtos', page_id='prod1', title='Produtos',
        seo_title='Produtos | Caminhos de cabos, fixação e tubos | Boflex',
        seo_desc='Caminhos de cabos em chapa, varão e escada, suportes de fixação e tubos para proteção de cabos. '
                 'Mais de 1350 referências, com ficha técnica por produto.')


def PDF(key):
    """Download link of a PDF once it is in the site's media (pdf-ids.txt: key url)."""
    url = PDFS.get(key)
    return {'link': url} if url else {}


PDFS = {}
_pf = os.path.join(GEN, 'pdf-ids.txt')
if os.path.exists(_pf):
    for _l in open(_pf):
        if _l.strip():
            _k, _u = _l.split(None, 1)
            PDFS[_k] = _u.strip()


# ---------------------------------------------------------------- Categorias
def pg_categoria(slug, page_id, title, line, media, groups, band_args, cta_args, cat_pdf, seo_title, seo_desc):
    P = Page(MEDIA)
    extra = btn('hd-cat', 'Descarregar catálogo (PDF)', 'linkdark', w='max-content', **PDF(cat_pdf))
    secs = [head(title, line, media, [HOME_T, ('Produtos', '/produtos'), (title, None)], extra)]
    for gi, (gtitle, gtext, slugs) in enumerate(groups, 1):
        ps = [BY[s] for s in slugs]
        secs.append(El('Section', 'sec-g%d' % gi, bg=WHITE if gi % 2 else PAPER, children=[
            sechead('g%d-head' % gi, '%s' % gtitle, gtext),
            pgrid('g%d-grid' % gi, 'g%dc' % gi, ps, PLINKS),
        ], gap=44, gapm=28, pad=(96, SIDE, 96, SIDE), padm=(64, SIDEM, 64, SIDEM)))
    if band_args:
        secs.append(band(*band_args))
    secs.append(cta(*cta_args))
    write_page(P, secs, slug=slug, page_id=page_id, title=title, seo_title=seo_title, seo_desc=seo_desc)


def cat_slugs(cat):
    return [p['slug'] for p in PRODS if p['categoria'] == cat]


def pg_caminhos():
    cc = [p for p in PRODS if p['categoria'] == 'Caminhos de cabos']
    calhas = [p['slug'] for p in cc if p['tipo'].startswith('Calha') and p['slug'] != 'calha-articulada']
    aces = [p['slug'] for p in cc if p['slug'] not in calhas]
    aces = aces[1:] + aces[:1]
    pg_categoria('caminhos-de-cabos', 'cami1', 'Caminhos de cabos',
                 'Calhas de chapa perfurada, chapa lisa, varão e escada, e os acessórios para as montar.', 'head-caminhos',
                 [('Calhas', 'Troços de 3 metros em chapa, varão ou escada. A aba indica a altura lateral da calha.', calhas),
                  ('Acessórios e calha articulada', 'Tampas, separadores, curvas, derivações, reduções e uniões para as calhas '
                   'de chapa e de varão, e a calha articulada para máquinas em movimento.', aces)],
                 ('Sendzimir, zincado, HR, inox ou galvanizado a quente: o guia explica que acabamento usar em cada ambiente.',
                  'Ler o guia de acabamentos', G_ACAB),
                 ('Pedir orçamento de caminhos de cabos', 'Envie-nos as medidas, o acabamento e as quantidades. '
                  'Respondemos com a proposta e o prazo de entrega.'),
                 'Catalogo-Calha',
                 'Caminhos de cabos em chapa, varão e escada | Boflex',
                 'Calhas de chapa perfurada, chapa lisa, varão e escada, com tampas, separadores, curvas e uniões. '
                 'Acabamentos Sendzimir, zincado, HR, inox e galvanizado a quente.')


def pg_fixacao():
    s = cat_slugs('Fixação')
    pg_categoria('fixacao', 'fixa1', 'Fixação',
                 'Suportes, perfis e ferragens para fixar os caminhos de cabos a paredes, tetos e vigas.', 'head-fixacao',
                 [('Suportes e perfis', 'Suportes de parede, de teto, omega e distanciadores, perfil de suspensão e varão '
                   'roscado para pendurar as calhas.', s[:6]),
                  ('Ferragens', 'Grampos, parafusos, porcas-guia, buchas, anilhas e uniões para montar as calhas nos suportes.', s[6:])],
                 ('Os suportes existem em Sendzimir, HR, inox e galvanizado a quente: o guia explica que acabamento usar '
                  'em cada ambiente.', 'Ler o guia de acabamentos', G_ACAB),
                 ('Pedir orçamento de fixação', 'Diga-nos que calha vai montar e onde a vai fixar. Indicamos os suportes '
                  'e enviamos a proposta.'),
                 'Catalogo-Fixacao',
                 'Fixação para caminhos de cabos: suportes, perfis e ferragens | Boflex',
                 'Suportes de parede, de teto, omega e distanciadores, perfil de suspensão, varão roscado, grampos, '
                 'parafusos, porcas-guia, buchas e anilhas para caminhos de cabos.')


def pg_tubos():
    s = cat_slugs('Tubos')
    pg_categoria('tubos', 'tubo1', 'Tubos',
                 'Tubos flexíveis e rígidos para proteger cabos em máquinas, quadros e instalações, e os acessórios para os ligar.',
                 'head-tubos',
                 [('Tubos', 'Anelados em poliamida e polipropileno, metálicos, revestidos, plásticos e rígidos em inox '
                   'ou aço galvanizado.', s[:6]),
                  ('Acessórios para tubo', 'Conectores, distribuidores, porcas e anéis de vedação para ligar os tubos a '
                   'quadros e equipamentos.', s[6:])],
                 ('Vai instalar no exterior? O guia explica o que significa a resistência a raios UV e que tubos a têm.',
                  'Ler o guia de tubos para exterior', G_UV),
                 ('Pedir orçamento de tubos', 'Diga-nos o diâmetro, o material e os metros. Respondemos com a proposta '
                  'e o prazo de entrega.'),
                 'Catalogo-Tubo',
                 'Tubos para proteção de cabos: poliamida, metálicos, inox | Boflex',
                 'Tubos anelados em poliamida e polipropileno, metálicos, revestidos, plásticos e rígidos em inox ou aço '
                 'galvanizado, com conectores, distribuidores, porcas e anéis de vedação.')


# ---------------------------------------------------------------- Sobre nós
def pg_sobre():
    P = Page(MEDIA)
    intro = El('Section', 'sec-int', children=[
        text('int-big', '<p>A Boflex foi criada em fevereiro de 2018 por Bruno Ferreira e atua na área elétrica, na ligação '
             'de cabos e na conectividade elétrica.</p>', 'p1', color=INK, fz=(34, 24, 1.28, 300)),
        box('int-txt', [
            text('int-p1', '<p>Representamos marcas de referência em caminhos de cabos, fixação e tubos e mantemos um '
                 'portefólio com mais de 1350 referências.</p>', 'p2', fz=(18, 17, 1.65, 400)),
            text('int-p2', '<p>Temos equipa e viaturas próprias para entregar o material nas instalações do cliente ou '
                 'diretamente em obra, 365 dias por ano, para que cada projeto termine dentro do prazo.</p>', 'p2',
                 fz=(18, 17, 1.65, 400)),
            btn('int-b', 'Ver os produtos', 'link', link='/produtos', w='max-content'),
        ], gap=20, gapm=16),
    ], cols=['minmax(0px, 1.15fr)', FR], colsm=[FR], cgap=88, gap=0, gapm=28, pad=SEC, padm=SECM)

    tl = [('2018', 'fevereiro', 'Criação da Boflex. A empresa instala-se no Grande Porto.'),
          ('2019', 'novembro', 'Primeira feira: a Concreta 2019, na Exponor.'),
          ('2020', 'março', 'Mudança e ampliação das instalações.'),
          ('2021', 'maio', 'Novas estratégias comerciais.'),
          ('2021', 'setembro', 'Expansão comercial para a ilha da Madeira.'),
          ('2022', 'outubro', 'Segunda feira na Exponor.')]
    trows = [ruled('tl%d' % i, [
        text('tl%d-d' % i, '<h3><span style="color:#F07D00;">%s</span>, %s</h3>' % (y, m), 'h6', color=WHITE),
        text('tl%d-t' % i, '<p>%s</p>' % t, 'p2', color=ONDARK, fz=(18, 17, 1.5, 400)),
    ], last=(i == len(tl)), color=W22B, cols=['--spx(200)', FR], colsm=[FR], cgap=32, gap=0, gapm=4,
        pad=(20, 0, 20, 0), padm=(16, 0, 16, 0)) for i, (y, m, t) in enumerate(tl, 1)]
    percurso = El('Section', 'sec-tl', bg=INK, children=[
        text('tl-h2', '<h2>O nosso percurso</h2>', 'h2', color=WHITE),
        box('tl-list', trows, gap=0, gapm=0),
    ], cols=[FR, 'minmax(0px, 2fr)'], colsm=[FR], cgap=80, gap=0, gapm=28, pad=(104, SIDE, 104, SIDE), padm=SECM)

    mvv = [('Missão', 'Fornecer caminhos de cabos com um serviço de excelência, assente em parcerias sólidas com clientes e fornecedores.'),
           ('Visão', 'Atuar na área dos cabos e da conectividade elétrica com um portefólio de produtos e marcas líderes mundiais.'),
           ('Valores', 'Integridade, compromisso, confiança e inovação.')]
    mrows = [ruled('mv%d' % i, [
        text('mv%d-n' % i, '<h3>%s</h3>' % n, 'h6'),
        text('mv%d-t' % i, '<p>%s</p>' % t, 'p2', fz=(18, 17, 1.55, 400)),
    ], last=(i == len(mvv)), cols=['--spx(150)', FR], colsm=[FR], cgap=28, gap=0, gapm=6,
        pad=(24, 0, 24, 0), padm=(18, 0, 18, 0)) for i, (n, t) in enumerate(mvv, 1)]
    guia = El('Section', 'sec-mv', children=[
        img('mv-img', 'entrega', 'Empilhador a descarregar caminhos de cabos de um camião', h=396, hm=262, al='center'),
        box('mv-txt', [
            text('mv-h2', '<h2>O que nos guia</h2>', 'h2'),
            box('mv-list', mrows, gap=0, gapm=0),
        ], gap=28, gapm=20, al='center'),
    ], cols=[FR, 'minmax(0px, 1.1fr)'], colsm=[FR], cgap=80, gap=0, gapm=32, pad=SEC, padm=SECM)

    rec = [('inpi', 'Logótipo do INPI', 76, 'Marca registada no INPI', 'A Boflex está registada como marca nacional no '
            'Instituto Nacional da Propriedade Industrial, na classe 9: calhas para cabos elétricos.',
            'Descarregar registo (PDF)', 'Boflex_INPI'),
           ('scoring', 'Selo SCORING TOP 5% Melhores PME de Portugal 2021', 150, 'TOP 5% Melhores PME 2021',
            'A SCORING atribuiu à Boflex um Índice de Desempenho e Solidez Financeira «Excelente», com base nas contas de 2020.',
            'Descarregar certificado (PDF)', 'CERTIFICADO-TOP-5-2021-SCORING')]
    rrows = []
    for i, (im, alt, h, t, d, l, key) in enumerate(rec, 1):
        uri, w, hh = MEDIA[im]
        wd = round(h * w / hh)
        hm = round(h * 0.8)
        rrows.append(ruled('rc%d' % i, [
            img('rc%d-i' % i, im, alt, w=wd, h=h, wm=round(hm * w / hh), hm=hm, mode='fit', al='center'),
            box('rc%d-txt' % i, [
                text('rc%d-h' % i, '<h3>%s</h3>' % t, 'h5'),
                text('rc%d-p' % i, '<p>%s</p>' % d, 'p2', w=560, wm='100%'),
                btn('rc%d-b' % i, l, 'link', w='max-content', **PDF(key)),
            ], gap=10, gapm=8, al='center'),
        ], last=(i == len(rec)), cols=['--spx(220)', FR], colsm=[FR], cgap=40, gap=0, gapm=20,
            pad=(36, 0, 36, 0), padm=(28, 0, 28, 0)))
    distincoes = El('Section', 'sec-rc', bg=PAPER, children=[
        text('rc-h2', '<h2>Distinções</h2>', 'h2'),
        box('rc-list', rrows, gap=0, gapm=0),
    ], cols=[FR, 'minmax(0px, 2fr)'], colsm=[FR], cgap=80, gap=0, gapm=28, pad=(104, SIDE, 104, SIDE), padm=SECM)

    write_page(P, [
        head('Sobre nós', 'Desde 2018 a fornecer caminhos de cabos, fixação e tubos a instaladores e empresas de todo o país.',
             'head-sobre', [HOME_T, ('Sobre nós', None)]),
        intro, percurso, guia, distincoes,
        band('A apresentação institucional resume a empresa, as marcas e os produtos em PDF.',
             'Descarregar apresentação (PDF)', PDFS.get('Apresentacao_Empresa')),
        contacto_sec(),
    ], slug='sobre-nos', page_id='sobr1', title='Sobre nós',
        seo_title='Sobre nós | Boflex, componentes elétricos em Gondomar desde 2018',
        seo_desc='A Boflex foi criada em 2018 e fornece caminhos de cabos, fixação e tubos a instaladores e empresas, '
                 'com equipa e viaturas próprias para entregar em obra.')


# ---------------------------------------------------------------- Sustentabilidade
def pg_sust():
    P = Page(MEDIA)
    facts = [('73 das 169 metas', 'A Interflex cumpre as 35 metas dos Objetivos de Desenvolvimento Sustentável obrigatórias '
              'para a sua atividade e mais 38 metas adicionais.'),
             ('Energia solar', 'Painéis fotovoltaicos para autoconsumo.'),
             ('Geotermia', 'Sistemas geotérmicos nos escritórios.'),
             ('Maquinaria', 'Máquinas mais eficientes.')]
    frows = [ruled('sf%d' % i, [
        text('sf%d-n' % i, '<h3>%s</h3>' % n, 'h6'),
        text('sf%d-t' % i, '<p>%s</p>' % t, 'p2', fz=(18, 17, 1.55, 400)),
    ], last=(i == len(facts)), cols=['--spx(240)', FR], colsm=[FR], cgap=32, gap=0, gapm=6,
        pad=(22, 0, 22, 0), padm=(18, 0, 18, 0)) for i, (n, t) in enumerate(facts, 1)]
    uri, w, hh = MEDIA['marca-interflex']
    fabricante = El('Section', 'sec-fab', children=[
        box('fab-l', [
            text('fab-h2', '<h2>O fabricante</h2>', 'h2'),
            img('fab-logo', 'marca-interflex', 'Interflex', w=round(40 * w / hh), h=40, wm=round(40 * w / hh), hm=40, mode='fit'),
        ], gap=22, gapm=16),
        box('fab-r', [
            text('fab-big', '<p>Os caminhos de cabos VIATEC e VIAFIL e os tubos NYLOFIX que fornecemos são fabricados pela '
                 'Interflex. Em julho de 2024 a Interflex recebeu a certificação IFGICT, que confirma o alinhamento com os '
                 '17 Objetivos de Desenvolvimento Sustentável da ONU para 2030.</p>', 'p1', color=INK, fz=(26, 21, 1.38, 300)),
            box('fab-list', frows, gap=0, gapm=0),
        ], gap=28, gapm=22),
    ], cols=[FR, 'minmax(0px, 1.5fr)'], colsm=[FR], cgap=80, gap=0, gapm=28, pad=SEC, padm=SECM)

    prods = [('Acabamento HR', 'Liga de zinco, alumínio e magnésio com resistência de classe 8, sete vezes superior à do '
              'galvanizado a quente. Reciclável.', 'Descarregar desdobrável HR (PDF)', PDF('Dobravel-HR')),
             ('NYLOFIX ECOLINE', 'Gama de tubos da Interflex feita com material biodegradável.',
              'Pedir informação sobre a gama', {'link': '/contactos'})]
    prow = [ruled('sp%d' % i, [
        text('sp%d-h' % i, '<h3>%s</h3>' % t, 'h5', color=WHITE),
        text('sp%d-p' % i, '<p>%s</p>' % d, 'p2', color=ONDARK, w=480, wm='100%'),
        btn('sp%d-b' % i, l, 'linkdark', w='max-content', **lk),
    ], last=(i == len(prods)), color='rgba(255, 255, 255, 0.2)', gap=10, gapm=8, pad=(28, 0, 22, 0), padm=(24, 0, 18, 0))
        for i, (t, d, l, lk) in enumerate(prods, 1)]
    nos_produtos = El('Section', 'sec-sp', bg=INK, children=[
        box('sp-txt', [
            text('sp-h2', '<h2>Nos produtos</h2>', 'h2', color=WHITE),
            box('sp-list', prow, gap=0, gapm=0),
        ], gap=22, gapm=20, al='center'),
        img('sp-img', 'flyers', 'Desdobráveis da Boflex sobre o acabamento HR e sobre tubos', h=417, hm=262, mode='fit', al='center'),
    ], cols=[FR, 'minmax(0px, 1.05fr)'], colsm=[FR], cgap=72, gap=0, gapm=36, pad=SEC, padm=SECM)

    write_page(P, [
        head('Sustentabilidade', 'Trabalhamos com a Interflex, fabricante com certificação IFGICT de alinhamento com os '
             'Objetivos de Desenvolvimento Sustentável da ONU.', 'head-sust', [HOME_T, ('Sustentabilidade', None)], h1m=36),
        fabricante, nos_produtos,
        cta('Precisa de documentação para a sua obra?', 'Pedimos ao fabricante os certificados e as declarações de que o '
            'seu projeto precisa.', 'Pedir documentação'),
    ], slug='sustentabilidade', page_id='sust1', title='Sustentabilidade',
        seo_title='Sustentabilidade | Boflex',
        seo_desc='A Boflex trabalha com a Interflex, fabricante com certificação IFGICT de alinhamento com os Objetivos '
                 'de Desenvolvimento Sustentável da ONU. Acabamento HR reciclável e gama NYLOFIX ECOLINE.')


if __name__ == '__main__':
    for slug, fn in (('produtos', pg_produtos), ('caminhos-de-cabos', pg_caminhos), ('fixacao', pg_fixacao), ('tubos', pg_tubos),
                     ('sobre-nos', pg_sobre), ('sustentabilidade', pg_sust)):
        if want(slug):
            fn()

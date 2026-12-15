#!/usr/bin/env python3
"""Boflex homepage (design approved 15 Dec 2026). Run from the workspace root."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

MEDIA = load_media()
P = Page(MEDIA)
W24 = 'rgba(255, 255, 255, 0.24)'
W20 = 'rgba(255, 255, 255, 0.2)'


def fam(n, name, count, href, first=False):
    r = 'fam%d' % n
    return box(r, [
        text(r + '-n', '<p>%s</p>' % a(href, name), 'p1', color=WHITE, fz=(18, 17, 1.3, 400), al='center'),
        text(r + '-c', '<p>%s</p>' % count, 'p3', color=SOFT, fz=(15, 14, 1.3, 400), al='center', w='max-content', wm='max-content'),
        icon(r + '-i', al='center'),
    ], cols=[FR, 'max-content', 'max-content'], colsm=[FR, 'max-content', 'max-content'], cgap=14, cgapm=12, gap=0, gapm=0,
        pad=(18, 0, 18, 0), padm=(16, 0, 16, 0), bd={'t': (1, 'transparent' if first else W22)})


hero = El('Section', 'sec-hero', bg=DARKER, bgimg='hero-bg', bgfocal=(70, 50), bgopm=0.55, children=[
    box('hero-main', [
        box('hero-txt', [
            text('hero-h1', '<h1>Um caminho<br>de <span style="color:#F07D00;font-weight:600;">soluções</span></h1>', 'h1',
                 color=WHITE, fz=(104, 48, 0.96, 300), ls='0.005em'),
            text('hero-p', '<p>Caminhos de cabos, fixação e tubos para instalações elétricas, entregues nas suas instalações '
                 'ou em obra por viaturas próprias.</p>', 'p1', color=SOFT, fz=(20, 18, 1.5, 400), w=560, wm='100%'),
            box('hero-btns', [
                btn('hero-b1', 'Ver produtos', 'primary', link='/produtos', w='max-content'),
                btn('hero-b2', 'Pedir orçamento', 'ondark', link='/contactos', w='max-content'),
            ], cols=['max-content', 'max-content'], colsm=['max-content'], cgap=14, gap=14, gapm=12,
                w='max-content', wm='max-content', mt=6, mtm=4),
        ], gap=28, gapm=22, al='end'),
        box('hero-fam', [
            fam(1, 'Caminhos de cabos', '24 produtos', '/caminhos-de-cabos', first=True),
            fam(2, 'Fixação', '12 produtos', '/fixacao'),
            fam(3, 'Tubos', '11 produtos', '/tubos'),
        ], gap=0, gapm=0, pad=(6, 20, 6, 20), padm=(4, 16, 4, 16), bg='#0E1114', bgo=0.78, al='end'),
    ], cols=['minmax(0px, 1.75fr)', FR], colsm=[FR], cgap=64, gap=0, gapm=36,
        pad=(204, SIDE, 56, SIDE), padm=(72, SIDEM, 36, SIDEM)),
    box('hero-strip', [strip('hero-strip-i')], bg='#0E1114', bgo=0.6),
], gap=0, gapm=0)

MARCAS = [('interflex', 'Interflex', 29), ('viafil', 'Viafil', 22), ('viatec', 'Viatec', 20), ('viatrak', 'Viatrak', 20),
          ('nylofix', 'Nylofix', 15), ('bridex', 'Bridex', 22), ('plastichain', 'Plastichain', 18), ('armengol', 'Armengol', 26)]


def marca(key, name, h):
    uri, w, hh = MEDIA['marca-' + key]
    wd = round(h * w / hh)
    return img('mar-' + key, 'marca-' + key, name, w=wd, h=h, wm=wd, hm=h, mode='fit', al='center', js='center', jsm='start')


marcas = El('Section', 'sec-mar', children=[
    text('mar-t', '<p>Marcas que representamos</p>', 'p3', fz=(15, 15, 1.35, 500), al='center', w=130, wm='100%'),
    box('mar-logos', [marca(*m) for m in MARCAS], cols=[FR] * 8, colsm=[FR, FR], cgap=20, cgapm=24, gap=0, gapm=30, al='center'),
], cols=['max-content', FR], colsm=[FR], cgap=48, gap=0, gapm=28, pad=(44, SIDE, 44, SIDE), padm=(40, SIDEM, 40, SIDEM))


def tile(t, title, desc, count, media_key, href, h):
    return box(t, [
        box(t + '-pill', [text(t + '-c', '<p>%s</p>' % count, 'p3', color=WHITE, fz=(14, 14, 1.3, 500), ls='0.04em')],
            pad=(7, 12, 7, 12), padm=(7, 12, 7, 12), bg='#0E1114', bgo=0.72, rad=2, w='max-content', wm='max-content'),
        box(t + '-bot', [
            box(t + '-txt', [
                text(t + '-h', '<h3>%s</h3>' % a(href, title), 'h3', color=WHITE),
                text(t + '-p', '<p>%s</p>' % desc, 'p2', color='#E0E4E8', fz=(16, 16, 1.45, 400), w=440, wm='100%'),
            ], gap=10, gapm=8, al='end'),
            box(t + '-go', [icon(t + '-i', color=INK, al='center', js='center')], bg=ORANGE, rad=2,
                w=52, h=52, wm=48, hm=48, al='end', rows=['1fr'], rowsm=['1fr']),
        ], cols=[FR, 'max-content'], colsm=[FR, 'max-content'], cgap=24, cgapm=16, gap=0, gapm=0, al='end'),
    ], rows=['auto', '1fr'], rowsm=['auto', '1fr'], gap=0, gapm=0, pad=(28, 30, 28, 30), padm=(20, 20, 20, 20),
        bg=DARKER, bgimg=media_key, h=h, hm=320)


produtos = El('Section', 'sec-prod', bg=PAPER, children=[
    box('prod-head', [
        text('prod-h2', '<h2>Produtos</h2>', 'h2', al='end'),
        box('prod-intro', [
            text('prod-p', '<p>Três famílias para conduzir, fixar e proteger cabos elétricos, com mais de 1350 referências '
                 'disponíveis e ficha técnica por produto.</p>', 'p1', w=540, wm='100%'),
            btn('prod-all', 'Ver todos os produtos', 'link', link='/produtos', w='max-content'),
        ], gap=14, gapm=10, al='end'),
    ], cols=[FR, FR], colsm=[FR], cgap=64, gap=0, gapm=20),
    box('prod-grid', [
        tile('til1', 'Caminhos de cabos', 'Chapa perfurada, chapa lisa, varão, escada e articulada.', '24 produtos',
             'tile-caminhos', '/caminhos-de-cabos', 664),
        box('prod-col', [
            tile('til2', 'Fixação', 'Suportes de teto, parede e chão, perfis, varão roscado, grampos, porcas e parafusos.',
                 '12 produtos', 'tile-fixacao', '/fixacao', 320),
            tile('til3', 'Tubos', 'Poliamida, polipropileno, metálicos, inox, aço galvanizado e resistentes a raios UV.',
                 '11 produtos', 'tile-tubos', '/tubos', 320),
        ], gap=24, gapm=16),
    ], cols=['minmax(0px, 1.12fr)', FR], colsm=[FR], cgap=24, gap=0, gapm=16),
], gap=56, gapm=36, pad=SEC, padm=SECM)


def fact(n, num, label, last=False):
    r = 'fact%d' % n
    return ruled(r, [
        text(r + '-n', '<h5>%s</h5>' % num, 'h5', al='center'),
        text(r + '-l', '<p>%s</p>' % label, 'p2', al='center'),
    ], last=last, cols=['--spx(96)', FR], colsm=['--spx(88)', FR], cgap=20, cgapm=12, gap=0, gapm=0,
        pad=(16, 0, 16, 0), padm=(14, 0, 14, 0))


empresa = El('Section', 'sec-emp', children=[
    img('emp-img', 'empresa', 'Carrinha da Boflex numa obra em construção', h=415, hm=262, al='center'),
    box('emp-txt', [
        text('emp-h2', '<h2>Em Gondomar desde 2018</h2>', 'h2'),
        text('emp-p', '<p>A Boflex atua na área elétrica através da representação de marcas de referência em caminhos de cabos, '
             'fixação e tubos. Temos equipa comercial para o Norte, o Sul, as Ilhas e os PALOP, e viaturas próprias que levam '
             'o material até às instalações ou à obra do cliente.</p>', 'p2', fz=(18, 17, 1.6, 400), w=520, wm='100%'),
        box('emp-facts', [
            fact(1, '+1350', 'referências disponíveis'),
            fact(2, '+300', 'projetos concluídos'),
            fact(3, '+150', 'clientes', last=True),
        ], gap=0, gapm=0, w=520, wm='100%'),
        btn('emp-btn', 'Conhecer a empresa', 'secondary', link='/sobre-nos', w='max-content'),
    ], gap=26, gapm=22, al='center'),
], cols=['minmax(0px, 1.05fr)', FR], colsm=[FR], cgap=80, gap=0, gapm=36, pad=SEC, padm=SECM)


def dl(n, title, desc, label, last=False):
    r = 'dl%d' % n
    return ruled(r, [
        text(r + '-h', '<h5>%s</h5>' % title, 'h5', color=WHITE),
        text(r + '-p', '<p>%s</p>' % desc, 'p2', color=ONDARK, w=480, wm='100%'),
        btn(r + '-b', label, 'linkdark', w='max-content'),
    ], last=last, color=W20, gap=10, gapm=8, pad=(28, 0, 22, 0), padm=(24, 0, 18, 0))


downloads = El('Section', 'sec-dl', bg=INK, children=[
    box('dl-txt', [
        text('dl-h2', '<h2>Novidades para descarregar</h2>', 'h2', color=WHITE),
        box('dl-list', [
            dl(1, 'Acabamento HR', 'Acabamento de alta resistência, classe 8, sete vezes superior ao acabamento galvanizado '
               'a quente. Reciclável.', 'Descarregar desdobrável HR (PDF)'),
            dl(2, 'Tubos', 'Tubos em poliamida, polipropileno, metálicos e plásticos para aplicações interiores e exteriores.',
               'Descarregar desdobrável Tubos (PDF)', last=True),
        ], gap=0, gapm=0),
    ], gap=22, gapm=20, al='center'),
    img('dl-img', 'flyers', 'Desdobráveis da Boflex sobre o acabamento HR e sobre tubos', h=417, hm=262, mode='fit', al='center'),
], cols=[FR, 'minmax(0px, 1.05fr)'], colsm=[FR], cgap=72, gap=0, gapm=36, pad=SEC, padm=SECM)

GUIAS = [('Caminhos de cabos', 'Sendzimir, zincado, HR, inox ou galvanizado a quente: que acabamento escolher'),
         ('Caminhos de cabos', 'Chapa perfurada, chapa lisa, varão ou escada: qual usar em cada instalação'),
         ('Tubos', 'Tubos para exterior: o que significa a resistência a raios UV')]


def guia(n, cat, title, last=False):
    r = 'gui%d' % n
    return ruled(r, [
        text(r + '-t', '<h6>%s</h6>' % a('/guias-tecnicos', title), 'h6', fz=(23, 20, 1.28, 500), al='center', w=520, wm='100%'),
        text(r + '-c', '<p>%s</p>' % cat, 'p3', al='center', w='max-content', hidem=True),
        icon(r + '-i', al='center'),
    ], last=last, cols=[FR, 'max-content', 'max-content'], colsm=[FR, 'max-content'], cgap=18, cgapm=16, gap=0, gapm=0,
        pad=(26, 0, 26, 0), padm=(20, 0, 20, 0))


guias = El('Section', 'sec-gui', children=[
    box('gui-txt', [
        text('gui-h2', '<h2>Guias técnicos</h2>', 'h2'),
        text('gui-p', '<p>Respostas às dúvidas mais comuns na escolha de caminhos de cabos, fixação e tubos.</p>', 'p2',
             fz=(18, 17, 1.6, 400), w=380, wm='100%'),
        btn('gui-all', 'Ver todos os guias', 'link', link='/guias-tecnicos', w='max-content'),
    ], gap=22, gapm=16),
    box('gui-list', [guia(i + 1, c, t, last=(i == len(GUIAS) - 1)) for i, (c, t) in enumerate(GUIAS)], gap=0, gapm=0),
], cols=[FR, 'minmax(0px, 1.7fr)'], colsm=[FR], cgap=80, gap=0, gapm=32, pad=SEC, padm=SECM)


def crow(n, label, small, value, href, last=False):
    r = 'ctc%d' % n
    lab = [text(r + '-l', '<p>%s</p>' % label, 'p3', color='#D7DCE1', fz=(15, 15, 1.4, 400))]
    if small:
        lab.append(text(r + '-s', '<p>%s</p>' % small, 'p3', color='#D7DCE1', fz=(13, 13, 1.4, 400)))
    return ruled(r, [
        box(r + '-lab', lab, gap=2, gapm=2, al='center'),
        text(r + '-v', '<p>%s</p>' % a(href, value), 'p1', color=WHITE, fz=(21, 19, 1.3, 500), al='center',
             w='max-content', wm='max-content', js='end', jsm='start'),
    ], last=last, color=W24, cols=[FR, 'max-content'], colsm=[FR], cgap=24, gap=0, gapm=4, pad=(20, 0, 20, 0), padm=(14, 0, 14, 0))


contacto = El('Section', 'sec-ctc', bg=DARKER, bgimg='contacto-bg', bgfocal=(80, 60), bgopm=0.3, children=[
    box('ctc-txt', [
        text('ctc-h2', '<h2>Visite-nos em Gondomar</h2>', 'h2', color=WHITE),
        text('ctc-p', '<p>Marque uma visita às nossas instalações ou peça uma proposta para a sua obra.</p>', 'p1', color=SOFT),
        box('ctc-list', [
            crow(1, 'Propostas e orçamentos', None, 'comercial@boflex.pt', 'mailto:comercial@boflex.pt'),
            crow(2, 'Telefone', 'Chamada para rede móvel nacional', '(+351) 911 703 615', 'tel:+351911703615', last=True),
        ], gap=0, gapm=0),
        box('ctc-btns', [
            btn('ctc-b1', 'Pedir orçamento', 'primary', link='/contactos', w='max-content'),
            btn('ctc-b2', 'Ver localização', 'ondark', w='max-content',
                link='https://www.google.com/maps/search/?api=1&query=Boflex+Componentes+El%C3%A9tricos%2C+Rua+das+Mimosas%2C+S%C3%A3o+Pedro+da+Cova'),
        ], cols=['max-content', 'max-content'], colsm=['max-content'], cgap=14, gap=14, gapm=12, w='max-content', wm='max-content'),
    ], gap=28, gapm=22, w=520, wm='100%'),
], pad=(104, SIDE, 104, SIDE), padm=(72, SIDEM, 72, SIDEM))

write_page(P, [hero, marcas, produtos, empresa, downloads, guias, contacto],
           seo_title='Boflex | Caminhos de cabos, fixação e tubos para instalações elétricas',
           seo_desc='A Boflex representa marcas de referência em caminhos de cabos, fixação e tubos. Em Gondomar desde 2018, '
                    'com entrega por viaturas próprias nas suas instalações ou em obra.')

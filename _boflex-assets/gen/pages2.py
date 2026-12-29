#!/usr/bin/env python3
"""Boflex inner pages, part 2: Guias técnicos (list and three guides), Contactos and the two legal pages.
Run from the workspace root: python3 .northflow-gen/pages2.py [slug ...]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

MEDIA = load_media()
PRODS = load_products()
BY = {p['slug']: p for p in PRODS}
ONLY = set(sys.argv[1:])
HOME_T = ('Início', '/')
GUIAS_T = ('Guias técnicos', '/guias-tecnicos')
PLINKS = product_links(PRODS)   # slug -> product page link

GUIAS = [
    ('acabamentos-caminhos-de-cabos', 'Caminhos de cabos',
     'Sendzimir, zincado, HR, inox ou galvanizado a quente: que acabamento escolher',
     'O ambiente da instalação decide o acabamento. Este guia compara os cinco e diz onde usar cada um.'),
    ('tipos-de-caminho-de-cabos', 'Caminhos de cabos',
     'Chapa perfurada, chapa lisa, varão ou escada: qual usar em cada instalação',
     'As diferenças entre os quatro tipos de calha, as abas disponíveis e os acessórios de cada um.'),
    ('tubos-para-exterior-uv', 'Tubos',
     'Tubos para exterior: o que significa a resistência a raios UV',
     'Que tubos aguentam a exposição ao sol e em que aplicações fazem sentido.'),
]


def want(slug):
    return not ONLY or slug in ONLY


# ---------------------------------------------------------------- Guias (lista)
def pg_guias():
    P = Page(MEDIA)
    rows = []
    for i, (slug, cat, title, desc) in enumerate(GUIAS, 1):
        href = '/guias-tecnicos/' + slug
        rows.append(ruled('gr%d' % i, [
            box('gr%d-txt' % i, [
                text('gr%d-t' % i, '<h2>%s</h2>' % a(href, title), 'h4', fz=(30, 23, 1.2, 500), w=760, wm='100%'),
                text('gr%d-d' % i, '<p>%s</p>' % desc, 'p2', fz=(18, 17, 1.55, 400), w=680, wm='100%'),
            ], gap=10, gapm=8, al='center'),
            text('gr%d-c' % i, '<p>%s</p>' % cat, 'p3', al='center', hidem=True),
            icon('gr%d-i' % i, al='center', js='end'),
        ], last=(i == len(GUIAS)), cols=[FR, '--spx(190)', 'max-content'], colsm=[FR, 'max-content'], cgap=32, cgapm=16,
            gap=0, gapm=0, pad=(34, 0, 34, 0), padm=(26, 0, 26, 0)))
    lista = El('Section', 'sec-gl', children=[box('gl-list', rows, gap=0, gapm=0)],
               pad=(72, SIDE, 112, SIDE), padm=(40, SIDEM, 72, SIDEM))
    write_page(P, [
        plainhead('Guias técnicos', 'Respostas às dúvidas mais comuns na escolha de caminhos de cabos, fixação e tubos.',
                  [HOME_T, ('Guias técnicos', None)], h1m=40),
        lista,
        cta('Tem uma dúvida que não está aqui?', 'Envie-nos a pergunta. Respondemos por email e as dúvidas mais frequentes '
            'passam a guia.', 'Enviar pergunta'),
    ], slug='guias-tecnicos', page_id='guia1', title='Guias técnicos',
        seo_title='Guias técnicos de caminhos de cabos, fixação e tubos | Boflex',
        seo_desc='Guias práticos da Boflex: que acabamento escolher, que tipo de calha usar em cada instalação e que tubos '
                 'aguentam o exterior.')


# ---------------------------------------------------------------- Guia (artigo)
def article(slug, page_id, short, title, meta, lead, table, blocks, rel, rel_title, aside, seo_title, seo_desc):
    """table: (col1, col2, [(a, b)]). blocks: [('h', text) | ('p', text)]."""
    P = Page(MEDIA)
    c1, c2, trs = table
    TC = ['minmax(0px, 0.72fr)', FR]
    thead = box('tb-h', [
        text('tb-h1', '<p>%s</p>' % c1, 'p3', color=WHITE, fz=(14, 13, 1.3, 500), ls='0.03em'),
        text('tb-h2', '<p>%s</p>' % c2, 'p3', color=WHITE, fz=(14, 13, 1.3, 500), ls='0.03em'),
    ], cols=TC, colsm=TC, cgap=16, cgapm=12, gap=0, gapm=0, pad=(14, 16, 14, 16), padm=(12, 12, 12, 12), bg=INK)
    tbody = [box('tb-r%d' % i, [
        text('tb-r%d-a' % i, '<p>%s</p>' % x, 'p2', color=INK, fz=(17, 15, 1.4, 500)),
        text('tb-r%d-b' % i, '<p>%s</p>' % y, 'p2', fz=(17, 15, 1.5, 400)),
    ], cols=TC, colsm=TC, cgap=16, cgapm=12, gap=0, gapm=0, pad=(14, 16, 14, 16), padm=(12, 12, 12, 12),
        bd={'t': (1, LINE)}) for i, (x, y) in enumerate(trs, 1)]
    tbl = box('tb', [thead] + tbody, gap=0, gapm=0, bd={'t': ALL, 'b': ALL, 'l': ALL, 'r': ALL}, enter=False)
    body = [
        text('ar-h1', '<h1>%s</h1>' % title, 'h4', fz=(50, 31, 1.08, 500), ls='-0.005em'),
        text('ar-meta', '<p>%s</p>' % meta, 'p3'),
        text('ar-lead', '<p>%s</p>' % lead, 'p1', color=INK, fz=(23, 20, 1.5, 300), mt=8, mtm=4),
        text('ar-res', '<h2>Resumo</h2>', 'h4', fz=(30, 24, 1.2, 500), mt=28, mtm=20),
        tbl,
    ]
    n = 0
    for kind, t in blocks:
        n += 1
        if kind == 'h':
            body.append(text('ar-b%d' % n, '<h2>%s</h2>' % t, 'h4', fz=(30, 24, 1.2, 500), mt=28, mtm=20))
        else:
            body.append(text('ar-b%d' % n, '<p>%s</p>' % t, 'p1', color='#2B3136', fz=(19, 17, 1.7, 400)))
    at, ap = aside
    side = box('ar-side', [
        text('as-h', '<h2>%s</h2>' % at, 'h6', fz=(22, 20, 1.3, 500)),
        text('as-p', '<p>%s</p>' % ap, 'p2', fz=(17, 16, 1.55, 400)),
        btn('as-b', 'Pedir orçamento', 'primary', link='/contactos', w='max-content'),
    ], gap=18, gapm=14, pad=(28, 28, 28, 28), padm=(24, 20, 24, 20), bg=PAPER)
    artigo = El('Section', 'sec-art', children=[
        crumbs('ar-cr', [HOME_T, GUIAS_T, (short, None)], dark=False),
        box('ar-grid', [
            box('ar-body', body, gap=22, gapm=18),
            side,
        ], cols=['--spx(720)', FR], colsm=[FR], cgap=88, gap=0, gapm=40),
    ], gap=44, gapm=28, pad=(32, SIDE, 104, SIDE), padm=(24, SIDEM, 64, SIDEM))
    relacionados = El('Section', 'sec-rel', bg=PAPER, children=[
        text('rel-h2', '<h2>%s</h2>' % rel_title, 'h2', fz=(44, 32, 1.05, 300)),
        pgrid('rel-grid', 'rl', [BY[s] for s in rel], PLINKS),
    ], gap=40, gapm=28, pad=(96, SIDE, 96, SIDE), padm=(64, SIDEM, 64, SIDEM))
    write_page(P, [artigo, relacionados], slug='guias-tecnicos/' + slug, page_id=page_id, title=short,
               seo_title=seo_title, seo_desc=seo_desc)


def pg_guia_acabamentos():
    article(
        'acabamentos-caminhos-de-cabos', 'gacb1', 'Que acabamento escolher',
        'Sendzimir, zincado, HR, inox ou galvanizado a quente: que acabamento escolher', 'Guia de caminhos de cabos',
        'O acabamento protege o aço da corrosão. Escolhe-se pelo ambiente onde a calha vai ficar: quanto mais húmido ou '
        'agressivo, mais resistente tem de ser.',
        ('Acabamento', 'Onde usar', [
            ('Galvanizado Sendzimir (S)', 'Interiores secos'),
            ('Zincado (Z)', 'Interiores normais'),
            ('Alta Resistência (HR)', 'Exteriores industriais, rurais e marítimos, interiores húmidos e ambientes agressivos'),
            ('Galvanizado a quente (G)', 'Exteriores industriais, rurais e marítimos e interiores agressivos'),
            ('Inox (AISI 304 ou 316)', 'Todos os ambientes, incluindo a indústria alimentar')]),
        [('h', 'Galvanizado Sendzimir (S)'),
         ('p', 'O aço é galvanizado em contínuo antes de a calha ser fabricada, com 275 g/m² de zinco (DX51D +Z275, norma '
               'UNE-EN 10346). É o acabamento habitual das calhas de chapa e serve para interiores secos, sem contaminantes agressivos.'),
         ('h', 'Zincado (Z)'),
         ('p', 'É o acabamento das calhas de varão mais simples e do varão roscado. Serve para interiores normais, sem humidade.'),
         ('h', 'Alta Resistência (HR)'),
         ('p', 'Aço com uma liga de zinco, alumínio e magnésio. Tem resistência de classe 8, sete vezes superior à do '
               'galvanizado a quente, e é reciclável. Usa-se no exterior, em interiores húmidos e em ambientes industriais, '
               'rurais, marítimos e agressivos.'),
         ('h', 'Galvanizado a quente (G)'),
         ('p', 'A peça é mergulhada em zinco a 450-460 °C depois de fabricada, o que cobre também os cortes e as soldaduras '
               '(UNE-EN ISO 1461, média mínima de 45 µm). É o acabamento das calhas em escada.'),
         ('h', 'Inox'),
         ('p', 'Calhas de varão em aço inoxidável AISI 304 ou AISI 316. Servem para todos os ambientes, incluindo a indústria alimentar.')],
        ['chapa-perfurada-aba-60', 'varao-aba-60', 'escada-aba-60', 'tampa'], 'Produtos deste guia',
        ('Tem uma instalação concreta?', 'Diga-nos o ambiente e as medidas. Indicamos o acabamento e enviamos a proposta.'),
        'Que acabamento escolher para caminhos de cabos | Boflex',
        'Sendzimir, zincado, HR, inox ou galvanizado a quente: onde usar cada acabamento de caminho de cabos, do interior '
        'seco ao exterior marítimo.')


def pg_guia_tipos():
    article(
        'tipos-de-caminho-de-cabos', 'gtip1', 'Que tipo de calha usar',
        'Chapa perfurada, chapa lisa, varão ou escada: qual usar em cada instalação', 'Guia de caminhos de cabos',
        'Os quatro tipos de calha suportam e encaminham cabos elétricos. Diferem no fundo, na ventilação dos cabos, nas '
        'larguras disponíveis e no acabamento em que são fabricados.',
        ('Tipo de calha', 'Quando usar', [
            ('Chapa perfurada', 'Uso geral em interiores. Abas de 35 a 110 mm, larguras até 600 mm'),
            ('Chapa lisa', 'Quando os cabos precisam de um fundo fechado. Abas de 60 a 110 mm, larguras até 600 mm'),
            ('Varão', 'Quando a ventilação dos cabos conta. Abas de 30, 60 e 110 mm, também em inox'),
            ('Escada', 'Cargas elevadas e grandes larguras, até 1000 mm. Abas de 60 e 100 mm')]),
        [('h', 'Chapa perfurada'),
         ('p', 'Calha de chapa de aço com o fundo perfurado (nível de perfuração B da norma UNE-EN 61537). Os troços de '
               '3 metros encaixam uns nos outros sem peças de união. Existe com abas de 35, 60, 85 e 110 mm e larguras de '
               '100 a 600 mm (até 300 mm na aba 35), em galvanizado Sendzimir ou Alta Resistência.'),
         ('h', 'Chapa lisa'),
         ('p', 'Igual à perfurada, mas com o fundo liso (nível de perfuração A), que suporta e protege os cabos em toda a '
               'largura. Existe com abas de 60, 85 e 110 mm e larguras de 100 a 600 mm, em galvanizado Sendzimir ou Alta '
               'Resistência.'),
         ('h', 'Varão'),
         ('p', 'Calha em rede de varão de aço electrossoldada, que deixa os cabos ventilados. Os bordos superiores são '
               'inclinados para evitar lesões durante a instalação. Existe com abas de 30, 60 e 110 mm e larguras de 60 a '
               '600 mm, em zincado, Alta Resistência e inox AISI 304 ou AISI 316.'),
         ('h', 'Escada'),
         ('p', 'Calha tipo escada em aço galvanizado a quente, para cargas elevadas e grandes larguras: de 100 a 1000 mm, '
               'com abas de 60 e 100 mm. É indicada para exteriores industriais, rurais e marítimos e para interiores agressivos.'),
         ('h', 'Acessórios'),
         ('p', 'As calhas de chapa têm tampas, separadores, curvas, derivações e reduções com as mesmas abas. As calhas de '
               'varão têm separador próprio. As uniões e os suportes de fixação escolhem-se pelo tipo e pela largura da calha.')],
        ['chapa-perfurada-aba-60', 'chapa-lisa-aba-60', 'varao-aba-60', 'escada-aba-60'], 'Produtos deste guia',
        ('Não sabe que calha escolher?', 'Diga-nos os cabos que vai passar e o local da instalação. Indicamos a calha e '
         'enviamos a proposta.'),
        'Chapa perfurada, lisa, varão ou escada: que calha usar | Boflex',
        'As diferenças entre calhas de chapa perfurada, chapa lisa, varão e escada: fundo, ventilação, abas, larguras e '
        'acabamentos disponíveis.')


def pg_guia_uv():
    article(
        'tubos-para-exterior-uv', 'guv01', 'Tubos para exterior',
        'Tubos para exterior: o que significa a resistência a raios UV', 'Guia de tubos',
        'A radiação ultravioleta do sol degrada muitos plásticos: com o tempo o tubo perde flexibilidade, estala e deixa de '
        'proteger o cabo. Um tubo resistente a UV é feito com um material ou um revestimento que aguenta essa exposição.',
        ('Tubo', 'Onde usar', [
            ('Polipropileno PPT', 'Alta resistência a UV. Ambientes ácidos, indústria química e refinarias'),
            ('Metálico ONDAPLAST HF-UV', 'Exterior com UV e interiores com exigências de segurança contra incêndio'),
            ('Plástico HELITROPIC', 'Instalações ao ar livre com forte exposição a UV'),
            ('Poliamida de cor negra', 'Máquinas e equipamentos no exterior, com classificação UL 746C f1')]),
        [('h', 'Polipropileno PPT'),
         ('p', 'Tubo anelado flexível com alta resistência a UV, para temperaturas de -25 a +80 °C. Usa-se em ambientes '
               'ácidos, na indústria química e em refinarias.'),
         ('h', 'Metálico com revestimento: ONDAPLAST HF-UV'),
         ('p', 'Tubo metálico flexível em aço galvanizado com revestimento em poliolefina, livre de halogénios e resistente a '
               'UV, para temperaturas de -45 a +90 °C. Junta a proteção mecânica do tubo metálico à resistência ao exterior.'),
         ('h', 'Plástico helicoidal: HELITROPIC'),
         ('p', 'Tubo flexível em PVC com espiral interna rígida, na versão resistente a UV, para temperaturas de -5 a '
               '+70 °C. É indicado para instalações ao ar livre.'),
         ('h', 'Poliamida de cor negra'),
         ('p', 'Os tubos anelados de poliamida ECT, AGT e STT na cor negra têm classificação UL 746C f1, atribuída a '
               'materiais aptos para uso no exterior, com exposição a UV e a água.'),
         ('h', 'O que ver além do UV'),
         ('p', 'No exterior conta também a entrada de água e de poeira. A proteção depende do conector: os tubos de poliamida '
               'aceitam o anel de vedação ORJ e os tubos metálicos e plásticos ligam-se com conectores JUDODIX ou UNIDIX.')],
        ['tubos-poliamida-e-polipropileno', 'tubos-metalicos', 'tubos-plasticos', 'conectores-para-tubo'], 'Produtos deste guia',
        ('Vai instalar no exterior?', 'Diga-nos onde fica a instalação e o diâmetro do tubo. Indicamos a gama e enviamos a proposta.'),
        'Tubos para exterior e resistência a raios UV | Boflex',
        'O que significa a resistência a UV num tubo de proteção de cabos e que gamas aguentam o exterior: PPT, ONDAPLAST '
        'HF-UV, HELITROPIC e poliamida negra.')


# ---------------------------------------------------------------- Contactos
FORM_ID = '170ffaf9-cbc7-45a6-9cb1-db3d851220db'   # Wix Forms: "Pedido de orçamento"


def pg_contactos():
    P = Page(MEDIA)
    cs = [('Propostas e orçamentos', 'comercial@boflex.pt', None),
          ('Comercial Norte', 'gilmendes@boflex.pt', '(+351) 937 453 239'),
          ('Comercial Sul, Ilhas e PALOP', 'brunoferreira@boflex.pt', '(+351) 911 703 615'),
          ('Logística', 'logistica@boflex.pt', '(+351) 937 453 239'),
          ('Marketing', 'marketing@boflex.pt', '(+351) 968 530 366'),
          ('Contabilidade', 'contabilidade@boflex.pt', '(+351) 916 009 146')]
    rows = []
    for i, (d, e, t) in enumerate(cs, 1):
        vals = [text('cd%d-e' % i, '<p>%s</p>' % a('mailto:' + e, e), 'p1', color=INK, fz=(20, 18, 1.3, 500),
                     w='max-content', wm='max-content')]
        if t:
            tel = 'tel:' + t.replace(' ', '').replace('(', '').replace(')', '')
            vals.append(text('cd%d-t' % i, '<p>%s</p>' % a(tel, t), 'p1', color=INK, fz=(20, 18, 1.3, 400),
                             w='max-content', wm='max-content'))
        rows.append(ruled('cd%d' % i, [
            text('cd%d-l' % i, '<p>%s</p>' % d, 'p3'),
            box('cd%d-v' % i, vals, cols=['max-content'] * len(vals), colsm=['max-content'], cgap=28, gap=0, gapm=4,
                w='max-content', wm='max-content'),
        ], last=(i == len(cs)), gap=6, gapm=4, pad=(18, 0, 18, 0), padm=(16, 0, 16, 0)))
    diretos = El('Section', 'sec-cd', children=[
        box('cd-txt', [
            text('cd-h2', '<h2>Contactos diretos</h2>', 'h4', fz=(30, 24, 1.2, 500)),
            box('cd-list', rows, gap=0, gapm=0),
            text('cd-note', '<p>Os números indicados são de rede móvel. Chamada para rede móvel nacional.</p>', 'p3',
                 fz=(14, 13, 1.45, 400)),
        ], gap=22, gapm=18),
        box('cd-form', [
            text('cf-h2', '<h2>Pedir orçamento ou informação</h2>', 'h4', fz=(30, 24, 1.2, 500)),
            text('cf-p', '<p>Respondemos por email com a proposta e o prazo de entrega.</p>', 'p2'),
            raw('cf-form', '<FormApp id="cf-form" className="cf-form" formId="%s" />' % FORM_ID,
                ["import { Form as FormApp } from '@origami-wrappers/FormsFormApp/form'"], w='100%', wm='100%',
                style='.cf-form {\n    padding-top: 0px;\n    padding-bottom: 0px;\n    padding-inline-start: 0px;\n    padding-inline-end: 0px;\n    background: transparent;\n}\n.cf-form .form.forms-platform-form {\n    padding-top: 0px;\n    padding-bottom: 0px;\n    padding-inline-start: 0px;\n    padding-inline-end: 0px;\n    background: transparent;\n}\n.cf-form .form.forms-platform-form .form-field-text-input {\n    background: var(--wst-base-1-color);\n    border-top: 1px solid #8A9299;\n    border-bottom: 1px solid #8A9299;\n    border-left: 1px solid #8A9299;\n    border-right: 1px solid #8A9299;\n    border-radius: 2px;\n}\n.cf-form .form.forms-platform-form .form-field-phone {\n    background: var(--wst-base-1-color);\n    border-top: 1px solid #8A9299;\n    border-bottom: 1px solid #8A9299;\n    border-left: 1px solid #8A9299;\n    border-right: 1px solid #8A9299;\n    border-radius: 2px;\n}\n.cf-form .form.forms-platform-form .form-field-checkbox-indicator {\n    background: var(--wst-base-1-color);\n    border-top: 1px solid #8A9299;\n    border-bottom: 1px solid #8A9299;\n    border-left: 1px solid #8A9299;\n    border-right: 1px solid #8A9299;\n}'),
        ], gap=18, gapm=14, pad=(40, 40, 40, 40), padm=(24, 20, 24, 20), bg=PAPER),
    ], cols=[FR, 'minmax(0px, 1.15fr)'], colsm=[FR], cgap=80, gap=0, gapm=40, pad=(88, SIDE, 112, SIDE), padm=(48, SIDEM, 72, SIDEM))

    onde = El('Section', 'sec-loc', bg=DARKER, bgimg='contacto-bg', bgfocal=(80, 60), bgopm=0.3, children=[
        box('loc-txt', [
            text('loc-h2', '<h2>Onde estamos</h2>', 'h2', color=WHITE),
            text('loc-ad', '<p>Rua das Mimosas, Armazém 8A<br>4510-329 São Pedro da Cova<br>Gondomar</p>', 'p1', color=WHITE,
                 fz=(22, 19, 1.45, 400)),
            text('loc-p', '<p>Marque a visita antes de vir, para termos alguém da equipa comercial à sua espera.</p>', 'p1',
                 color=SOFT, fz=(18, 17, 1.55, 400)),
            btn('loc-b', 'Abrir no Google Maps', 'ondark', link=MAPS, w='max-content'),
        ], gap=24, gapm=18, w=520, wm='100%'),
    ], pad=(96, SIDE, 96, SIDE), padm=(64, SIDEM, 72, SIDEM))

    write_page(P, [
        plainhead('Contactos', 'Peça um orçamento, tire uma dúvida técnica ou marque uma visita às nossas instalações.',
                  [HOME_T, ('Contactos', None)]),
        diretos, onde,
    ], slug='contactos', page_id='cont1', title='Contactos',
        seo_title='Contactos | Boflex, Gondomar',
        seo_desc='Contactos da Boflex por departamento, pedido de orçamento e morada do armazém em São Pedro da Cova, Gondomar.')


# ---------------------------------------------------------------- Legais
def legal(slug, page_id, title, line, blocks, seo_title, seo_desc):
    P = Page(MEDIA)
    body = []
    for n, (kind, t) in enumerate(blocks, 1):
        if kind == 'h':
            body.append(text('lg-b%d' % n, '<h2>%s</h2>' % t, 'h6', fz=(22, 20, 1.3, 500), mt=18, mtm=12))
        else:
            body.append(text('lg-b%d' % n, '<p>%s</p>' % t, 'p2', color='#2B3136', fz=(17, 16, 1.7, 400)))
    write_page(P, [
        plainhead(title, line, [HOME_T, (title, None)], h1m=34),
        El('Section', 'sec-lg', children=[box('lg-body', body, gap=14, gapm=12, w=760, wm='100%')],
           pad=(72, SIDE, 112, SIDE), padm=(40, SIDEM, 72, SIDEM)),
    ], slug=slug, page_id=page_id, title=title, seo_title=seo_title, seo_desc=seo_desc)


B = 'BOFLEX - Componentes Elétricos Unip. Lda'


def pg_privacidade():
    legal('politica-privacidade', 'priv1', 'Política de privacidade', 'Termos de utilização do site e tratamento dos seus dados.', [
        ('h', '1. Termos'),
        ('p', 'Ao aceder ao site da %s (www.boflex.pt), concorda em cumprir estes termos de serviço, todas as leis e '
              'regulamentos aplicáveis e concorda que é responsável pelo cumprimento de todas as leis locais aplicáveis. Se '
              'não concordar com algum destes termos, está proibido de usar ou aceder a este website. Os materiais contidos '
              'neste website são protegidos pelas leis de direitos de autor e marcas comerciais aplicáveis.' % B),
        ('h', '2. Uso de licença'),
        ('p', 'É concedida permissão para fazer download das cópias dos materiais gráficos fornecidos nas páginas do website '
              'da %s, apenas para uso pessoal. Esta é a concessão de uma licença, não uma transferência de título e, sob '
              'esta licença, o utilizador não pode:<br>a) modificar ou copiar total ou parcialmente os materiais;<br>'
              'b) usar os materiais para qualquer finalidade comercial ou para exibição pública (comercial ou não comercial);<br>'
              'c) remover quaisquer direitos de autor ou outras notações de propriedade dos materiais;<br>'
              'd) transferir os materiais para pessoas externas.' % B),
        ('p', 'Esta licença será automaticamente rescindida se se violarem algumas destas restrições. A rescisão pode ser '
              'exercida em qualquer momento por parte da %s.' % B),
        ('h', '3. Isenção de responsabilidade'),
        ('p', 'Os materiais presentes na página da %s estão atuais até à data de publicação do website. A %s não oferece '
              'garantias, expressas ou implícitas, e, por este meio, isenta e nega todas as outras garantias, incluindo, sem '
              'limitação, garantias implícitas ou condições de comercialização, adequação a um fim específico ou a não '
              'violação de propriedade intelectual ou outra qualquer violação de direitos.' % (B, B)),
        ('p', 'Além disso, a %s não garante ou faz qualquer representação relativa à precisão, aos resultados prováveis ou à '
              'confiabilidade do uso dos materiais do seu website ou de outra forma relacionada a estes materiais ou em '
              'websites vinculados a esta página.' % B),
        ('h', '4. Limitações'),
        ('p', 'Em nenhum caso, a %s ou os seus fornecedores serão responsáveis por quaisquer danos (incluindo, sem limitação, '
              'danos por perda de dados ou lucro ou devido a interrupção dos negócios) decorrentes do uso ou da incapacidade '
              'de usar os materiais da %s, mesmo que a empresa ou um seu representante autorizado tenha sido notificado '
              'oralmente ou por escrito da possibilidade de tais danos.' % (B, B)),
        ('h', '5. Precisão dos materiais'),
        ('p', 'Os materiais exibidos no website da %s podem incluir erros tipográficos ou fotográficos. Todas as imagens '
              'presentes no website são meramente ilustrativas e não representam na totalidade os produtos físicos '
              'fornecidos. Para informações detalhadas sobre os produtos, recomenda-se a consulta das fichas técnicas dos '
              'mesmos, que podem ser solicitadas através do email de apoio técnico: %s' % (B, a('mailto:comercial@boflex.pt', 'comercial@boflex.pt'))),
        ('p', 'Toda a informação contida no website da empresa está correta até à data de publicação do mesmo. A %s pode '
              'fazer alterações aos materiais contidos no seu website a qualquer momento, sem aviso prévio.' % B),
        ('h', '6. Links'),
        ('p', 'A %s não analisou todos os websites vinculados ao seu website e não é responsável pelo conteúdo de nenhum '
              'website terceiro. O uso de qualquer website vinculado é por conta e risco do utilizador.' % B),
        ('h', '7. Modificações'),
        ('p', 'A %s pode alterar estes termos de serviço do site a qualquer momento, sem aviso prévio. Ao usar este website, '
              'concorda em ficar vinculado à versão atual destes termos de serviço.' % B),
        ('h', '8. Leis aplicáveis'),
        ('p', 'De acordo com o Decreto-Lei n.º 59/2021, publicado em Diário da República a 14 de julho de 2021, todas as '
              'linhas telefónicas disponibilizadas pela %s têm o custo de uma chamada para a rede móvel nacional, variável '
              'de acordo com o tarifário.' % B),
        ('p', 'A Política de Privacidade rege-se pelo disposto no RGPD e pela legislação aplicável em Portugal. Em caso de '
              'dúvidas, entre em contacto connosco através do email %s ou da morada Rua das Mimosas, Armazém 8A, 4510-329 São '
              'Pedro da Cova, Gondomar (Portugal).' % a('mailto:marketing@boflex.pt', 'marketing@boflex.pt')),
        ('p', 'Ver também: %s' % a('/politica-de-cookies', 'Política de cookies')),
    ], 'Política de privacidade | Boflex', 'Termos de utilização do site da Boflex e política de privacidade ao abrigo do RGPD.')


def pg_cookies():
    legal('politica-de-cookies', 'cook1', 'Política de cookies', 'Como este site usa cookies e como os pode desativar.', [
        ('h', 'Aviso de cookies'),
        ('p', 'A sua privacidade é importante para nós. É política da %s respeitar a sua privacidade em relação a qualquer '
              'informação sua que possamos recolher no site da BOFLEX.' % B),
        ('p', 'Quando armazenamos dados, protegemo-los dentro de meios comercialmente aceitáveis para evitar perdas e '
              'roubos, bem como o acesso, divulgação, cópia, uso ou modificação não autorizados. Apenas retemos as '
              'informações recolhidas pelo tempo necessário para fornecer o serviço solicitado.'),
        ('p', 'Não partilhamos informações de identificação pessoal publicamente ou com terceiros, exceto quando exigido pela lei.'),
        ('p', 'O uso continuado do nosso website será considerado como a aceitação das nossas práticas em torno de '
              'privacidade e informações pessoais.'),
        ('p', 'Informamos também que, periodicamente, podemos testar novos recursos ou fazer alterações subtis na maneira '
              'como o website se apresenta.'),
        ('p', 'O nosso site pode ter links para sites externos que não são operados por nós. Esteja ciente de que não temos '
              'controlo sobre o conteúdo e práticas desses sites e não podemos aceitar responsabilidade pelas suas respetivas '
              'políticas de privacidade.'),
        ('h', 'O que são cookies?'),
        ('p', 'Este website usa cookies, que são pequenos ficheiros guardados no seu computador, para melhorar a sua '
              'experiência. Esta página descreve que informações se recolhem, como as usamos e por que é que às vezes '
              'precisamos de armazenar estes cookies. Também explicamos como impedir que esses cookies sejam armazenados. '
              'Informamos, contudo, que certos elementos da funcionalidade do website podem ficar limitados.'),
        ('h', 'Como usamos os cookies?'),
        ('p', 'Utilizamos cookies por vários motivos. Na maioria dos casos, não existem opções padrão do setor para '
              'desativar os cookies sem desativar completamente a funcionalidade e os recursos que eles adicionam a este '
              'site. É recomendável que deixe todos os cookies ativos se não tiver a certeza de que precisa ou não deles, '
              'caso sejam usados para fornecer o serviço que utiliza.'),
        ('h', 'Desativar cookies'),
        ('p', 'Pode impedir a configuração de cookies ajustando as definições do seu navegador (consulte a ajuda do '
              'navegador para saber mais). Esteja ciente de que a desativação de cookies afetará a funcionalidade deste e '
              'de muitos outros websites que visita. A desativação de cookies geralmente resulta na desativação de '
              'determinadas funcionalidades e recursos do website.'),
        ('h', 'Cookies de preferências do site'),
        ('p', 'Para proporcionar uma boa experiência neste website, fornecemos a funcionalidade de definir as suas '
              'preferências durante a utilização do website. Assim, precisamos de definir cookies para que estas '
              'informações possam ser guardadas sempre que interagir com uma página.'),
        ('h', 'Compromisso do utilizador'),
        ('p', 'O utilizador compromete-se a fazer uso adequado dos conteúdos e da informação que a %s oferece no seu '
              'website e, com caráter enunciativo mas não limitativo:<br>a) a não se envolver em atividades que sejam '
              'ilegais ou contrárias à boa fé e à ordem pública;<br>b) a não difundir propaganda ou conteúdo de natureza '
              'racista, xenófoba, homofóbica, qualquer tipo de pornografia ilegal, de apologia do terrorismo ou contra os '
              'direitos humanos ou contra a Constituição da República Portuguesa;<br>c) a não causar danos aos sistemas '
              'físicos e lógicos (hardware e software) da empresa, dos seus fornecedores ou parceiros, nem introduzir ou '
              'disseminar vírus informáticos ou quaisquer outros tipos de informação danosa nos sistemas.' % B),
        ('h', 'Mais informações'),
        ('p', 'Para mais informações ou esclarecimentos, pode entrar em contacto connosco através do email %s' %
              a('mailto:marketing@boflex.pt', 'marketing@boflex.pt')),
        ('p', 'Para outro tipo de informações, consulte o seguinte endereço sobre cookies e políticas de privacidade: %s' %
              a('https://www.allaboutcookies.org/', 'www.allaboutcookies.org')),
        ('p', 'Ver também: %s' % a('/politica-privacidade', 'Política de privacidade')),
    ], 'Política de cookies | Boflex', 'Como o site da Boflex usa cookies e como os pode desativar no seu navegador.')


if __name__ == '__main__':
    for slug, fn in (('guias-tecnicos', pg_guias), ('acabamentos-caminhos-de-cabos', pg_guia_acabamentos),
                     ('tipos-de-caminho-de-cabos', pg_guia_tipos), ('tubos-para-exterior-uv', pg_guia_uv),
                     ('contactos', pg_contactos), ('politica-privacidade', pg_privacidade), ('politica-de-cookies', pg_cookies)):
        if want(slug):
            fn()

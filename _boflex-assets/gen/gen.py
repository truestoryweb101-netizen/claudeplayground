#!/usr/bin/env python3
"""Northflow page generator for Wix Studio Two (origami) pages, Boflex build.
Builds structure.jsx, layout.css, style.css from a Python spec.
Desktop canvas 1440, mobile 390. Grid-only layouts."""
import json, math, re

DW, MW = 1440, 390
MQ = '--variants-mqxfr2bo1'
FONT = 'barlow-v2'

IMPORTS = {
    'WRichText': "import { WRichText } from '@origami-wrappers/wixEditorElements/wrichtext'",
    'Button': "import { Button } from '@origami-wrappers/wixEditorElements/button'",
    'Image': "import { Image } from '@origami-wrappers/wixEditorElements/image'",
    'BoxContainer': "import { BoxContainer } from '@origami-wrappers/wixEditorElements/boxcontainer'",
    'SvgImage': "import { SvgImage } from '@origami-wrappers/wixEditorElements/svgimage'",
}

# vector media ids (filled after the first wix origami upload-media run); a value that starts with http is still a URL
ICONS = {
    'arrow': '3b1b2f_680adc20525c4bcf899c34449bdebfad.svg',
}

INK = 'var(--wst-base-2-color)'
WHITE = 'var(--wst-base-1-color)'
PAPER = 'var(--wst-shade-1-color)'
LINE = 'var(--wst-shade-2-color)'
MUTED = 'var(--wst-shade-3-color)'
ORANGE = 'var(--wst-accent-1-color)'
DARKER = 'var(--wst-accent-2-color)'
ONDARK = 'var(--wst-accent-3-color)'
SOFT = 'var(--wst-accent-4-color)'
FR = 'minmax(0px, 1fr)'


def F(size, lh, weight=400):
    """Font shorthand: size px on the canvas, line-height as a ratio, weight."""
    return 'normal normal %d --spx(%g)/%gem %s' % (weight, size, lh, FONT)


def spx(v):
    if isinstance(v, str):
        return v
    return '--spx(%s)' % (int(v) if float(v).is_integer() else v)


def svg_expr(name):
    sid = ICONS[name]
    if sid.startswith('http'):
        return "svg('%s', '%s')" % (sid, sid)
    return "svg(media.getShapeUrl('wix:image://v1/%s').url, '%s')" % (sid, sid)


class El:
    def __init__(self, kind, id, **kw):
        self.kind, self.id, self.kw = kind, id, kw
        self.children = kw.get('children', [])
        self.place = {}


def link_json(link, el_id='x'):
    did = 'dataItem-%s-lnk' % el_id
    if link.startswith('mailto:'):
        return {'type': 'EmailLink', 'id': did, 'recipient': link[7:]}
    if link.startswith('tel:'):
        return {'type': 'PhoneLink', 'id': did, 'phoneNumber': link[4:]}
    if link.startswith('http'):
        return {'type': 'ExternalLink', 'id': did, 'url': link, 'target': '_blank'}
    return {'target': '_self', 'href': link}


def text(id, html, slot='p2', **kw):
    return El('WRichText', id, html=html, slot=slot, **kw)


def btn(id, label, variant='primary', **kw):
    return El('Button', id, label=label, variant=variant, **kw)


def img(id, media, alt='', **kw):
    return El('Image', id, media=media, alt=alt, **kw)


def icon(id, name='arrow', color=ORANGE, **kw):
    w, h = kw.pop('w', 34), kw.pop('h', 12)
    return El('SvgImage', id, icon=name, color=color, w=w, h=h, wm=kw.pop('wm', w), hm=kw.pop('hm', h), **kw)


def raw(id, jsx, imports=(), **kw):
    """An element written as JSX by hand (SiteLogo, Menu); the generator only places it."""
    return El('Raw', id, jsx=jsx, imports=imports, **kw)


def box(id, children, **kw):
    return El('BoxContainer', id, children=children, **kw)


def cx(key, ph=None):
    """A field of the dynamic page's current CMS item, as a binding. ph: placeholder, already a JS literal."""
    return "ctx('currentItem.fields.%s.value', { from: useCmsContext%s })" % (key, '' if ph is None else ', placeholder: ' + ph)


SLOT = {
    'h1': 'heading-1', 'h2': 'heading-2', 'h3': 'heading-3', 'h4': 'heading-4',
    'h5': 'heading-5', 'h6': 'heading-6', 'p1': 'paragraph-1', 'p2': 'paragraph-2', 'p3': 'paragraph-3',
}

# button variants: theme slot, label color, icon fill, border color, hover (background, border, label, icon)
VARIANT = {
    'primary': ('primary', None, INK, None, ('var(--button-primary-hover-background-color)', 'var(--button-primary-hover-background-color)', INK, INK)),
    'secondary': ('secondary', None, INK, None, (INK, INK, WHITE, WHITE)),
    'ondark': ('secondary', WHITE, WHITE, 'rgba(255, 255, 255, 0.55)', (ORANGE, ORANGE, INK, INK)),
    'header': ('secondary', WHITE, None, ORANGE, (ORANGE, ORANGE, INK, INK)),
    'link': ('tertiary', None, ORANGE, None, (None, None, ORANGE, ORANGE)),
    'linkdark': ('tertiary', WHITE, ORANGE, None, (None, None, ORANGE, ORANGE)),
}


class Page:
    def __init__(self, media):
        self.media = media  # key -> (uri, w, h)
        self.L, self.LM, self.S, self.SM = [], [], [], []
        self.used = set()
        self.rows = 0
        self.uses_svg = False
        self.raw_imports = []
        self.bound = False      # True once an element binds to CMS data
        self.I = []             # entrances, written to servicesConfigs/interactions.ts
        self.tag = 'pg'         # page name, keeps effect ids unique across the site
        self.motion = True      # False: a page with no entrances
        self.provider = None    # (wrapper folder, component name) of the page's CMS provider

    # ---------- motion
    def enter(self, cid, typ='FadeIn', params=None, dur=800, delay=0, thr=0.15):
        """One entrance per component, played once when it scrolls into view."""
        fx = {'key': cid, 'selector': '.' + cid, 'effectId': 'effects-%s-%s-in' % (self.tag, cid), 'fill': 'backwards',
              'delay': delay, 'duration': dur, 'namedEffect': dict({'type': typ}, **(params or {}))}
        self.I.append({'trigger': 'viewEnter', 'key': cid, 'selector': '.' + cid, 'params': {'threshold': thr}, 'effects': [fx]})

    def walk(self, el):
        yield el
        for c in el.children:
            yield from self.walk(c)

    def auto_motion(self, sec):
        """Quiet fades only, played once: the section's first heading, then either its one or two photos
        or its row of cards (a short stagger across the columns). An explicit enter= on an element wins.
        Never a large wrapper: an element taller than the screen may never reach its threshold and would stay hidden."""
        if not self.motion or sec.kw.get('still'):
            return
        els = list(self.walk(sec))
        done = set()

        def add(el, **k):
            if el.id in done or el.kw.get('enter') is False:
                return
            done.add(el.id)
            self.enter(el.id, **k)

        explicit = [e for e in els if isinstance(e.kw.get('enter'), dict)]
        for e in explicit:
            add(e, **e.kw['enter'])
        head = next((e for e in els if e.kind == 'WRichText' and re.match(r'\s*<h([12])\b[^>]*>.*</h\1>\s*$', str(e.kw.get('html', '')), re.S)), None)
        imgs = [e for e in els if e.kind == 'Image' and not str(e.kw.get('media', '')).startswith('strip')]
        group = None
        if not explicit and not 1 <= len(imgs) <= 2:
            for e in els:
                if e.kw.get('enter') is False or len(e.children) < 3:
                    continue
                if all(c.kind == 'BoxContainer' and 2 <= sum(1 for _ in self.walk(c)) <= 20 for c in e.children):
                    group = e
                    break
        inside = set()
        if group is not None:
            for c in group.children:
                inside.update(x.id for x in self.walk(c))
        if head is not None and head.id not in inside:
            add(head, dur=700)
        if explicit:
            return
        if group is None:
            for i, e in enumerate(imgs[:2] if 1 <= len(imgs) <= 2 else []):
                add(e, dur=1000, delay=100 + 150 * i)
            return
        ncols = max(1, len(group.kw.get('cols') or [1]))
        for i, c in enumerate(group.children):
            add(c, dur=600, delay=70 * (i % ncols))

    def interactions_ts(self):
        def lit(v, ind):
            pad = ' ' * ind
            if isinstance(v, dict):
                rows = ['%s    %s: %s' % (pad, k if re.match(r'^[A-Za-z_]\w*$', k) else "'%s'" % k, lit(x, ind + 4)) for k, x in v.items()]
                return '{\n' + ',\n'.join(rows) + '\n' + pad + '}' if rows else '{}'
            if isinstance(v, list):
                rows = ['%s    %s' % (pad, lit(x, ind + 4)) for x in v]
                return '[\n' + ',\n'.join(rows) + '\n' + pad + ']' if rows else '[]'
            if isinstance(v, bool):
                return 'true' if v else 'false'
            if isinstance(v, (int, float)):
                return repr(v)
            return "'%s'" % str(v).replace("'", "\\'")
        return ("import type {IInteractionsServiceConfig} from '@wix/site-service-interactions'\n\n"
                'export const interactions: IInteractionsServiceConfig = ' + lit({'effects': {}, 'interactions': self.I}, 0) + '\n')

    # ---------- css helpers
    def rule(self, buf, sel, decls, target=None, overflow=None):
        lines = ['.%s {' % sel]
        for k, v in decls:
            lines.append('    %s: %s;' % (k, v))
        if target:
            lines.append('    @origami-target internal-container-content-wrapper {')
            for k, v in target:
                lines.append('        %s: %s;' % (k, v))
            lines.append('    }')
        if overflow:
            lines.append('    @origami-target internal-container-overflow-wrapper {')
            for k, v in overflow:
                lines.append('        %s: %s;' % (k, v))
            lines.append('    }')
        lines.append('}')
        buf.append('\n'.join(lines))

    def item_decls(self, el, bp):
        p = el.place[bp]
        kw = el.kw
        ref = DW if bp == 'd' else MW
        sfx = '' if bp == 'd' else 'm'
        w = kw.get('w', '100%')
        if bp == 'm':
            w = kw['wm'] if 'wm' in kw else ('100%' if isinstance(w, (int, float)) else w)
        d = [('--spx-ref-width', str(ref)), ('--spx-resolver-type', 'scale'),
             ('grid-row', '%d / %d' % (p[0], p[0] + 1)), ('grid-column', '%d / %d' % (p[1], p[1] + p[2])),
             ('width', spx(w))]
        h = kw['hm'] if (bp == 'm' and 'hm' in kw) else kw.get('h')
        d.append(('height', spx(h) if h is not None else 'auto'))
        mh = kw.get('minhm', kw.get('minh')) if bp == 'm' else kw.get('minh')
        d += [('min-width', kw.get('minw', '0px')), ('min-height', spx(mh) if mh is not None else '0px'),
              ('align-self', kw.get('al' + sfx, kw.get('al', 'start'))),
              ('justify-self', kw.get('js' + sfx, kw.get('js', 'start'))),
              ('position', 'relative')]
        d += kw.get('xcss' + sfx, [])
        if bp == 'm' and kw.get('hidem'):
            d = [(k, '1 / 2') if k in ('grid-row', 'grid-column') else (k, v) for k, v in d]
            d = [(k, '0px') if k in ('width', 'height', 'min-height') else (k, v) for k, v in d]
            d.append(('visibility', 'hidden'))
        for side in ('top', 'right', 'bottom', 'left'):
            key = 'm' + side[0] + sfx
            v = kw.get(key, kw.get('m' + side[0]) if bp == 'd' else None)
            if v is not None and not (bp == 'm' and kw.get('hidem')):
                d.append(('margin-' + side, spx(v)))
        return d

    def grid_target(self, kw, bp, n):
        sfx = '' if bp == 'd' else 'm'
        cols = kw.get('cols' + sfx, kw.get('cols', [FR]) if bp == 'd' else [FR])
        rows = kw.get('rows' + sfx)
        nrows = kw.get('_rows' + bp, math.ceil(n / len(cols)) if n else 1)
        if rows is None:
            rows = ['auto'] * nrows
        pad = kw.get('pad' + sfx, kw.get('pad', (0, 0, 0, 0)) if bp == 'd' else None)
        if pad is None:
            pad = kw.get('pad', (0, 0, 0, 0))
            pad = tuple(round(x * 0.64) if i in (0, 2) else min(x, 20) for i, x in enumerate(pad))
        gap = kw.get('gap' + sfx, kw.get('gap', 0) if bp == 'd' else None)
        if gap is None:
            gap = min(kw.get('gap', 0), 28)
        if bp == 'd':
            cgap = kw.get('cgap', gap)
        else:
            cgap = kw.get('cgapm', min(kw['cgap'], 24) if 'cgap' in kw else gap)
        t = [('display', 'grid'), ('grid-template-columns', ' '.join(cols)),
             ('grid-template-rows', ' '.join(rows)),
             ('row-gap', spx(gap)), ('column-gap', spx(cgap)),
             ('padding-top', spx(pad[0])), ('padding-right', spx(pad[1])),
             ('padding-bottom', spx(pad[2])), ('padding-left', spx(pad[3]))]
        return t, len(cols)

    def place_children(self, el, bp, ncols):
        sfx = '' if bp == 'd' else 'm'
        order = el.kw.get('order' + sfx)
        kids = el.children
        seq = list(range(len(kids))) if not order else order
        slot = 0
        for idx in seq:
            k = kids[idx]
            if bp == 'm' and k.kw.get('hidem'):
                k.place[bp] = (1, 1, 1)
                continue
            if k.kw.get('span') and ncols > 1:
                if slot % ncols:
                    slot += ncols - slot % ncols
                k.place[bp] = (slot // ncols + 1, 1, ncols)
                slot += ncols
            else:
                k.place[bp] = (slot // ncols + 1, slot % ncols + 1, 1)
                slot += 1
        el.kw['_rows' + bp] = max(1, math.ceil(slot / ncols))

    def bg(self, id, kw):
        for buf, ref in ((self.L, DW), (self.LM, MW)):
            self.rule(buf, id, [('--spx-ref-width', str(ref)), ('--spx-resolver-type', 'scale'),
                                ('width', 'auto'), ('height', 'auto'),
                                ('align-self', 'stretch'), ('justify-self', 'stretch'),
                                ('grid-row', '1 / -1'), ('grid-column', '1 / -1'), ('position', 'relative')])
        decl = [('--backgroundColor', kw.get('bg') or 'transparent'), ('--backgroundImage', 'none'),
                ('--backgroundColorOpacity', str(kw.get('bgo', 1)))]
        if not kw.get('bgimg'):
            self.rule(self.S, id, decl)
            return '<Background id="%s" className="%s" />' % (id, id)
        decl.append(('--backgroundMediaOpacity', str(kw.get('bgop', 1))))
        self.rule(self.S, id, decl)
        if 'bgopm' in kw:
            self.rule(self.SM, id, [('--backgroundMediaOpacity', str(kw['bgopm']))])
        uri, w, h = self.media[kw['bgimg']]
        fx, fy = kw.get('bgfocal', (50, 50))
        data = {'name': kw['bgimg'] + '.' + uri.rsplit('.', 1)[1], 'uri': uri, 'width': w, 'height': h, 'alt': '',
                'type': 'Builder.Image'}
        return '<Background id="%s" className="%s" fittingType="fill" focalPoint={{ x: %d, y: %d }} image={%s} />' % (
            id, id, fx, fy, json.dumps(data, ensure_ascii=False))

    def box_style(self, icid, bd, rad):
        """Per-side lines and radius on an InternalContainer. bd: {'t': (px, color), 'b': ..., 'l': ..., 'r': ...}."""
        decl = []
        for key, side in (('t', 'Top'), ('b', 'Bottom'), ('l', 'InlineStart'), ('r', 'InlineEnd')):
            w, c = (bd or {}).get(key, (0, 'transparent'))
            decl += [('--border%sWidth' % side, '%dpx' % w), ('--border%sStyle' % side, 'solid'), ('--border%sColor' % side, c)]
        r = '%dpx' % (rad or 0)
        decl += [('--borderStartStartRadius', r), ('--borderStartEndRadius', r),
                 ('--borderEndStartRadius', r), ('--borderEndEndRadius', r), ('--boxShadow', 'none')]
        self.rule(self.S, icid, decl)

    def cls(self, el):
        """className attribute; hidewhen=<boolean CMS field> collapses the element when that field is true."""
        hw = el.kw.get('hidewhen')
        if not hw:
            return 'className="%s"' % el.id
        self.bound = True
        return "className={['%s', { 'wix-visibility-collapsed': %s }]}" % (el.id, cx(hw))

    def emit(self, el, ind):
        out = self.emit1(el, ind)
        if el.kind != 'Raw':
            if el.kw.get('style'):
                self.S.append(el.kw['style'])
            if el.kw.get('stylem'):
                self.SM.append(el.kw['stylem'])
        return out

    # ---------- element emit
    def emit1(self, el, ind):
        pad = ' ' * ind
        k = el.kind
        self.used.add(k)
        kw = el.kw
        for bp, buf in (('d', self.L), ('m', self.LM)):
            self.rule(buf, el.id, self.item_decls(el, bp))
        if k == 'WRichText':
            slot = SLOT[kw['slot']]
            fz = kw.get('fz')  # (desktop px, mobile px, line-height ratio, weight): a one-off size on both canvases
            decl = [('font', F(fz[0], fz[2], fz[3]) if fz else 'var(--wst-%s-font)' % slot),
                    ('color', kw.get('color', 'var(--wst-%s-color)' % slot)),
                    ('letter-spacing', kw.get('ls', 'var(--wst-%s-letter-spacing)' % slot)),
                    ('text-decoration', 'var(--wst-%s-text-decoration)' % slot),
                    ('text-transform', kw.get('tt', 'var(--wst-%s-text-transform)' % slot))]
            if kw.get('ta'):
                decl.append(('text-align', kw['ta']))
            self.rule(self.S, el.id, decl)
            declm = []
            if fz:
                declm.append(('font', F(fz[1], fz[2], fz[3])))
            if kw.get('tam'):
                declm.append(('text-align', kw['tam']))
            if declm:
                self.rule(self.SM, el.id, declm)
            rt = {'html': kw['html'], 'id': 'dataItem-' + el.id, 'type': 'Builder.RichText'}
            val = json.dumps(rt, ensure_ascii=False)
            if kw.get('bind'):   # (CMS field, html tag): the field's text in that tag; the html above is the placeholder
                self.bound = True
                val = "fn(textToRichText, %s, textEnum('%s'), { placeholder: %s })" % (cx(kw['bind'][0]), kw['bind'][1], val)
            return '%s<WRichText id="%s" %s richText={%s} />' % (pad, el.id, self.cls(el), val)
        if k == 'Button':
            s, lc, fill, bc, hov = VARIANT[kw['variant']]
            v = 'var(--wst-button-%s-' % s
            own = [('background', v + 'background-color)')]
            for side, t in (('top', 'top'), ('bottom', 'bottom'), ('inline-start', 'left'), ('inline-end', 'right')):
                own.append(('border-' + side, '%sborder-%s-width) %sborder-%s-style) %s' % (
                    v, t, v, t, bc or (v + 'border-%s-color)' % t))))
            own += [('border-start-start-radius', v + 'border-top-left-radius)'),
                    ('border-start-end-radius', v + 'border-bottom-left-radius)'),
                    ('border-end-start-radius', v + 'border-bottom-right-radius)'),
                    ('border-end-end-radius', v + 'border-top-right-radius)'),
                    ('box-shadow', v + 'box-shadow)'),
                    ('column-gap', v + 'column-gap)'), ('row-gap', v + 'row-gap)'),
                    ('padding-top', v + 'padding-top)'), ('padding-bottom', v + 'padding-bottom)'),
                    ('padding-inline-start', v + 'padding-left)'), ('padding-inline-end', v + 'padding-right)'),
                    ('--content-horizontal-alignment', v + 'justify-content)'), ('--icon-position', 'row-reverse')]
            ov = dict(kw.get('xs', []))
            assert all(a in dict(own) for a in ov), ov
            body = ''.join('    %s: %s;\n' % (a, (ov[a] if isinstance(ov[a], str) else spx(ov[a])) if a in ov else b) for a, b in own)
            self.S.append('.%s {\n    --preset: baseButton;\n%s}' % (el.id, body))
            hb, hbc, hl, hi = hov
            if hb:
                hbody = '    background: %s;\n' % hb
                for side, t in (('top', 'top'), ('bottom', 'bottom'), ('inline-start', 'left'), ('inline-end', 'right')):
                    hbody += '    border-%s: %sborder-%s-width) %sborder-%s-style) %s;\n' % (side, v, t, v, t, hbc)
                self.S.append('.%s:hover {\n%s}' % (el.id, hbody))
            self.S.append('.%s .label {\n    text-decoration-line: %stext-decoration);\n    background-color: %stext-highlight);\n'
                          '    text-transform: %stext-transform);\n    color: %s;\n    font: %sfont);\n'
                          '    letter-spacing: %sletter-spacing);\n    --text-shadow: %stext-shadow);\n}' % (
                              el.id, v, v, v, lc or (v + 'color)'), v, v, v))
            self.S.append('.%s:hover .label {\n    text-decoration-line: none;\n    color: %s;\n}' % (el.id, hl))
            lka = ' link={%s}' % json.dumps(link_json(kw['link'], el.id)) if kw.get('link') else ''
            lab = json.dumps(kw['label'], ensure_ascii=False)
            if kw.get('bindlabel'):
                self.bound = True
                lab = cx(kw['bindlabel'], lab)
            if kw.get('bindlink'):
                self.bound = True
                lka = ' link={%s}' % cx(kw['bindlink'], json.dumps(link_json(kw['link'], el.id)))
            if not fill or kw.get('noicon'):
                return '%s<Button id="%s" %s label={%s}%s />' % (pad, el.id, self.cls(el), lab, lka)
            self.uses_svg = True
            for buf, ref in ((self.S, DW), (self.SM, MW)):
                buf.append('.%s .animated-icon.animated-icon {\n    --spx-ref-width: %d;\n    --spx-resolver-type: scale;\n'
                           '    --fill: %s;\n    --size: --spx(%d);\n}' % (el.id, ref, fill, kw.get('isz', 34)))
            self.S.append('.%s:hover .animated-icon.animated-icon {\n    --fill: %s;\n}' % (el.id, hi))
            ep = '{ animatedIcon: { svg: %s } }' % svg_expr('arrow')
            return '%s<Button id="%s" %s label={%s}%s elementProps={%s} />' % (pad, el.id, self.cls(el), lab, lka, ep)
        if k == 'Image':
            uri, w, h = self.media[kw['media']]
            decl = []
            if kw.get('radius') is not None:
                decl.append(('--border-radius', spx(kw['radius'])))
            if kw.get('opacity') is not None:
                decl.append(('--opacity', str(kw['opacity'])))
            if decl:
                self.rule(self.S, el.id, decl)
            data = {'name': kw['media'] + '.' + uri.rsplit('.', 1)[1], 'uri': uri, 'width': w, 'height': h,
                    'alt': kw.get('alt', ''), 'type': 'Builder.Image'}
            lka = ' link={%s}' % json.dumps(link_json(kw['link'], el.id)) if kw.get('link') else ''
            dec = ' decorative={true}' if not kw.get('alt') else ''
            val = json.dumps(data, ensure_ascii=False)
            if kw.get('bind'):   # CMS image field; the media above is the placeholder
                self.bound = True
                val = cx(kw['bind'], val)
            return '%s<Image id="%s" %s displayMode={%s}%s image={%s}%s />' % (
                pad, el.id, self.cls(el), json.dumps(kw.get('mode', 'fill')), dec, val, lka)
        if k == 'SvgImage':
            self.uses_svg = True
            if kw['color']:
                self.rule(self.S, el.id, [('--fill', kw['color'])])
            return '%s<SvgImage id="%s" className="%s" decorative={true} svgId={%s} />' % (pad, el.id, el.id, svg_expr(kw['icon']))
        if k == 'Raw':
            self.raw_imports += list(kw['imports'])
            if kw.get('style'):
                self.S.append(kw['style'])
            return '\n'.join(pad + l if l else l for l in kw['jsx'].strip('\n').split('\n'))
        if k == 'BoxContainer':
            icid = el.id + '-ic'
            inner = self.container(el, icid, ind + 8)
            return '%s<BoxContainer id="%s" %s children={\n%s\n%s} />' % (pad, el.id, self.cls(el), inner, pad)
        raise ValueError(k)

    def container(self, el, icid, ind):
        """Emit an InternalContainer with grid layout for el's children."""
        pad = ' ' * ind
        kw = el.kw
        n = len(el.children)
        decl_d = [('--spx-ref-width', str(DW)), ('--spx-resolver-type', 'scale'), ('min-width', '--spx(0)')]
        decl_m = [('--spx-ref-width', str(MW)), ('--spx-resolver-type', 'scale'), ('min-width', '--spx(0)')]
        if kw.get('section'):
            decl_d += [('width', '100%'), ('min-height', '0px')]
            decl_m += [('width', '100%'), ('min-height', '0px')]
        nd = len(kw.get('cols', [1]))
        nm = len(kw.get('colsm', [1]))
        self.place_children(el, 'd', nd)
        self.place_children(el, 'm', nm)
        td, _ = self.grid_target(kw, 'd', n)
        tm, _ = self.grid_target(kw, 'm', n)
        if kw.get('section') or kw.get('cap'):
            # bleed: this section spans the whole screen (its children cap themselves with cap=True)
            mw = ('--content-max-width', '99999999999px' if kw.get('bleed') else 'var(--contentMaxWidth, 99999999999px)')
            td, tm = list(td) + [mw], list(tm) + [mw]
        # scrollx: the box scrolls sideways when a child is wider than it (a child with minw)
        ov = [('overflow-x', 'auto'), ('overflow-y', 'hidden')] if kw.get('scrollx') else None
        self.rule(self.L, icid, decl_d, td, ov)
        self.rule(self.LM, icid, decl_m, tm, ov)
        bgxml = ''
        if kw.get('bg') or kw.get('bgimg'):
            bgxml = ' backgroundLayer={[%s]}' % self.bg(icid + '-bg', kw)
        if kw.get('bd') or kw.get('rad') is not None:
            self.box_style(icid, kw.get('bd'), kw.get('rad'))
        kids = '\n'.join(self.emit(c, ind + 4) for c in el.children)
        return '%s<InternalContainer id="%s" className="%s"%s>\n%s\n%s</InternalContainer>' % (
            pad, icid, icid, bgxml, kids, pad)

    def section(self, el):
        self.auto_motion(el)
        self.rows += 1
        row = self.rows + 1  # header is row 1
        sid = el.id
        for buf, ref in ((self.L, DW), (self.LM, MW)):
            self.rule(buf, sid, [('--spx-ref-width', str(ref)), ('--spx-resolver-type', 'scale'),
                                 ('width', 'auto'), ('height', 'auto'), ('min-width', '0px'), ('min-height', '0px'),
                                 ('grid-row', '%d / %d' % (row, row + 1)), ('grid-column', '1 / 2'),
                                 ('align-self', 'stretch'), ('justify-self', 'stretch'), ('position', 'relative')])
        el.kw['section'] = True
        if 'bg' not in el.kw:
            el.kw['bg'] = WHITE
        inner = self.container(el, sid + '-ic', 12)
        return '        <Section id="%s" className="%s">\n%s\n        </Section>' % (sid, sid, inner)

    # ---------- page
    def imports(self, base):
        out = list(base) + [IMPORTS[k] for k in sorted(self.used) if k in IMPORTS]
        for imp in self.raw_imports:
            if imp not in out:
                out.append(imp)
        names = ['ctx', 'fn', 'textEnum'] if self.bound else []
        if self.uses_svg:
            out.append("import { media } from '@wix/sdk'")
            names.append('svg')
        if names:
            out.append("import { %s } from '@wix/origami-runtime'" % ', '.join(names))
        if self.bound:
            folder, comp = self.provider
            out.append("import { %s, useCmsContext } from '@origami-wrappers/companionApp/%s'" % (comp, folder))
            out.append("import { textToRichText } from '@origami-wrappers/viewer_core_services/datatypeconversions'")
        return out

    def build(self, page_head, sections, header_id, footer_id):
        secs = '\n'.join(self.section(s) for s in sections)
        nrows = len(sections) + 2
        imports = self.imports([
            "import %s from '../../global/components/%s'" % (footer_id, footer_id),
            "import %s from '../../global/components/%s'" % (header_id, header_id),
            "import { Page } from '@wix/origami-system-components/Page'",
            "import { Section } from '@wix/origami-system-components/Section'",
            "import { Background } from '@origami-wrappers/wixSystemElements/background'",
            "import InternalContainer from '@wix/origami-system-components/InternalContainer'",
        ])
        jsx = '\n'.join(imports) + '\n\nexport const Structure = () => (\n' + page_head + '\n' + secs + '\n    </Page>\n)\n'
        return jsx, nrows

    def css(self, prefix_layout, prefix_style):
        layout = prefix_layout + '\n' + '\n'.join(self.L) + '\n@media (%s) {\n' % MQ + indent('\n'.join(self.LM)) + '\n}\n'
        style = prefix_style + '\n' + '\n'.join(self.S)
        if self.SM:
            style += '\n@media (%s) {\n' % MQ + indent('\n'.join(self.SM)) + '\n}\n'
        return layout, style


def indent(s, n=4):
    return '\n'.join((' ' * n + l) if l else l for l in s.split('\n'))

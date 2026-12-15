#!/usr/bin/env python3
"""Boflex theme: palette, Barlow type scale, buttons, boxes. Run from the workspace root. Safe to run again."""
import re
T = 'packages/site-app/src/global/themes/theme.css'
s = open(T).read()
import re as _re
s = _re.sub(r'--contentMaxWidth:\s*\d+px', '--contentMaxWidth: 1600px', s)  # largura maxima do site (Joao, 15/12)
i = s.index('@media (--variants-mqxfr2bo1)')
d, m = s[:i], s[i:]


def put(css, name, value):
    out, n = re.subn(r'(--%s: )[^;\n]+' % re.escape(name), lambda mo: mo.group(1) + value, css)
    assert n >= 1, name
    return out


FONT = 'normal normal %d --spx(%g)/%sem barlow-v2'
TYPE = [  # token, weight, desktop px, mobile px, line-height
    ('heading-1', 300, 76, 44, '0.98'), ('heading-2', 300, 52, 36, '1.02'), ('heading-3', 300, 36, 30, '1.05'),
    ('heading-4', 500, 30, 24, '1.2'), ('heading-5', 500, 26, 22, '1.25'), ('heading-6', 500, 20, 18, '1.3'),
    ('paragraph-1', 400, 19, 17, '1.55'), ('paragraph-2', 400, 17, 16, '1.6'), ('paragraph-3', 400, 15, 14, '1.45'),
]
BTN = FONT % (500, 16, '1.25')
V = dict([
    ('wst-base-1-color', '#FFFFFF'), ('wst-base-2-color', '#14171A'),
    ('wst-shade-1-color', '#F3F4F5'), ('wst-shade-2-color', '#D9DDE1'), ('wst-shade-3-color', '#555D65'),
    ('wst-accent-1-color', '#F07D00'), ('wst-accent-2-color', '#0E1114'),
    ('wst-accent-3-color', '#B9C0C7'), ('wst-accent-4-color', '#E3E7EB'),
    ('wst-paragraph-1-color', 'var(--wst-shade-3-color)'), ('wst-paragraph-2-color', 'var(--wst-shade-3-color)'),
    ('wst-paragraph-3-color', 'var(--wst-shade-3-color)'),
    ('wst-system-line-1-color', 'var(--wst-shade-2-color)'), ('wst-system-line-2-color', 'var(--wst-accent-1-color)'),
    ('button-primary-hover-background-color', '#FF9A2E'),
    ('button-label-custom-color-mu2ckt6v', 'var(--wst-base-2-color)'),
    ('button-label-custom-text-decoration-line-mumbtwum', 'none'),
    ('button-tertiary-label-hover-color', 'var(--wst-accent-1-color)'),
    ('wst-button-tertiary-color', 'var(--wst-base-2-color)'),
    ('wst-button-secondary-color', 'var(--wst-base-2-color)'),
    ('wst-button-primary-color', 'var(--wst-base-2-color)'),
    ('wst-button-secondary-background-color', 'rgba(255, 255, 255, 0)'),
    ('wst-box-primary-background-color', 'var(--wst-base-1-color)'),
    ('wst-box-secondary-background-color', 'var(--wst-shade-1-color)'),
])
for t in ('heading-1', 'heading-2', 'heading-3'):
    V['wst-%s-letter-spacing' % t] = '0.01em'
    V['wst-%s-text-transform' % t] = 'uppercase'
for slot, pv, ph, gap in (('primary', 9, 24, 18), ('secondary', 9, 24, 18), ('tertiary', 5, 0, 14)):
    b = 'wst-button-%s-' % slot
    V[b + 'padding-top'] = V[b + 'padding-bottom'] = '--spx(%d)' % pv
    V[b + 'padding-left'] = V[b + 'padding-right'] = '--spx(%d)' % ph
    V[b + 'column-gap'] = '--spx(%d)' % gap
    V[b + 'font'] = BTN
    V[b + 'letter-spacing'] = '0.02em'
    V[b + 'text-decoration'] = 'none'
    for c in ('top-left', 'top-right', 'bottom-left', 'bottom-right'):
        V[b + 'border-%s-radius' % c] = '2px'
for side in ('left', 'right', 'top', 'bottom'):
    V['wst-button-primary-border-%s-width' % side] = '1px'
    V['wst-box-primary-border-%s-width' % side] = '1px'
    V['wst-box-primary-border-%s-color' % side] = 'var(--wst-shade-2-color)'
    V['wst-box-secondary-border-%s-width' % side] = '0px'
for box in ('primary', 'secondary'):
    for c in ('top-left', 'top-right', 'bottom-left', 'bottom-right'):
        V['wst-box-%s-border-%s-radius' % (box, c)] = '0px'
for k in ('mu2ckt6v1', 'mumbq1s52', 'mu2cp4lo', 'mu2cpnf0', 'mumbtwum1'):
    V['button-label-custom-font-' + k] = 'var(--wst-button-primary-font)'
for k in ('mu2ckt6v2', 'mumbq1s53', 'mu2cp4lo1', 'mu2cpnf01', 'mumbtwum2'):
    V['button-label-custom-letter-spacing-' + k] = '0.02em'
for name, w, dpx, mpx, lh in TYPE:
    V['wst-%s-font' % name] = FONT % (w, dpx, lh)
for name, val in V.items():
    d = put(d, name, val)
for name, w, dpx, mpx, lh in TYPE:
    m = put(m, 'wst-%s-font' % name, FONT % (w, mpx, lh))
# button fonts restated on mobile (a size written only in :root renders too small on phones)
for slot in ('primary', 'secondary', 'tertiary'):
    name = 'wst-button-%s-font' % slot
    if ('--%s:' % name) in m:
        m = put(m, name, BTN)
    else:
        m = m.replace('        --scaling_stopper_max:', '        --%s: %s;\n        --scaling_stopper_max:' % (name, BTN), 1)
        assert ('--%s:' % name) in m, name
open(T, 'w').write(d + m)
print('theme ok')

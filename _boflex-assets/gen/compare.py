#!/usr/bin/env python3
"""Compare the visible texts of two copies of the site pages, to see that a regenerated page says what the
exported one said (and so that nothing edited in the editor is overwritten).
Run: python3 .northflow-gen/compare.py <pages dir A> <pages dir B> [page folder ...]"""
import html, os, re, sys


def norm(t):
    t = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), t)
    t = t.replace('\\"', '"').replace("\\'", "'").replace('\\n', ' ')
    t = html.unescape(t).replace('\u00a0', ' ').replace('\u2011', '-')
    return re.sub(r'\s+', ' ', t).strip()


def texts(path):
    s = open(path, encoding='utf-8').read()
    out = set()
    for m in re.finditer(r'>([^<>{}=\n]+)<', s):
        t = norm(m.group(1))
        if re.search(r'[A-Za-zÀ-ÿ0-9]', t):
            out.add(t)
    for m in re.finditer(r'''["']?(?:label|alt)["']?\s*[:=]\s*(["'])((?:\\.|(?!\1).)*)\1''', s):
        t = norm(m.group(2))
        if t:
            out.add(t)
    return out


def pages(root):
    found = {}
    for d, _, files in os.walk(root):
        if 'structure.jsx' in files:
            found[os.path.relpath(d, root)] = os.path.join(d, 'structure.jsx')
    return found


if __name__ == '__main__':
    a, b = pages(sys.argv[1]), pages(sys.argv[2])
    only = set(sys.argv[3:])
    for p in sorted(set(a) | set(b)):
        if only and p not in only:
            continue
        if p not in a or p not in b:
            print('%-52s only in %s' % (p, 'A' if p in a else 'B'))
            continue
        ta, tb = texts(a[p]), texts(b[p])
        da, db = sorted(ta - tb), sorted(tb - ta)
        print('%-52s %4d texts, %d only in A, %d only in B' % (p, len(ta), len(da), len(db)))
        for t in da[:12]:
            print('    A: ' + t[:150])
        for t in db[:12]:
            print('    B: ' + t[:150])

"""Extract BLS / ALS / box / notes text from protocol pages as logical lines.
Usage: python3 ext.py <page> [<page>...]   (1-based page numbers) -> prints JSON per page
"""
import pdfplumber, re, json, sys

PDF = pdfplumber.open('/home/claude/pk/packet.pdf')
BULLETS = ('•', '', '▪', '◦', '', '')


def boxes(page):
    """Rectangles drawn with edges (tables and plain boxes), as (x0, top, x1, bottom)."""
    v = [e for e in page.edges if e['orientation'] == 'v' and e['bottom'] - e['top'] > 15]
    h = [e for e in page.edges if e['orientation'] == 'h' and e['x1'] - e['x0'] > 40]
    out = []
    # pair vertical edges that share top/bottom
    groups = {}
    for e in v:
        k = (round(e['top'] / 3), round(e['bottom'] / 3))
        groups.setdefault(k, []).append(e)
    for k, es in groups.items():
        xs = sorted(set(round(e['x0']) for e in es))
        if len(xs) < 2 or xs[-1] - xs[0] < 40:
            continue
        top = min(e['top'] for e in es); bot = max(e['bottom'] for e in es)
        out.append((xs[0], top, xs[-1], bot, xs))
    return out


def phys_lines(page, bbox, excl=()):
    x0, t0, x1, b0 = bbox
    def inside(c, bb):
        cx = (c['x0'] + c['x1']) / 2; cy = (c['top'] + c['bottom']) / 2
        return bb[0] <= cx <= bb[2] and bb[1] <= cy <= bb[3]
    chars = [c for c in page.chars if inside(c, bbox) and not any(inside(c, e) for e in excl)]
    main = sorted([c for c in chars if c['size'] >= 7.5], key=lambda c: (round(c['bottom']), c['x0']))
    small = [c for c in chars if c['size'] < 7.5]
    lines = []
    for c in main:
        for L in lines:
            if abs(L['bottom'] - c['bottom']) <= 2.2:
                L['chars'].append(c); break
        else:
            lines.append({'bottom': c['bottom'], 'chars': [c]})
    for c in small:
        cy = (c['top'] + c['bottom']) / 2
        best = None
        for L in lines:
            top = min(x['top'] for x in L['chars']); bot = L['bottom']
            d = 0 if top - 3 <= cy <= bot + 3 else min(abs(cy - top), abs(cy - bot))
            if best is None or d < best[0]:
                best = (d, L)
        if best and best[0] < 6:
            best[1]['chars'].append(c)
        else:
            lines.append({'bottom': c['bottom'], 'chars': [c]})
    res = []
    for L in sorted(lines, key=lambda L: L['bottom']):
        cs = sorted(L['chars'], key=lambda c: c['x0'])
        txt = ''; prev = None
        for c in cs:
            if prev is not None and c['text'] != ' ' and prev['text'] != ' ' and c['x0'] - prev['x1'] > 0.22 * max(c['size'], 8):
                txt += ' '
            ch = c['text']
            if c['size'] < 7.5 and ch == '2' and prev is not None and prev['text'] in 'OC':
                pass  # subscript 2 in O2 / CO2 / EtCO2 stays attached
            txt += ch; prev = c
        nz = [c for c in cs if c['text'].strip()]
        if not nz:
            continue
        bold = sum('Bold' in c['fontname'] for c in nz) > len(nz) / 2
        ital = sum('Italic' in c['fontname'] for c in nz) > len(nz) / 2
        # x where the text (after a bullet) starts
        first = nz[0]
        tx = first['x0']
        if first['text'] in BULLETS and len(nz) > 1:
            tx = nz[1]['x0']
        # width of the first word (for the wrap test)
        w = []
        for c in nz[1:] if first['text'] in BULLETS else nz:
            if w and c['x0'] - w[-1]['x1'] > 1.5:
                break
            w.append(c)
        fw = (w[-1]['x1'] - w[0]['x0']) if w else 0
        res.append({'t': re.sub(r'\s+', ' ', txt).strip(), 'x0': first['x0'], 'tx': tx, 'x1': nz[-1]['x1'],
                    'top': min(c['top'] for c in nz), 'bottom': L['bottom'], 'bold': bold, 'ital': ital,
                    'fw': fw, 'size': max(c['size'] for c in nz)})
    return res


def logical(pl, right_of):
    """Join wrapped physical lines into logical lines. right_of(line) -> right edge the line wraps at."""
    out = []
    for L in pl:
        t = L['t']
        is_b = t[:1] in BULLETS
        is_n = bool(re.match(r'^\d+\.\s', t))
        if out:
            P = out[-1]['last']
            wrapped = P['x1'] + 3 + L['fw'] > right_of(P) - 2
            under = P['tx'] - 1.5 <= L['x0'] and (out[-1]['b'] or out[-1]['n'])
            boldchg = L['bold'] and not P['bold']
            if not is_b and not is_n and not boldchg and (wrapped or (under and L['x0'] > P['x0'] + 3)) and L['top'] - P['bottom'] < 9:
                out[-1]['t'] += ' ' + t
                out[-1]['last'] = L
                continue
        out.append({'t': t, 'b': is_b, 'n': is_n, 'bold': L['bold'], 'x0': L['x0'], 'last': L, 'top': L['top']})
    return out


def page_regions(pn):
    p = PDF.pages[pn - 1]
    bx = [b for b in boxes(p) if b[1] > 100 or (b[3] - b[1]) > 200]
    tbls = p.find_tables()
    return p, bx, tbls


if __name__ == '__main__':
    for a in sys.argv[1:]:
        pn = int(a)
        p, bx, tbls = page_regions(pn)
        print('== page', pn, 'boxes', [(round(b[0]), round(b[1]), round(b[2]), round(b[3]), b[4]) for b in bx])
        for t in tbls:
            print('  table', [round(x) for x in t.bbox], [[[round(v) for v in c] if c else None for c in r.cells] for r in t.rows])

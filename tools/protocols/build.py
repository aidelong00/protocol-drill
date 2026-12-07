"""Build protocol card data from the packet. Writes /home/claude/pk/protos.json and coverage.txt."""
import json, re, statistics
from ext import PDF, boxes, BULLETS

SUPD = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
MAPCH = {'˂': '<', '˃': '>', '': '✪', '': '•'}


def inside_c(c, bb, pad=0):
    cx = (c['x0'] + c['x1']) / 2; cy = (c['top'] + c['bottom']) / 2
    return bb[0] - pad <= cx <= bb[2] + pad and bb[1] - pad <= cy <= bb[3] + pad


def underlined(page, c):
    if not hasattr(page, '_ul'):
        page._ul = [r for r in page.rects if r.get('fill') and (r['x1'] - r['x0']) < 15 and (r['bottom'] - r['top']) < 2.5]
    return any(r['x0'] < c['x1'] - 1 and r['x1'] > c['x0'] + 1 and -4 <= r['top'] - c['bottom'] <= 3 for r in page._ul)


def plines(page, chars):
    SY = '\u2021\u2020\u00a7*\u24b6\uf0b5'
    main = sorted([c for c in chars if c['size'] >= 7.5 and c['text'] not in SY], key=lambda c: (c['bottom'], c['x0']))
    small = [c for c in chars if c['size'] < 7.5 or c['text'] in SY]
    lines = []
    for c in main:
        for L in lines:
            if abs(L['bottom'] - c['bottom']) <= 2.2 and not (c['x0'] > L['x1'] + 60 and False):
                L['chars'].append(c); L['x1'] = max(L['x1'], c['x1']); break
        else:
            lines.append({'bottom': c['bottom'], 'chars': [c], 'x1': c['x1']})
    for L in lines:
        L['base'] = statistics.median([c['bottom'] for c in L['chars']])
        L['top'] = min(c['top'] for c in L['chars'])
    for c in small:
        cy = (c['top'] + c['bottom']) / 2
        best = None
        for L in lines:
            dv = min(abs(cy - (L['top'] + 2.5)), abs(cy - (L['base'] - 1.5)))
            if L['top'] - 4 <= cy <= L['base'] + 3:
                dv = min(dv, 1.5)
            ms = [m for m in L['chars'] if m['size'] >= 7.5 and m['text'].strip()]
            over = any(m['x0'] < c['x1'] - 1 and m['x1'] > c['x0'] + 1 for m in ms)
            adj = not over and any(-0.5 <= c['x0'] - m['x1'] < 4.5 or -0.5 <= m['x0'] - c['x1'] < 4.5 for m in ms)
            if over:
                dv += 4
            sc = dv + (0 if adj else 5)
            if best is None or sc < best[0]:
                best = (sc, L)
        if best and best[0] < 9:
            best[1]['chars'].append(c)
        else:
            lines.append({'bottom': c['bottom'], 'chars': [c], 'x1': c['x1'], 'base': c['bottom'], 'top': c['top']})
    out = []
    for L in sorted(lines, key=lambda L: L['base']):
        cs = sorted(L['chars'], key=lambda c: c['x0'])
        txt = ''; prev = None
        for c in cs:
            ch = MAPCH.get(c['text'], c['text'])
            if ch in '<>' and underlined(page, c):   # the packet prints some ≥/≤ as >/< with a line under them
                ch = '\u2265' if ch == '>' else '\u2264'
            small = c['size'] < 7.5
            if small and ch.isdigit():
                sub = c['bottom'] >= L['base'] - 1.2
                if not sub:
                    ch = ch.translate(SUPD)
            if prev is not None and c['text'] != ' ' and prev['text'] != ' ':
                gap = c['x0'] - prev['x1']
                if gap > 0.22 * max(c['size'], 8) or (ch in 'Ⓐ✪' and not txt.endswith(' ')):
                    txt += ' '
            txt += ch; prev = c
        nz = [c for c in cs if c['text'].strip()]
        if not nz:
            continue
        bold = sum('Bold' in c['fontname'] for c in nz if c['size'] >= 7.5) > len([c for c in nz if c['size'] >= 7.5]) / 2
        first = nz[0]
        tx = nz[1]['x0'] if first['text'] in BULLETS and len(nz) > 1 else first['x0']
        w = []
        for c in (nz[1:] if first['text'] in BULLETS else nz):
            if w and c['x0'] - w[-1]['x1'] > 1.5:
                break
            w.append(c)
        fw = (w[-1]['x1'] - w[0]['x0']) if w else 0
        out.append({'t': re.sub(r'\s+', ' ', txt).strip(), 'x0': first['x0'], 'tx': tx, 'x1': nz[-1]['x1'],
                    'top': min(c['top'] for c in nz), 'bottom': L['base'], 'bold': bold, 'fw': fw})
    return out


def logical(pl, rights):
    out = []
    for L in pl:
        t = L['t']
        is_b = t[:1] in BULLETS
        is_n = bool(re.match(r'^(\d+|[a-z])\.\s', t))
        lowc = t[:1].islower() and t not in ('then', 'or', 'and') and not is_n
        if out:
            P = out[-1]['last']
            wrapped = P['x1'] + 3 + L['fw'] > rights(P) - 3
            under = out[-1]['b'] or out[-1]['n']
            hang = under and L['x0'] >= P['tx'] - 1.5 and L['x0'] > out[-1]['x0'] + 3 and L['bold'] == P['bold']
            unitc = out[-1]['b'] and not L['bold'] and re.match(r'^\d+(\.\d+)? ?(mL|mg|mcg|gm|g|L)\b', t) and not re.search(r'[.:]$', out[-1]['t'])
            boldchg = L['bold'] != P['bold'] and not (L['bold'] and P['bold'])
            gapok = L['top'] - P['bottom'] < 7
            if not is_b and not is_n and gapok and (lowc or unitc or (wrapped and not (L['bold'] and not P['bold'])) or (hang and not L['bold'])):
                out[-1]['t'] += ('' if out[-1]['t'].endswith('-') and not out[-1]['t'].endswith(' -') else ' ') + t
                out[-1]['last'] = L
                continue
        out.append({'t': t, 'b': is_b, 'n': is_n, 'bold': L['bold'], 'x0': L['x0'], 'last': L, 'top': L['top']})
    return out


def fmt(lines):
    """Logical lines -> text. Bullets keep '• ', nesting shown with leading spaces."""
    if not lines:
        return ''
    bx = sorted(set(round(l['x0']) for l in lines if l['b']))
    levels = []
    for x in bx:
        if not levels or x - levels[-1] > 6:
            levels.append(x)
    res = []
    for l in lines:
        t = l['t']
        if l['b']:
            lv = max([i for i, x in enumerate(levels) if round(l['x0']) >= x - 3] or [0])
            t = '  ' * lv + '• ' + t[1:].strip()
        elif l['n']:
            t = t
        res.append(t)
    return '\n'.join(res)


FOOT_RE = r'DISCLAIMER|PRINTED COPIES|^LATEST VERSION|^Protocol:?\s*[SP]-\d+|Page \d+ of \d+$|\d{1,2}/\d{1,2}/\d{4}$'


def footer_boxes(page):
    pl = plines(page, [c for c in page.chars if c['top'] > 600])
    return [(0, L['top'] - 1.5, page.width, L['bottom'] + 2) for L in pl if re.search(FOOT_RE, L['t'])]


def footer_top(page):
    return page.height


def region_text(page, bb, excl=(), inner=()):
    chars = [c for c in page.chars if inside_c(c, bb) and not any(inside_c(c, e) for e in excl)]
    pl = plines(page, chars)
    mx = max([L['x1'] for L in pl] or [bb[2]])
    def rights(L):
        r = bb[2] - 6 if bb[2] < 600 else mx + 1
        for ib in inner:
            if ib[0] - 2 <= L['x0'] <= ib[2] and ib[1] - 2 <= L['top'] <= ib[3]:
                r = min(r, ib[2])
        return r
    return logical(pl, rights), chars


SPEC = json.load(open('/home/claude/pk/spec.json'))


def table2(page, mintop):
    for t in page.find_tables():
        r = t.rows
        if t.bbox[1] >= mintop and len(r) == 1 and len([c for c in r[0].cells if c]) == 2:
            return t.bbox, [c for c in r[0].cells if c]
    return None, None


def build():
    protos = []; cover = []
    for P in SPEC['protocols']:
        parts = []  # [stage, lvl, lines]
        notes = []
        def add(stage, lvl, lines):
            for p in parts:
                if p[0] == stage and p[1] == lvl:
                    p[2].extend(lines); return
            parts.append([stage, lvl, list(lines)])
        for pg in P['pages']:
            pn = pg['p']; page = PDF.pages[pn - 1]
            ft = footer_top(page)
            used = []
            excl = [tuple(e) for e in pg.get('excl', [])] + footer_boxes(page)
            bxs = boxes(page)
            inner_all = [b[:4] for b in bxs]
            regions = []
            if pg['kind'] in ('main', 'cont'):
                tb, cells = table2(page, 150 if pg['kind'] == 'main' else 55)
                assert tb, (P['title'], pn)
                st = pg.get('stage', '')
                regions = [(cells[0], st, 'BLS'), (cells[1], st, 'ALS')]
                below = tb[3]
            elif pg['kind'] == 'box':
                big = max(bxs, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
                regions = [(big[:4], pg.get('stage', ''), pg.get('lvl', 'ALS'))]
                below = big[3]
            elif pg['kind'] == 'rows':
                regions = [(tuple(r[0]), r[1], r[2]) for r in pg['rows']]
                below = max(r[0][3] for r in pg['rows'])
            for bb, st, lvl in regions:
                inner = [b for b in inner_all if b[0] > bb[0] + 5 and b[2] < bb[2] - 5 and b[1] >= bb[1] - 2 and b[3] <= bb[3] + 2]
                lines, ch = region_text(page, bb, excl + [tuple(x) for x in pg.get('drop', [])], inner)
                lines = [l for l in lines if l['t'] not in pg.get('droplines', [])]
                if lines:
                    add(st, lvl, lines)
                used.append(bb)
            nb = (0, below + 1, page.width, ft)
            nlines, ch = region_text(page, nb, excl)
            nlines = [l for l in nlines if l['t'] not in pg.get('dropnotes', [])]
            notes.extend(nlines)
            used.append(nb)
            # coverage: chars not in header/footer/used/excluded
            hdr = pg.get('hdr', SPEC['hdr'][pg['kind']]) or (min(u[1] for u in used[:-1]) - 1)
            for c in page.chars:
                if not c['text'].strip() or c['top'] < hdr or c['top'] >= ft:
                    continue
                if any(inside_c(c, u) for u in used) or any(inside_c(c, e) for e in excl):
                    continue
                cover.append((P['title'], pn, round(c['x0']), round(c['top']), c['text']))
        out = {'id': P['id'], 'num': P['num'], 'title': P['title'], 'grp': P['grp'],
               'parts': [{'stage': s, 'lvl': l, 'text': fmt(ls)} for s, l, ls in parts],
               'notes': fmt(notes)}
        protos.append(out)
    json.dump(protos, open('/home/claude/pk/protos.json', 'w'), ensure_ascii=False, indent=1)
    with open('/home/claude/pk/coverage.txt', 'w') as f:
        last = None
        for t, pn, x, y, ch in cover:
            k = (t, pn, y)
            if k != last:
                f.write(f'\n{t} p{pn} y{y} x{x}: ')
                last = k
            f.write(ch)
    return protos


if __name__ == '__main__':
    ps = build()
    print(len(ps), 'protocols')

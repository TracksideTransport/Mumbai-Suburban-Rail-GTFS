#!/usr/bin/env python3
"""Parse the official PTT PDFs (coordinate-based, pdfplumber) into data/timetables/parsed/<id>.json.

One column per train: train number, header tokens (destination / code / AC flags), notes written in the
column (e.g. "NOT ON SUN"), and (station label, minutes after midnight) per row. Requires pdfplumber.
"""
import pdfplumber, re, sys, json, statistics, collections
TIME = re.compile(r'^(\d{1,2}):(\d{2})(?::00)?$')   # Dahanu Road sheet prints HH:MM:00
NUM = re.compile(r'^\d{5}[A-Z]?$')
SKIP = {'…', '...', '0', '--', '-', '.', '|'}

def fix_doubled(s):
    if len(s) >= 2 and len(s) % 2 == 0 and all(s[i] == s[i+1] for i in range(0, len(s), 2)):
        return s[::2]
    return s

def group_lines(words, tol=3.0):
    words = sorted(words, key=lambda w: (w['top'], w['x0']))
    lines = []
    for w in words:
        if lines and abs(lines[-1][0] - w['top']) <= tol:
            lines[-1][1].append(w)
        else:
            lines.append([w['top'], [w]])
    return [(t, sorted(ws, key=lambda w: w['x0'])) for t, ws in lines]

def parse_pdf(path):
    tables = []
    ref_rows = []
    with pdfplumber.open(path) as pdf:
        for pn, page in enumerate(pdf.pages):
            ws = page.extract_words(x_tolerance=1.5, y_tolerance=2)
            for w in ws:
                w['text'] = fix_doubled(w['text']); w['cx'] = (w['x0'] + w['x1']) / 2
            lines = group_lines(ws)
            hdr_idx = [i for i, (t, l) in enumerate(lines) if sum(bool(NUM.match(w['text'])) for w in l) >= 3]
            for k, hi in enumerate(hdr_idx):
                end = hdr_idx[k+1] if k + 1 < len(hdr_idx) else len(lines)
                start_above = hdr_idx[k-1] + 1 if k > 0 else 0
                htop, hl = lines[hi]
                numw = [w for w in hl if NUM.match(w['text'])]
                lab_w = [w for w in hl if re.match(r'^(stations?|station)$', w['text'], re.I)]
                groups = []
                if lab_w and any(w['cx'] < lab_w[0]['cx'] for w in numw) and any(w['cx'] > lab_w[0]['cx'] for w in numw):
                    lx = lab_w[0]['cx']
                    groups = [[w for w in numw if w['cx'] < lx], [w for w in numw if w['cx'] > lx]]
                    mid = True
                else:
                    groups = [numw]; mid = False
                gsp = []
                for g in groups:
                    cs = [w['cx'] for w in g]
                    gsp.append(statistics.median([b - a for a, b in zip(cs, cs[1:])]) if len(cs) > 1 else 40)
                if mid:
                    ranges = [(groups[0][-1]['cx'] + 0.55 * gsp[0], groups[1][0]['cx'] - 0.55 * gsp[1])] * 2
                else:
                    ranges = [(-1e9, groups[0][0]['cx'] - 0.55 * gsp[0])]
                for gi, g in enumerate(groups):
                    cols = [w['cx'] for w in g]; nums = [w['text'] for w in g]; sp = gsp[gi]
                    lo, hi_x = ranges[gi]
                    def col_of(x, cols=cols, sp=sp):
                        j = min(range(len(cols)), key=lambda j: abs(cols[j] - x))
                        return j if abs(cols[j] - x) <= 0.6 * sp else None
                    trains = [dict(page=pn, number=n, head=[], notes=[], stops=[]) for n in nums]
                    for t, l in lines[start_above:hi]:
                        if htop - t > 30: continue
                        for w in l:
                            j = col_of(w['cx'])
                            if j is not None: trains[j]['head'].append(w['text'])
                    for w in hl:
                        if not NUM.match(w['text']):
                            j = col_of(w['cx'])
                            if j is not None: trains[j]['head'].append(w['text'])
                    pending = None; in_body = False
                    has_labels = any(re.search(r'[A-Za-z]{3}', w['text']) and lo <= w['cx'] <= hi_x for t, l in lines[hi+1:end] for w in l)
                    rows_seen = []; note_words = []; last_time_y = -1
                    # Some sheets (Trans-Harbour) print each row's times a few points ABOVE its station label:
                    # join a times-only line with a label-only line that follows within 7 pt.
                    body = [(t, list(l)) for t, l in lines[hi+1:end]]
                    is_lab = lambda l: any(lo <= w['cx'] <= hi_x and re.search(r'[A-Za-z]{2}', w['text']) for w in l)
                    is_tim = lambda l: any(TIME.match(w['text']) for w in l)
                    merged = []
                    for t, l in body:
                        if merged and is_lab(l) and not is_tim(l) and t - merged[-1][0] <= 7 and is_tim(merged[-1][1]) and not is_lab(merged[-1][1]):
                            merged[-1] = (t, merged[-1][1] + l)
                        else:
                            merged.append((t, l))
                    for t, l in merged:
                        if any(TIME.match(w['text']) for w in l): last_time_y = t
                        label = [w for w in l if lo <= w['cx'] <= hi_x and not TIME.match(w['text'])]
                        if not has_labels and ref_rows:
                            near = [lab for (ty, lab) in ref_rows if abs(ty - t) <= 4]
                            if near:
                                label = [dict(text=near[0], cx=0, x0=0, x1=0)]
                        rest = [w for w in l if w not in label]
                        percol = collections.defaultdict(list)
                        # a note phrase ("ON SAT", "NON AC") printed across a column is several words: place the
                        # words of one phrase (gaps under 3.5 pt) by the phrase's centre, not word by word
                        groups, cur = [], []
                        for w in sorted(rest, key=lambda w: w['x0']):
                            if cur and not TIME.match(w['text']) and not TIME.match(cur[-1]['text']) and w['x0'] - cur[-1]['x1'] < 3.5:
                                cur.append(w)
                            else:
                                if cur: groups.append(cur)
                                cur = [w]
                        if cur: groups.append(cur)
                        for g in groups:
                            j = col_of((g[0]['x0'] + g[-1]['x1']) / 2 if len(g) > 1 else g[0]['cx'])
                            if j is not None: percol[j].extend(g)
                        times = {}
                        for j, cw in percol.items():
                            tw = [w for w in cw if TIME.match(w['text'])]
                            if tw:
                                times[j] = tw[0]['text']
                            else:
                                joined = ''.join(w['text'] for w in sorted(cw, key=lambda w: w['x0']))
                                if TIME.match(joined) and all(len(w['text']) <= 2 for w in cw):
                                    times[j] = joined
                                else:
                                    for w in cw:
                                        if w['text'] not in SKIP:
                                            if in_body: note_words.append((t, j, w['text']))
                                            else: trains[j]['head'].append(w['text'])
                        lab = ' '.join(w['text'] for w in label).strip()
                        if lab and re.search(r'[A-Za-z]{2}', lab) and not lab.upper().startswith(('TRAIN', 'STATION', 'TR.')):
                            in_body = True
                            rows_seen.append((t, lab))
                            if times:
                                for j, tm in times.items(): trains[j]['stops'].append((lab, tm))
                                pending = None
                            else:
                                pending = lab
                        elif times and pending:
                            for j, tm in times.items(): trains[j]['stops'].append((pending, tm))
                            pending = None
                    # Words below the last row with times are page footnotes ("# Ladies spl, On Sun General"),
                    # tied to trains by the marker (#, *) in the column header, not by position.
                    for t, j, txt in note_words:
                        if t <= last_time_y + 6: trains[j]['notes'].append(txt)
                    foot = [' '.join(w['text'] for w in sorted(l, key=lambda w: w['x0'])) for t, l in lines[hi+1:end] if t > last_time_y + 6]
                    if has_labels and len(rows_seen) > 5: ref_rows = rows_seen
                    tables.append(dict(page=pn, labels_from_ref=not has_labels, header_line=' '.join(w['text'] for w in lines[max(0, hi-3)][1])[:80], footnotes=foot, trains=trains))
    return tables

def to_minutes(stops):
    out = []; prev = None; add = 0
    for st, tm in stops:
        h, m = map(int, TIME.match(tm).groups()); v = h * 60 + m + add
        if prev is not None and v < prev - 120:
            add += 1440; v += 1440
        out.append((st, v)); prev = v
    return out

if __name__ == '__main__':
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from timetable_sources import SOURCES
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for s in SOURCES:
        if s['role'] == 'holidays': continue
        res = parse_pdf(os.path.join(ROOT, 'data', 'timetables', 'pdf', s['local']))
        for tb in res:
            for tr in tb['trains']:
                tr['stops'] = to_minutes(tr['stops'])
        json.dump(dict(source=s['id'], file=s['file'], tables=res), open(os.path.join(ROOT, 'data', 'timetables', 'parsed', s['id'] + '.json'), 'w'), indent=0)
        print(s['id'], len(res), 'tables', sum(len(t['trains']) for t in res), 'columns')

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==================================================================
  THUAT TOAN DU DOAN  :  thuat_toan
==================================================================
  Nguon API    : https://julian-obtain-deleted-chair.trycloudflare.com/lc79/api/tx
  So phien hoc : 311
  Thoi gian    : 2026-12-03 00:41:33  ->  2026-12-03 06:28:09
  Backtest     : 56.5%  (kieu khong nhin trom, walk-forward)
  Ngoai mau    : 59.6%  (30% cuoi, chua tung thay)
  Sinh luc     : 2026-12-03 06:28:24

  File nay DOC LAP. Chi can Python 3.7+, khong cai them gi.

  DUNG:
    python3 thuat_toan.py                     -> du doan phien tiep theo
    python3 thuat_toan.py --api "https://julian-obtain-deleted-chair.trycloudflare.com/lc79/api/tx"     -> keo phien moi nhat roi doan
    python3 thuat_toan.py --history "T X T T" -> doan tu chuoi tu choi
    python3 thuat_toan.py --report            -> bang chi tiet tung bo doan

  IMPORT:
    from thuat_toan import predict
    predict(["T","X","T","T"])  ->  {'pred': 'X', 'prob': 0.57, 'conf': 0.14}

  LUU Y THAT:
    ~50% = du lieu do khong co cau, danh la mat.
    58%+ = moi goi la co loi the.
    Site doi thuat toan -> file nay chet. Chay lai tool goc de hoc lai.
==================================================================
"""
import sys
import json
import urllib.request

HISTORY = 'XXXTXTXXXXXXXXXXXXTTTTTTXXXTTTTXTXXTXXXTXXXTTTTXTXTXXXTXTXXXTXXTXTTTXXTTXXXXTTTTXTTTTXTXTTTXTXTXTXTTXXXTTXXTTXTXTXTTXTXTXTTXTTXXXXXXTTTXTXXTXTTTTXTTTTTTXTXTTTTXTTXXTTXTTXTXXXTXXTTTXTTTTTXXXXXTXXTTXTTXTTXTXTTXTXTTTXTTTXXTTTTXTXTTXTXTXTTTXXTTTXTTXTTTXTTTTXTTTTTXXXTTXTTTTXXXTXTTTTTTTXTXTTTXTTTTTTTTTTTXTTTXXTTXTTT'
SUMS = [None, None, None, None, None, None, None, None, None, None, None, None, None, None, 7, 9, 6, 7, 11, 16, 11, 15, 11, 12, 10, 9, 10, 11, 13, 13, 14, 9, 11, 10, 8, 11, 8, 6, 9, 11, 9, 10, 7, 12, 13, 11, 12, 5, 13, 10, 11, 7, 10, 7, 13, 6, 11, 9, 9, 5, 16, 4, 7, 11, 8, 14, 11, 12, 10, 10, 12, 14, 7, 9, 10, 10, 11, 11, 15, 15, 8, 14, 15, 11, 17, 10, 13, 9, 11, 11, 14, 9, 11, 10, 11, 10, 11, 6, 16, 16, 9, 10, 10, 12, 11, 6, 8, 16, 11, 9, 12, 9, 14, 5, 13, 13, 10, 12, 10, 17, 9, 14, 15, 8, 11, 11, 10, 7, 8, 5, 8, 10, 13, 11, 12, 3, 14, 8, 10, 12, 4, 13, 13, 17, 15, 9, 18, 15, 11, 14, 11, 17, 10, 11, 7, 14, 11, 12, 13, 8, 12, 11, 8, 4, 13, 13, 10, 15, 13, 7, 12, 10, 5, 7, 11, 9, 10, 11, 11, 11, 10, 13, 11, 12, 12, 12, 7, 8, 7, 10, 9, 12, 8, 10, 14, 17, 10, 12, 15, 7, 12, 12, 9, 12, 8, 16, 16, 8, 16, 9, 13, 13, 15, 9, 11, 11, 17, 6, 8, 11, 11, 15, 12, 10, 14, 4, 12, 12, 7, 18, 9, 11, 9, 16, 17, 12, 10, 10, 11, 13, 11, 10, 11, 15, 8, 12, 13, 15, 7, 14, 12, 11, 13, 5, 12, 15, 11, 12, 15, 6, 8, 9, 11, 14, 9, 14, 16, 13, 15, 10, 3, 9, 13, 6, 16, 17, 12, 16, 13, 11, 15, 10, None, 7, 12, 12, 12, 9, 13, 11, 14, 16, 11, 12, 12, 11, 12, 13, 12, 9, 11, 12, 14, 7, 4, 12, 15, 10, 16, 16, 16]
WEIGHTS = {'bet': 0.11288537549407117, 'cycle1': 0.02, 'mk1': 0.05874538745387457, 'mk2': 0.0919557195571956, 'mk3': 0.052075471698113204, 'freq_all': 0.08457564575645758, 'freq20': 0.10302583025830257, 'freq50': 0.11409594095940954, 'decay': 0.0919557195571956, 'sum': 0.10775510204081638, 'cycle2': 0.02, 'mk4': 0.06201680672268904, 'suf5': 0.02, 'suf6': 0.04380952380952384, 'suf7': 0.21767441860465117, 'cycle11': 0.02, 'cycle7': 0.02, 'suf8': 0.20181818181818176}
META = {'name': 'thuat_toan', 'api': 'https://julian-obtain-deleted-chair.trycloudflare.com/lc79/api/tx', 'n': 311, 'born': '2026-12-03 06:28:24', 'backtest': 56.5, 'hold': 59.6, 'first_ts': '2026-12-03 00:41:33', 'last_ts': '2026-12-03 06:28:09'}


# Khoi nay SELF-CONTAINED: chi dung thu vien chuan, khong dung gi
# ben ngoai. Khi xuat file thuat toan, khoi nay duoc copy NGUYEN VAN
# sang file moi -> dam bao file xuat ra chay doc lap, ket qua y het.
# ==================================================================
import unicodedata as _ud
import re as _re

MAX_RUN = 12          # gom "bet" toi da bao nhieu phien thi gop chung
ORDERS = (1, 2, 3, 4)  # Markov bac 1..4
SUF_ORDERS = (5, 6, 7, 8)  # khop duoi chuoi dai
MAX_PERIOD = 14       # tim chu ky 1..14 phien
DECAY = 0.985         # trong so thoi gian (cang moi cang nang)

_TBL = {
    't': 'T', 'tai': 'T', 'tài': 'T', 'taì': 'T', 'big': 'T', 'lon': 'T', 'lớn': 'T',
    'x': 'X', 'xiu': 'X', 'xỉu': 'X', 'xiù': 'X', 'small': 'X', 'nho': 'X', 'nhỏ': 'X',
    't\u00e0i': 'T', 'x\u1ec9u': 'X',
}


def _bo_dau(s):
    """Bo dau tieng Viet: 'Xỉu' -> 'Xiu'."""
    s = _ud.normalize('NFD', s)
    return ''.join(c for c in s if _ud.category(c) != 'Mn')


def chuan_hoa_nhan(v):
    """Doi bat ky kieu ghi nao thanh 'T' hoac 'X'. Khong nhan ra -> None."""
    if v is None:
        return None
    if isinstance(v, bool):
        return None
    s = str(v).strip().lower()
    if not s:
        return None
    if s in _TBL:
        return _TBL[s]
    s2 = _bo_dau(s)
    if s2 in _TBL:
        return _TBL[s2]
    if s2 in ('t', 'tai', 'big'):
        return 'T'
    if s2 in ('x', 'xiu', 'small'):
        return 'X'
    if 'tai' in s2 and 'xiu' not in s2:
        return 'T'
    if 'xiu' in s2:
        return 'X'
    return None


def _as_seq(seq):
    """Chuoi nhan luon o dang str de cat/count nhanh."""
    if seq is None:
        return ''
    if isinstance(seq, str):
        return seq
    return ''.join(chuan_hoa_nhan(x) or 'X' for x in seq)


def chuoi_sang_nhan(s):
    """'TXTX' / 'T T X T' / 'Tài,Xỉu,Tài' -> ['T','X','T']"""
    if s is None:
        return []
    s = str(s).strip()
    if not s:
        return []
    if _re.search(r'[\s,;|/]', s) or _re.search(r'[^TtXx]', s):
        parts = [p for p in _re.split(r'[\s,;|/]+', s) if p]
        out = []
        for p in parts:
            lab = chuan_hoa_nhan(p)
            if lab:
                out.append(lab)
        if out:
            return out
    out = []
    for ch in s.upper():
        if ch == 'T':
            out.append('T')
        elif ch == 'X':
            out.append('X')
    return out


# ------------------------- HOC -------------------------

def build_stats(seq, sums=None):
    """Quet toan bo chuoi da co, dung bang thong ke. Khong nhin tuong lai."""
    seq = _as_seq(seq)
    n = len(seq)
    st = {'n': n}
    if n == 0:
        st.update({'run_last': 0, 'run_next': {}, 'mk': {}, 'cycles': [],
                   'freq': (0, 0), 'freq20': (0, 0), 'freq50': (0, 0),
                   'decay': (0.5, 0.0), 'sum_next': {}})
        return st

    run_at = [1] * n
    for i in range(1, n):
        run_at[i] = run_at[i - 1] + 1 if seq[i] == seq[i - 1] else 1
    st['run_last'] = run_at[-1]

    run_next = {}
    mk = {o: {} for o in ORDERS + SUF_ORDERS}

    for i in range(n - 1):
        r = run_at[i] if run_at[i] < MAX_RUN else MAX_RUN
        k = (seq[i], r)
        cell = run_next.get(k)
        if cell is None:
            cell = run_next[k] = [0, 0]
        cell[0 if seq[i + 1] == 'T' else 1] += 1

        nxt = 0 if seq[i + 1] == 'T' else 1
        for o in ORDERS:
            if i + 1 >= o:
                ctx = seq[i + 1 - o:i + 1]
                m = mk[o].get(ctx)
                if m is None:
                    m = mk[o][ctx] = [0, 0]
                m[nxt] += 1
        for o in SUF_ORDERS:
            if i + 1 >= o:
                ctx = seq[i + 1 - o:i + 1]
                m = mk[o].get(ctx)
                if m is None:
                    m = mk[o][ctx] = [0, 0]
                m[nxt] += 1

    st['run_next'] = run_next
    st['mk'] = mk

    # chu ky: phiên i co giong phiên i-p khong
    tail = min(n, 240)
    cyc = []
    for p in range(1, MAX_PERIOD + 1):
        if n <= p * 3:
            continue
        hit = 0
        tot = 0
        for i in range(max(p, n - tail), n):
            tot += 1
            if seq[i] == seq[i - p]:
                hit += 1
        if tot >= 10:
            cyc.append((p, hit / float(tot)))
    cyc.sort(key=lambda x: -x[1])
    st['cycles'] = cyc

    ct = seq.count('T')
    st['freq'] = (ct, n)
    t20 = seq[-20:]
    t50 = seq[-50:]
    st['freq20'] = (t20.count('T'), len(t20))
    st['freq50'] = (t50.count('T'), len(t50))

    wt = 0.0
    ws = 0.0
    w = 1.0
    for c in reversed(seq):
        ws += w
        if c == 'T':
            wt += w
        w *= DECAY
    st['decay'] = (wt / ws if ws else 0.5, ws)

    sum_next = {}
    if sums and len(sums) == n:
        for i in range(n - 1):
            s = sums[i]
            if s is None:
                continue
            cell = sum_next.get(s)
            if cell is None:
                cell = sum_next[s] = [0, 0]
            cell[0 if seq[i + 1] == 'T' else 1] += 1
    st['sum_next'] = sum_next
    return st


def _ty(cell):
    """[T,X] -> xac suat ra T"""
    tot = cell[0] + cell[1]
    if tot <= 0:
        return 0.5, 0
    return cell[0] / float(tot), tot


def _votes(seq, sums, st):
    """12 bo doan doc lap. Tra ve list (ten, 'T'/'X', do manh 0..1)."""
    v = []
    seq = _as_seq(seq)
    n = len(seq)
    if n < 8:
        return v

    # 1) BET - dang T lien 4 phien thi phien sau giu hay gay
    r = st['run_last'] if st['run_last'] < MAX_RUN else MAX_RUN
    cell = st['run_next'].get((seq[-1], r))
    if cell and (cell[0] + cell[1]) >= 3:
        p, tot = _ty(cell)
        v.append(('bet', 'T' if p >= 0.5 else 'X', abs(p - 0.5) * 2))

    # 2) CHU KY - nhip lap deu (11, 22, 33, ...)
    if st['cycles']:
        for cand in st['cycles'][:3]:
            p_, acc = cand
            if acc >= 0.55 and n > p_:
                v.append(('cycle%d' % p_, seq[-p_], min(1.0, (acc - 0.5) * 4)))
                break

    # 3) MARKOV bac 1..4
    for o in ORDERS:
        if n < o + 3:
            continue
        cell = st['mk'][o].get(seq[-o:])
        if cell and (cell[0] + cell[1]) >= 4:
            p, tot = _ty(cell)
            v.append(('mk%d' % o, 'T' if p >= 0.5 else 'X',
                      abs(p - 0.5) * 2 * min(1.0, tot / 12.0)))

    # 4) KHOP DUOI CHUOI DAI - doan chuoi 5..8 phien giong het qua khu
    for o in (8, 7, 6, 5):
        if n < o + 2:
            continue
        cell = st['mk'][o].get(seq[-o:])
        if cell and (cell[0] + cell[1]) >= 3:
            p, tot = _ty(cell)
            v.append(('suf%d' % o, 'T' if p >= 0.5 else 'X', abs(p - 0.5) * 2))
            break

    # 5) TAN SUAT toan bo / 20 phien / 50 phien
    for name, (t, tot), need in (('freq_all', st['freq'], 40),
                                 ('freq20', st['freq20'], 12),
                                 ('freq50', st['freq50'], 25)):
        if tot >= need:
            p = t / float(tot)
            v.append((name, 'T' if p >= 0.5 else 'X',
                      abs(p - 0.5) * 2 * min(1.0, tot / 80.0)))

    # 6) TAN SUAT CO TRONG SO THOI GIAN - moi gan day nang hon
    p, ws = st['decay']
    if ws > 8:
        v.append(('decay', 'T' if p >= 0.5 else 'X', abs(p - 0.5) * 2))

    # 7) THEO TONG XUC XAC - tong 10 ra gi o phien sau
    if sums and len(sums) == n and sums[-1] is not None:
        cell = st['sum_next'].get(sums[-1])
        if cell and (cell[0] + cell[1]) >= 3:
            p, tot = _ty(cell)
            v.append(('sum', 'T' if p >= 0.5 else 'X',
                      abs(p - 0.5) * 2 * min(1.0, tot / 10.0)))

    return v


def combine(votes, weights=None):
    """Gop phieu co trong so. Tra ve dict hoac None."""
    if not votes:
        return None
    num = 0.0
    den = 0.0
    for name, pred, conf in votes:
        w = 1.0 if not weights else weights.get(name, 0.0)
        if w <= 0:
            continue
        power = w * max(conf, 0.05)
        num += (1.0 if pred == 'T' else -1.0) * power
        den += power
    if den <= 0:
        return None
    score = num / den
    return {
        'pred': 'T' if score >= 0 else 'X',
        'prob': 0.5 + 0.5 * abs(score),
        'score': score,
        'n_votes': len(votes),
    }


def backtest(seq, sums=None, start=None, weights=None, stride=1):
    """Kiem tra kieu 'khong nhin trom': den phien i chi duoc thay 0..i-1."""
    n = len(seq)
    if n < 20:
        return {'hits': 0, 'tot': 0, 'acc': 0.0, 'per': {}}
    if start is None:
        start = max(40, int(n * 0.3))
    per = {}
    hits = 0
    tot = 0
    i = start
    while i < n:
        sub = seq[:i]
        ssum = sums[:i] if sums else None
        st = build_stats(sub, ssum)
        vs = _votes(sub, ssum, st)
        c = combine(vs, weights)
        if c:
            ok = (c['pred'] == seq[i])
            hits += 1 if ok else 0
            tot += 1
            for name, pred, conf in vs:
                cell = per.setdefault(name, [0, 0])
                cell[1] += 1
                if pred == seq[i]:
                    cell[0] += 1
        i += stride
    return {'hits': hits, 'tot': tot, 'acc': (hits / float(tot) if tot else 0.0), 'per': per}


def hoc_trong_so(seq, sums=None, lo=40, hi=None):
    """Hoc trong so tung bo doan tu doan [lo, hi). Bo nao doan dung -> nang phieu."""
    hi = len(seq) if hi is None else hi
    if hi - lo < 25:
        return {}, {'hits': 0, 'tot': 0, 'acc': 0.0, 'per': {}}
    stride = 1 if (hi - lo) <= 1500 else 2
    res = backtest(seq[:hi], (sums[:hi] if sums else None), start=lo, stride=stride)
    w = {}
    for name, (h, t) in res['per'].items():
        if t >= 8:
            acc = h / float(t)
            w[name] = max(0.0, acc - 0.5) + 0.02
    return w, res


def du_doan(seq, sums=None, weights=None):
    """Du doan phien tiep theo tu chuoi da co."""
    seq = _as_seq(seq)
    st = build_stats(seq, sums)
    vs = _votes(seq, sums, st)
    c = combine(vs, weights)
    if not c:
        t = seq.count('T')
        p = (t / float(len(seq))) if seq else 0.5
        c = {'pred': 'T' if p >= 0.5 else 'X', 'prob': max(p, 1 - p),
             'score': (p - 0.5) * 2, 'n_votes': 0}
    c['votes'] = vs
    c['run_len'] = st['run_last']
    c['top_cycles'] = st['cycles'][:3]
    return c


def tom_tat(seq, sums=None):
    """In ra cac cau/manh dang manh nhat tim duoc trong du lieu."""
    out = []
    seq = _as_seq(seq)
    n = len(seq)
    if n < 30:
        return out
    st = build_stats(seq, sums)

    best = []
    for k, cell in st['run_next'].items():
        lab, rl = k
        tot = cell[0] + cell[1]
        if tot >= 8:
            p, _ = _ty(cell)
            best.append((abs(p - 0.5), "Bet %s x%d -> %s (%.1f%%, %d lan)" % (
                lab, rl, 'giu' if (p >= 0.5) == (lab == 'T') else 'gay',
                (p if p >= 0.5 else 1 - p) * 100, tot)))
    best.sort(key=lambda x: -x[0])
    out += [b[1] for b in best[:3]]

    for p_, acc in st['cycles'][:2]:
        if acc >= 0.6:
            out.append("Chu ky %d phien: khop %.1f%%" % (p_, acc * 100))

    mk_best = []
    for o in ORDERS:
        for ctx, cell in st['mk'][o].items():
            tot = cell[0] + cell[1]
            if tot >= 6:
                p, _ = _ty(cell)
                mk_best.append((abs(p - 0.5) * min(1.0, tot / 10.0),
                                "Markov%d '%s' -> %s (%.1f%%, %d lan)" % (
                                    o, ctx, 'T' if p >= 0.5 else 'X',
                                    max(p, 1 - p) * 100, tot)))
    mk_best.sort(key=lambda x: -x[0])
    out += [b[1] for b in mk_best[:3]]

    if sums and len(sums) == n:
        sb = []
        for s, cell in st['sum_next'].items():
            tot = cell[0] + cell[1]
            if tot >= 8:
                p, _ = _ty(cell)
                sb.append((abs(p - 0.5), "Tong %d -> %s (%.1f%%, %d lan)" % (
                    s, 'T' if p >= 0.5 else 'X', max(p, 1 - p) * 100, tot)))
        sb.sort(key=lambda x: -x[0])
        out += [b[1] for b in sb[:2]]

    return out


def predict(history=None, sums=None, weights=None):
    """
    Du doan phien tiep theo.
      history: list ['T','X',...] hoac chuoi "TXTX" / "Tai,Xiu" (mac dinh = du lieu da hoc)
      sums   : list tong xuc xac tung phien (tuy chon)
    """
    if history is None:
        seq = HISTORY
        ssum = SUMS
    else:
        seq = chuoi_sang_nhan(history) if not isinstance(history, (list, tuple)) else history
        ssum = sums
    seq = _as_seq(seq)
    if not seq:
        return {'pred': 'T', 'prob': 0.5, 'conf': 0.0, 'score': 0.0,
                'run_len': 0, 'top_cycles': [], 'votes': []}
    w = WEIGHTS if weights is None else weights
    d = du_doan(seq, ssum, w)
    d['conf'] = min(1.0, abs(d['score']))
    return d


def _fetch(url, timeout=15):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Linux; Android 12; Termux) AppleWebKit/537.36 Chrome/120 Mobile',
        'Accept': 'application/json,text/plain,*/*'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    try:
        return raw.decode('utf-8')
    except Exception:
        return raw.decode('latin-1')


def _parse_items(items):
    res = []
    for d in items:
        if not isinstance(d, dict):
            continue
        cau = None
        for k in ('cau', 'cau_', 'pattern', 'history', 'chuoi', 'lich_su'):
            v = d.get(k)
            if isinstance(v, str) and len(chuoi_sang_nhan(v)) >= 5:
                cau = v
                break
        if cau:
            for lab in chuoi_sang_nhan(cau):
                res.append({'r': lab, 's': None})
            continue
        lab = None
        for k in ('ket_qua', 'ketqua', 'result', 'kq', 'tx', 'outcome', 'value', 'label'):
            if k in d:
                lab = chuan_hoa_nhan(d[k])
                if lab:
                    break
        ds = [d.get(k) for k in ('xuc_xac1', 'xuc_xac2', 'xuc_xac3')]
        tong = None
        if all(isinstance(x, (int, float)) for x in ds):
            tong = int(sum(ds))
            if lab is None:
                lab = 'T' if tong >= 11 else 'X'
        if lab is None:
            continue
        if tong is None:
            t = d.get('tong') if d.get('tong') is not None else d.get('sum')
            if isinstance(t, (int, float)):
                tong = int(t)
        res.append({'r': lab, 's': tong})
    return res


def _parse(raw):
    txt = (raw or '').strip()
    data = None
    try:
        data = json.loads(txt)
    except Exception:
        import re as _r
        m = _r.search(r'[\[{].*[\]}]', txt, _r.S)
        if m:
            try:
                data = json.loads(m.group(0))
            except Exception:
                data = None
    if data is None:
        return []
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return []
    flat = []
    for d in data:
        if isinstance(d, list):
            flat.extend(d)
        else:
            flat.append(d)
    return _parse_items(flat)


def main():
    argv = sys.argv[1:]
    api = None
    hist = None
    report = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--api' and i + 1 < len(argv):
            api = argv[i + 1]
            i += 2
            continue
        if a == '--history' and i + 1 < len(argv):
            hist = argv[i + 1]
            i += 2
            continue
        if a == '--report':
            report = True
            i += 1
            continue
        if a in ('-h', '--help'):
            print(__doc__)
            return
        i += 1

    seq = HISTORY
    ssum = SUMS
    nguon = 'du lieu da hoc (%d phien)' % len(HISTORY)

    if api:
        try:
            recs = _parse(_fetch(api))
            if recs:
                recs = recs[-80:]
                seq = ''.join(r['r'] for r in recs)
                ssum = [r['s'] for r in recs]
                if not any(x is not None for x in ssum):
                    ssum = None
                nguon = 'API, %d phien moi nhat' % len(recs)
                print('Da keo %d phien tu API.' % len(recs))
                print('Duoi cau moi nhat: %s' % seq[-14:])
            else:
                print('API khong tra ve phien nao doc duoc -> dung du lieu da hoc.')
        except Exception as e:
            print('Khong keo duoc API (%s) -> dung du lieu da hoc.' % str(e)[:60])

    if hist:
        seq = chuoi_sang_nhan(hist)
        ssum = None
        nguon = 'chuoi nhap tay (%d phien)' % len(seq)

    if not seq:
        print('Khong co du lieu.')
        return

    d = predict(seq, ssum)
    print('')
    print('=' * 56)
    print(' Nguon du lieu : %s' % nguon)
    print(' So phien      : %d' % len(seq))
    print(' Dang chay bet : %d phien' % d['run_len'])
    print('-' * 56)
    print(' DU DOAN PHIEN TIEP: %s' % ('TAI' if d['pred'] == 'T' else 'XIU'))
    print(' Xac suat          : %.1f%%' % (d['prob'] * 100))
    print(' Do tin cay        : %.0f%%' % (d['conf'] * 100))
    if META.get('hold'):
        print(' Ngoai mau luc hoc : %.1f%%' % META['hold'])
    print('=' * 56)

    if len(seq) < 30:
        print(' [!] Chi co %d phien - qua it de doan. Can it nhat 30-50 phien.' % len(seq))

    if report:
        print('')
        print(' Phieu bau tung bo doan:')
        if not d['votes']:
            print('   (khong du du lieu)')
        for name, pred, conf in d['votes']:
            print('   %-10s -> %-4s  manh %.0f%%' % (
                name, 'TAI' if pred == 'T' else 'XIU', conf * 100))
        if d['top_cycles']:
            print('')
            print(' Chu ky manh nhat trong du lieu:')
            for p_, acc in d['top_cycles']:
                print('   %d phien - khop %.1f%%' % (p_, acc * 100))
    print('')


if __name__ == '__main__':
    main()

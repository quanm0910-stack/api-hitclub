#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================
   THUẬT TOÁN DỰ ĐOÁN BY JOYBOY        -  v5  "BMA + KIỂM ĐỊNH"
=====================================================================
"""

from __future__ import print_function

import argparse
import base64
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.request
import zlib

# =====================================================================
# ==================== ENGINE-CORE-BEGIN ==============================
# =====================================================================
T = "T"
X = "X"
TEN_NHAN = {"T": "TÀI", "X": "XỈU"}


def chuan_hoa(v):
    """Chuẩn hoá mọi kiểu dữ liệu về 'T' hoặc 'X'. Không nhận ra -> None."""
    if v is None:
        return None
    if isinstance(v, bool):
        return T if v else X
    if isinstance(v, (int, float)):
        try:
            n = int(v)
        except Exception:
            return None
        if n == 1:
            return T
        if n == 0:
            return X
        return None
    s = str(v).strip().upper()
    if not s:
        return None
    s2 = s.replace("À", "A").replace("Ỉ", "I").replace("Ị", "I").replace("Ì", "I")
    if s2 in ("T", "TAI", "BIG", "1", "TRUE", "TAI.", "TAIXIU"):
        return T
    if s2 in ("X", "XIU", "SMALL", "0", "FALSE", "X."):
        return X
    if "TAI" in s2 and "XIU" not in s2:
        return T
    if "XIU" in s2:
        return X
    return None


def _lap(c, a=1.0):
    """Laplace: (đúng + a) / (tổng + 2a) - kéo về 0.5 khi ít mẫu."""
    n = c[0] + c[1]
    if n <= 0:
        return 0.5
    return (c[0] + a) / (n + 2.0 * a)


def _chuan_p(p):
    if p < 0.02:
        return 0.02
    if p > 0.98:
        return 0.98
    return p


class Bo(object):
    """Bộ đoán cơ sở."""

    ten = "?"

    def __init__(self):
        self.n = 0
        self.lan = 0
        self.dung = 0
        self.ll = 0.6931471805599453

    def cap_nhat(self, lab, tong):
        self.n += 1

    def doan(self):
        """Trả về (p_T, so_mau) hoặc None nếu chưa đủ căn cứ."""
        return None


class BoBet(Bo):
    ten = "bệt (theo độ dài chuỗi)"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.g = [0.0, 0.0]
        self.run = 0
        self.last = None

    def cap_nhat(self, lab, tong):
        if self.last is not None:
            k = self.run if self.run < 20 else 20
            c = self.d.get(k)
            if c is None:
                c = self.d[k] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
            self.g[0 if lab == T else 1] += 1.0
        if lab == self.last:
            self.run += 1
        else:
            self.last = lab
            self.run = 1
        self.n += 1

    def doan(self):
        if self.last is None or self.n < 12:
            return None
        k = self.run if self.run < 20 else 20
        c = self.d.get(k)
        if c is None or c[0] + c[1] < 4:
            return (_lap(self.g), self.g[0] + self.g[1])
        return (_lap(c), c[0] + c[1])


class BoDao(Bo):
    """Bẻ cầu: đánh ngược lại bệt (dùng khi site hay bẻ)."""

    ten = "bẻ cầu (nghịch bệt)"

    def __init__(self):
        Bo.__init__(self)
        self.b = BoBet()

    def cap_nhat(self, lab, tong):
        self.b.cap_nhat(lab, tong)
        self.n += 1

    def doan(self):
        r = self.b.doan()
        if r is None:
            return None
        return (1.0 - r[0], r[1])


class BoHazard(Bo):
    ten = "nguy cơ gãy bệt (survival)"

    def __init__(self):
        Bo.__init__(self)
        self.dem = {}
        self.run = 0
        self.last = None

    def cap_nhat(self, lab, tong):
        if self.last is None:
            self.last = lab
            self.run = 1
        elif lab == self.last:
            self.run += 1
        else:
            L = self.run if self.run < 15 else 15
            self.dem[L] = self.dem.get(L, 0) + 1
            self.last = lab
            self.run = 1
        self.n += 1

    def doan(self):
        if self.last is None or self.n < 30:
            return None
        L = self.run if self.run < 15 else 15
        ge = 0.0
        gt = 0.0
        for l, c in self.dem.items():
            if l >= L:
                ge += c
            if l >= L + 1:
                gt += c
        if ge < 6:
            return None
        pc = (gt + 0.7) / (ge + 1.4)
        pc = _chuan_p(pc)
        p = pc if self.last == T else 1.0 - pc
        return (p, ge)


class BoNhip(Bo):
    ten = "nhịp đảo 1-1..6-6"

    def __init__(self):
        Bo.__init__(self)
        self.h = []

    def cap_nhat(self, lab, tong):
        self.h.append(lab)
        if len(self.h) > 90:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        h = self.h
        if len(h) < 14:
            return None
        best = (0.0, 0, 0)
        for k in range(1, 7):
            w = 4 * k
            if len(h) < w + 1:
                continue
            seg = h[-w:]
            dau = seg[0]
            ok = 0
            for i in range(w):
                j = i // k
                mong = dau if (j % 2 == 0) else (X if dau == T else T)
                if seg[i] == mong:
                    ok += 1
            sc = ok / float(w)
            if sc > best[0]:
                best = (sc, k, w)
        sc, k, w = best
        if k == 0 or sc < 0.85:
            return None
        dau = h[-w]
        j = w // k
        nxt = dau if (j % 2 == 0) else (X if dau == T else T)
        p = 0.5 + (sc - 0.5) * 1.05
        if p > 0.97:
            p = 0.97
        return (p if nxt == T else 1.0 - p, w)


class BoChuKy(Bo):
    ten = "chu kỳ tự tìm (1..20)"

    def __init__(self):
        Bo.__init__(self)
        self.h = []

    def cap_nhat(self, lab, tong):
        self.h.append(lab)
        if len(self.h) > 320:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        h = self.h
        m = len(h)
        if m < 30:
            return None
        best = (0.0, 0, 0)
        for q in range(1, 21):
            w = min(m, max(3 * q + 6, 4 * q))
            if w - q < 8:
                continue
            seg = h[-w:]
            ok = 0
            for i in range(q, w):
                if seg[i] == seg[i - q]:
                    ok += 1
            sc = ok / float(w - q)
            if sc > best[0]:
                best = (sc, q, w - q)
        sc, q, cnt = best
        if q == 0 or sc < 0.72 or cnt < 10:
            return None
        nxt = h[-q]
        p = 0.5 + (sc - 0.5)
        if p > 0.96:
            p = 0.96
        if p < 0.54:
            return None
        return (p if nxt == T else 1.0 - p, cnt)


class BoMarkov(Bo):
    def __init__(self, bac):
        Bo.__init__(self)
        self.bac = bac
        self.ten = "markov bậc %d" % bac
        self.d = {}
        self.g = [0.0, 0.0]
        self.h = []

    def cap_nhat(self, lab, tong):
        self.g[0 if lab == T else 1] += 1.0
        self.h.append(lab)
        if len(self.h) > self.bac + 1:
            key = tuple(self.h[-self.bac - 1:-1])
            c = self.d.get(key)
            if c is None:
                c = self.d[key] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        if len(self.h) > 400:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        if len(self.h) < self.bac:
            return None
        key = tuple(self.h[-self.bac:])
        c = self.d.get(key)
        if c is None or (c[0] + c[1]) < 3.0:
            return (_lap(self.g), self.g[0] + self.g[1])
        return (_lap(c), c[0] + c[1])


class BoMarkovNoi(Bo):
    """Nội suy bậc 1..4, bậc cao ít mẫu thì tự lùi về bậc thấp."""

    ten = "markov nội suy 1-4"

    def __init__(self):
        Bo.__init__(self)
        self.d = [None, {}, {}, {}, {}]
        self.h = []

    def cap_nhat(self, lab, tong):
        self.h.append(lab)
        m = len(self.h)
        for k in range(1, 5):
            if m >= k + 1:
                key = tuple(self.h[m - k - 1:m - 1])
                c = self.d[k].get(key)
                if c is None:
                    c = self.d[k][key] = [0.0, 0.0]
                c[0 if lab == T else 1] += 1.0
        if m > 400:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        m = len(self.h)
        if m < 6:
            return None
        p = 0.5
        wsum = 0.0
        for k in range(1, 5):
            if m < k:
                continue
            key = tuple(self.h[m - k:])
            c = self.d[k].get(key)
            if not c:
                continue
            n = c[0] + c[1]
            if n < 2:
                continue
            w = (n ** 0.85) * (1.6 ** k)
            p = (p * wsum + _lap(c) * w) / (wsum + w)
            wsum += w
        if wsum <= 0:
            return None
        return (p, wsum)


class BoDuoiChuoi(Bo):
    ten = "khớp đuôi chuỗi 4-16"

    KMAX = 16

    def __init__(self):
        Bo.__init__(self)
        self.bang = [None] + [dict() for _ in range(self.KMAX)]
        self.h = []
        self.g = [0.0, 0.0]

    def cap_nhat(self, lab, tong):
        self.h.append(lab)
        m = len(self.h)
        self.g[0 if lab == T else 1] += 1.0
        for k in range(3, min(self.KMAX, m - 1) + 1):
            key = tuple(self.h[m - k - 1:m - 1])
            c = self.bang[k].get(key)
            if c is None:
                c = self.bang[k][key] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        if m > 1200:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        m = len(self.h)
        if m < 6:
            return None
        for k in range(min(self.KMAX, m), 3, -1):
            key = tuple(self.h[m - k:])
            c = self.bang[k].get(key)
            if c is not None and (c[0] + c[1]) >= 2.0:
                return (_lap(c), c[0] + c[1])
        return (_lap(self.g), self.g[0] + self.g[1])


class BoMauLap(Bo):
    ten = "khớp đuôi đa tầng 2-9"

    def __init__(self):
        Bo.__init__(self)
        self.d = [None, None] + [dict() for _ in range(2, 10)]
        self.h = []
        self.g = [0.0, 0.0]

    def cap_nhat(self, lab, tong):
        self.h.append(lab)
        m = len(self.h)
        self.g[0 if lab == T else 1] += 1.0
        for k in range(2, 10):
            if m >= k + 1:
                key = tuple(self.h[m - k - 1:m - 1])
                c = self.d[k].get(key)
                if c is None:
                    c = self.d[k][key] = [0.0, 0.0]
                c[0 if lab == T else 1] += 1.0
        if m > 800:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        m = len(self.h)
        if m < 8:
            return None
        t = 0.0
        x = 0.0
        wsum = 0.0
        for k in range(2, 10):
            if m < k:
                continue
            key = tuple(self.h[m - k:])
            c = self.d[k].get(key)
            if not c:
                continue
            n = c[0] + c[1]
            if n < 2:
                continue
            w = (n ** 0.5) * (1.25 ** k)
            t += w * _lap(c)
            x += w
            wsum += w
        if wsum <= 0:
            return (0.5, 0)
        return (t / wsum, wsum)


class BoTanSuat(Bo):
    def __init__(self, cua_so=None):
        Bo.__init__(self)
        self.w = cua_so
        self.ten = "tần suất %s" % ("toàn bộ" if cua_so is None else str(cua_so) + " phiên")
        self.h = []
        self.g = [0.0, 0.0]

    def cap_nhat(self, lab, tong):
        self.h.append(lab)
        self.g[0 if lab == T else 1] += 1.0
        if self.w is not None and len(self.h) > self.w:
            self.h.pop(0)
        self.n += 1

    def doan(self):
        if self.w is None:
            if self.n < 25:
                return None
            return (_lap(self.g), self.g[0] + self.g[1])
        if len(self.h) < max(8, self.w // 2):
            return None
        c = [0.0, 0.0]
        for lab in self.h:
            c[0 if lab == T else 1] += 1.0
        return (_lap(c), c[0] + c[1])


class BoThoiGian(Bo):
    ten = "tần suất có trọng số thời gian"

    def __init__(self, alpha=0.03):
        Bo.__init__(self)
        self.a = alpha
        self.c = [1.0, 1.0]

    def cap_nhat(self, lab, tong):
        self.c[0] *= (1.0 - self.a)
        self.c[1] *= (1.0 - self.a)
        self.c[0 if lab == T else 1] += 1.0
        self.n += 1

    def doan(self):
        if self.n < 25:
            return None
        return (_lap(self.c), self.c[0] + self.c[1])


class BoTong(Bo):
    ten = "theo tổng xúc xắc (chính xác)"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.last = None

    def cap_nhat(self, lab, tong):
        if self.last is not None:
            c = self.d.get(self.last)
            if c is None:
                c = self.d[self.last] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        self.last = tong if tong is not None else None
        self.n += 1

    def doan(self):
        if self.last is None:
            return None
        c = self.d.get(self.last)
        if c is None or (c[0] + c[1]) < 4.0:
            return None
        return (_lap(c), c[0] + c[1])


class BoTongNhom(Bo):
    ten = "theo nhóm tổng (3-7 / 8-13 / 14-18)"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.last = None

    @staticmethod
    def nhom(t):
        if t is None:
            return None
        if t <= 7:
            return 0
        if t <= 13:
            return 1
        return 2

    def cap_nhat(self, lab, tong):
        if self.last is not None:
            c = self.d.get(self.last)
            if c is None:
                c = self.d[self.last] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        self.last = self.nhom(tong)
        self.n += 1

    def doan(self):
        if self.last is None:
            return None
        c = self.d.get(self.last)
        if c is None or (c[0] + c[1]) < 4.0:
            return None
        return (_lap(c), c[0] + c[1])


class BoChanLe(Bo):
    ten = "theo tổng chẵn / lẻ"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.last = None

    def cap_nhat(self, lab, tong):
        if self.last is not None:
            c = self.d.get(self.last)
            if c is None:
                c = self.d[self.last] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        self.last = None if tong is None else (tong % 2)
        self.n += 1

    def doan(self):
        if self.last is None:
            return None
        c = self.d.get(self.last)
        if c is None or (c[0] + c[1]) < 6.0:
            return None
        return (_lap(c), c[0] + c[1])


class BoTongHuong(Bo):
    ten = "theo hướng tăng / giảm của tổng"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.truoc = None
        self.last = None

    def cap_nhat(self, lab, tong):
        if self.last is not None:
            c = self.d.get(self.last)
            if c is None:
                c = self.d[self.last] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        if tong is None or self.truoc is None:
            self.last = None
        else:
            self.last = 1 if tong > self.truoc else (0 if tong < self.truoc else 2)
        self.truoc = tong
        self.n += 1

    def doan(self):
        if self.last is None:
            return None
        c = self.d.get(self.last)
        if c is None or (c[0] + c[1]) < 6.0:
            return None
        return (_lap(c), c[0] + c[1])


class BoKetHop(Bo):
    ten = "kết quả trước + nhóm tổng"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.last = None

    def cap_nhat(self, lab, tong):
        if self.last is not None:
            c = self.d.get(self.last)
            if c is None:
                c = self.d[self.last] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        nhom = BoTongNhom.nhom(tong)
        self.last = None if nhom is None else (lab, nhom)
        self.n += 1

    def doan(self):
        if self.last is None:
            return None
        c = self.d.get(self.last)
        if c is None or (c[0] + c[1]) < 5.0:
            return None
        return (_lap(c), c[0] + c[1])


class BoBaXucXac(Bo):
    """Nhìn bộ ba xúc xắc: có bão / có đôi / toàn khác -> phiên sau ra gì."""

    ten = "bộ ba xúc xắc (bão / đôi / khác)"

    def __init__(self):
        Bo.__init__(self)
        self.d = {}
        self.last = None

    @staticmethod
    def loai(x1, x2, x3):
        if x1 is None or x2 is None or x3 is None:
            return None
        s = set((x1, x2, x3))
        if len(s) == 1:
            return 0
        if len(s) == 2:
            return 1
        return 2

    def cap_nhat(self, lab, tong, xx=None):
        if self.last is not None:
            c = self.d.get(self.last)
            if c is None:
                c = self.d[self.last] = [0.0, 0.0]
            c[0 if lab == T else 1] += 1.0
        if xx is not None:
            self.last = self.loai(xx[0], xx[1], xx[2])
        else:
            self.last = None
        self.n += 1

    def doan(self):
        if self.last is None:
            return None
        c = self.d.get(self.last)
        if c is None or (c[0] + c[1]) < 6.0:
            return None
        return (_lap(c), c[0] + c[1])


class MoHinh(object):
    """Trung bình hoá mô hình theo trọng số log-loss (BMA)."""

    def __init__(self, alpha=0.05):
        self.alpha = alpha
        self.boa = [
            BoBet(), BoDao(), BoHazard(), BoNhip(), BoChuKy(),
            BoMarkov(1), BoMarkov(2), BoMarkov(3), BoMarkov(4), BoMarkovNoi(),
            BoDuoiChuoi(), BoMauLap(),
            BoTanSuat(10), BoTanSuat(20), BoTanSuat(50), BoTanSuat(100),
            BoTanSuat(None), BoThoiGian(),
            BoTong(), BoTongNhom(), BoChanLe(), BoTongHuong(), BoKetHop(),
            BoBaXucXac(),
        ]
        self.lan = 0
        self.dung = 0
        self.buckets = {}
        self.lich_su = []
        self.tong = []
        self.xx = []
        self.ds_cuoi = []
        self.p_cuoi = 0.5

    def _thu(self):
        out = []
        for b in self.boa:
            r = b.doan()
            if r is None:
                continue
            p, n = r
            if n is None or n < 3:
                continue
            out.append((b, _chuan_p(p), n))
        return out

    def _trong_so(self, b):
        """Bộ nào tệ hơn đồng xu -> 0 phiếu. Tốt hơn -> nặng theo bình phương."""
        if b.lan < 8:
            return 0.0
        e = 0.6931471805599453 - b.ll
        if e <= 0.0005:
            return 0.0
        sh = b.lan / (b.lan + 25.0)
        return sh * (e ** 1.5)

    def _hop(self, ds):
        """Gộp phiếu trong không gian log-odds: bộ tự tin + giỏi thì át bộ yếu."""
        if not ds:
            return 0.5, []
        chi_tiet = []
        for b, p, n in ds:
            w = self._trong_so(b)
            chi_tiet.append({
                "ten": b.ten, "p": p, "n": n, "w": w,
                "lan": b.lan,
                "acc": (b.dung / float(b.lan)) if b.lan else 0.0,
            })
        wmax = 0.0
        for d in chi_tiet:
            if d["w"] > wmax:
                wmax = d["w"]
        if wmax <= 1e-12:
            return 0.5, chi_tiet
        nguong = 0.08 * wmax
        tongw = 0.0
        tongl = 0.0
        for d in chi_tiet:
            if d["w"] < nguong:
                continue
            pt = d["p"]
            if pt < 0.02:
                pt = 0.02
            if pt > 0.98:
                pt = 0.98
            lo = math.log(pt / (1.0 - pt))
            if lo > 3.6:
                lo = 3.6
            if lo < -3.6:
                lo = -3.6
            tongl += d["w"] * lo
            tongw += d["w"]
        if tongw <= 1e-12:
            return 0.5, chi_tiet
        lo = tongl / tongw
        lo = lo * 0.90
        p = 1.0 / (1.0 + math.exp(-lo))
        return _chuan_p(p), chi_tiet

    def _cham_tap_the(self, p, lab):
        if abs(p - 0.5) <= 1e-9:
            return
        self.lan += 1
        hit = 1 if ((p >= 0.5) == (lab == T)) else 0
        self.dung += hit
        bk = int(abs(p - 0.5) * 2.0 * 10.0)
        if bk > 9:
            bk = 9
        e = self.buckets.get(bk)
        if e is None:
            e = self.buckets[bk] = [0, 0]
        e[0] += hit
        e[1] += 1

    def hoc(self, labels, tongs=None, xx=None, danh_gia_tu=0, danh_gia=True):
        return self.hoc_day_du(labels, tongs, xx, danh_gia_tu, danh_gia)

    def hoc_day_du(self, labels, tongs=None, xx=None, danh_gia_tu=0, danh_gia=True):
        labels = [l for l in labels if l == T or l == X]
        n = len(labels)
        if tongs is None:
            tongs = [None] * n
        tongs = list(tongs) + [None] * max(0, n - len(tongs))
        xx = list(xx) if xx else [None] * n
        xx = xx + [None] * max(0, n - len(xx))

        for i, lab in enumerate(labels):
            ds = self._thu() if i >= 12 else []
            if danh_gia and i > danh_gia_tu + 12:
                p, _ = self._hop(ds)
                self._cham_tap_the(p, lab)
                for bb, pv, nv in ds:
                    if nv < 6:
                        continue
                    ok = (pv >= 0.5) == (lab == T)
                    bb.lan += 1
                    if ok:
                        bb.dung += 1
                    l = -math.log(pv if lab == T else (1.0 - pv))
                    if l > 4.5:
                        l = 4.5
                    bb.ll += self.alpha * (l - bb.ll)
            for bb in self.boa:
                if isinstance(bb, BoBaXucXac):
                    bb.cap_nhat(lab, tongs[i], xx[i])
                else:
                    bb.cap_nhat(lab, tongs[i])

        self.lich_su = labels
        self.tong = tongs
        self.xx = xx
        return self

    def do_tin_cay(self, conf):
        """Mức tin cậy này trong quá khứ thắng thật bao nhiêu %."""
        bk = int(conf * 10.0)
        if bk > 9:
            bk = 9
        tong = 0
        hit = 0
        for rong in (1, 2, 3, 5, 9):
            hit = 0
            tong = 0
            for k in range(max(0, bk - rong), min(9, bk + rong) + 1):
                e = self.buckets.get(k)
                if e:
                    hit += e[0]
                    tong += e[1]
            if tong >= 40:
                return (hit / float(tong), tong, False)
        if tong >= 30:
            return (hit / float(tong), tong, False)
        if self.lan >= 25:
            return (self.dung / float(self.lan), self.lan, True)
        return (None, tong, False)

    def du_doan(self):
        ds = self._thu()
        p, chi_tiet = self._hop(ds)
        chi_tiet.sort(key=lambda d: -d["w"])
        conf = abs(p - 0.5) * 2.0
        ty_le, n_bucket, tho = self.do_tin_cay(conf)

        trang_thai = "bo"
        if conf < 0.06:
            quyet = "BỎ  (chưa bộ nào có lợi thế so với đồng xu)"
            muc = 0
            trang_thai = "bo"
        elif ty_le is None:
            quyet = "CHƯA ĐỦ DỮ LIỆU - dự đoán chỉ để tham khảo, đừng đánh"
            muc = 0
            trang_thai = "thieu"
        else:
            nguong = 0.550 if tho else 0.530
            if ty_le < nguong:
                quyet = "BỎ  (mức tin cậy này thực tế chỉ thắng %.1f%% - không đủ bù phí)" % (ty_le * 100.0)
                muc = 0
                trang_thai = "bo"
            else:
                muc = 1
                if ty_le >= 0.560:
                    muc = 2
                if ty_le >= 0.600:
                    muc = 3
                if ty_le >= 0.650:
                    muc = 4
                trang_thai = "danh"
                if tho:
                    quyet = "ĐÁNH mức %d  (ước lượng thô từ %d lần đoán)" % (muc, n_bucket)
                else:
                    quyet = "ĐÁNH mức %d" % muc

        self.ds_cuoi = chi_tiet
        self.p_cuoi = p
        return {
            "p": p,
            "nhan": T if p >= 0.5 else X,
            "tin_cay": conf,
            "ty_le_that": ty_le,
            "n_bucket": n_bucket,
            "quyet_dinh": quyet,
            "muc": muc,
            "trang_thai": trang_thai,
            "chi_tiet": chi_tiet,
        }

    def bang_bo(self):
        rows = []
        for b in self.boa:
            rows.append({
                "ten": b.ten,
                "lan": b.lan,
                "acc": (b.dung / float(b.lan)) if b.lan else 0.0,
                "ll": b.ll,
                "w": self._trong_so(b),
            })
        rows.sort(key=lambda r: (-r["w"], -r["acc"]))
        return rows

    def ty_le(self):
        if not self.lan:
            return None
        return self.dung / float(self.lan)
# =====================================================================
# ===================== ENGINE-CORE-END ===============================
# =====================================================================


def http_json(url, headers=None, timeout=20, thu_lai=2):
    hd = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    }
    if headers:
        hd.update(headers)
    loi = None
    for _ in range(thu_lai + 1):
        try:
            req = urllib.request.Request(url, headers=hd)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", "replace")
            return json.loads(raw), raw
        except Exception as e:
            loi = e
            time.sleep(1.5)
    raise loi if loi else RuntimeError("khong goi duoc API")


def _khoa(s):
    return "".join(ch for ch in str(s).lower().replace("_", "").replace("-", "").replace(" ", "").replace(".", ""))


KHOA_KQ = ("ketqua", "ketqua1", "result", "kq", "taixiu", "tx", "outcome", "label", "giatri", "value", "kqphien")
KHOA_TONG = ("tong", "sum", "total", "tongdiem", "diem", "score", "tongxucxac", "totalpoint")
KHOA_ID = ("phien", "id", "session", "sessionid", "maphien", "issue", "ky", "qihao", "period", "roundid")


def _walk(o):
    yield o
    if isinstance(o, dict):
        for v in o.values():
            for z in _walk(v):
                yield z
    elif isinstance(o, list):
        for v in o:
            for z in _walk(v):
                yield z


def doc_phien(obj):
    """Bóc mọi phiên có thể có trong JSON trả về. Trả list dict {id,kq,tong,xx}."""
    ra = []
    for node in _walk(obj):
        if not isinstance(node, dict):
            continue
        m = {}
        for k, v in node.items():
            m[_khoa(k)] = v
        kq = None
        for key in KHOA_KQ:
            if key in m:
                kq = chuan_hoa(m[key])
                if kq:
                    break
        if kq is None:
            continue
        tong = None
        for key in KHOA_TONG:
            if key in m:
                try:
                    tong = int(float(m[key]))
                    break
                except Exception:
                    pass
        pid = None
        for key in KHOA_ID:
            if key in m:
                pid = m[key]
                break
        xx = []
        for kk in ("xucxac1", "xucxac2", "xucxac3", "dice1", "dice2", "dice3", "x1", "x2", "x3"):
            if kk in m:
                try:
                    xx.append(int(float(m[kk])))
                except Exception:
                    pass
        if tong is None and len(xx) == 3:
            tong = sum(xx)
        ra.append({"id": pid, "kq": kq, "tong": tong, "xx": xx if len(xx) == 3 else None})
    out = []
    for r in ra:
        if out and out[-1]["id"] is not None and r["id"] == out[-1]["id"]:
            continue
        if out and out[-1]["id"] is None and r["id"] is None and out[-1]["kq"] == r["kq"] and out[-1]["tong"] == r["tong"]:
            continue
        out.append(r)
    return out


def parse_chuoi(s):
    """'T X T T X' hoặc 'TXTTX' -> ['T','T','X','T','T']"""
    out = []
    for ch in str(s).upper():
        if ch == "T":
            out.append(T)
        elif ch == "X":
            out.append(X)
    return out


def main():
    ap = argparse.ArgumentParser(description="THUAT TOAN DU DOAN BY JOYBOY v5")
    ap.add_argument("--history", help='chuoi lich su, vd "T X T T X"')
    a = ap.parse_args()
    if a.history:
        lb = parse_chuoi(a.history)
        m = MoHinh()
        m.hoc_day_du(lb, None, None, 0)
        print(json.dumps(m.du_doan(), ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()

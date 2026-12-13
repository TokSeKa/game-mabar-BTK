"""Mesin catur kecil untuk game Catur: papan, langkah sah (rokade, en passant, promosi), skak, notasi SAN, Catur960,
penilaian posisi, dan pencarian minimax alfa-beta untuk bot.

Papan = string 64 huruf, indeks = baris × 8 + kolom (a1 = 0, h8 = 63). Bidak putih huruf besar (PNBRQK), hitam huruf kecil,
kotak kosong ".". Langkah ditulis gaya UCI: "e2e4", "e7e8q". Rokade catur biasa = raja jalan dua kotak ("e1g1"); di
Catur960 rokade ditulis raja "memakan" bentengnya sendiri ("b1a1"), seperti konvensi UCI_Chess960.
"""

from __future__ import annotations

from typing import Any

AWAL = "RNBQKBNR" + "P" * 8 + "." * 32 + "p" * 8 + "rnbqkbnr"
NILAI = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9, "k": 0}
KUDA = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
RAJA = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
LURUS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
SERONG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def kotak(i: int) -> str:
    return "abcdefgh"[i % 8] + str(i // 8 + 1)


def indeks(k: str) -> int:
    return (int(k[1]) - 1) * 8 + "abcdefgh".index(k[0])


def warna(c: str) -> str | None:
    if c == ".":
        return None
    return "w" if c.isupper() else "b"


BENTENG_STANDAR = {"K": 7, "Q": 0, "k": 63, "q": 56}
_KUDA_960 = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]


def susunan_960(n: int) -> str:
    """Baris belakang putih Catur960 nomor n (0–959, penomoran Scharnagl; 518 = susunan catur biasa)."""
    if not 0 <= n < 960:
        raise ValueError("nomor 960 harus 0–959")
    baris = [""] * 8
    n, g1 = divmod(n, 4)
    baris[g1 * 2 + 1] = "B"                   # gajah kotak terang: b, d, f, h
    n, g2 = divmod(n, 4)
    baris[g2 * 2] = "B"                       # gajah kotak gelap: a, c, e, g
    n, q = divmod(n, 6)
    kosong = [i for i in range(8) if not baris[i]]
    baris[kosong[q]] = "Q"
    kosong = [i for i in range(8) if not baris[i]]
    for k in _KUDA_960[n]:
        baris[kosong[k]] = "N"
    kosong = [i for i in range(8) if not baris[i]]
    for i, c in zip(kosong, "RKR"):
        baris[i] = c
    return "".join(baris)


def posisi_awal(susunan: str | None = None) -> dict[str, Any]:
    """Posisi awal. ``susunan`` = baris belakang putih (8 huruf) untuk Catur960; None = catur biasa."""
    if susunan is None:
        return {"papan": AWAL, "jalan": "w", "rokade": "KQkq", "ep": None, "setengah": 0, "langkah_ke": 1,
                "benteng": dict(BENTENG_STANDAR), "c960": False}
    papan = susunan + "P" * 8 + "." * 32 + "p" * 8 + susunan.lower()
    raja = susunan.index("K")
    kiri = susunan.index("R")
    kanan = susunan.rindex("R")
    return {"papan": papan, "jalan": "w", "rokade": "KQkq", "ep": None, "setengah": 0, "langkah_ke": 1,
            "benteng": {"K": kanan, "Q": kiri, "k": 56 + kanan, "q": 56 + kiri}, "c960": True, "_raja": raja}


def _di(r: int, f: int) -> bool:
    return 0 <= r < 8 and 0 <= f < 8


def diserang(papan: str, i: int, oleh: str) -> bool:
    """Apakah kotak i diserang bidak berwarna ``oleh``."""
    r, f = divmod(i, 8)
    up = oleh == "w"
    # pion
    dr = -1 if up else 1
    for df in (-1, 1):
        rr, ff = r + dr, f + df
        if _di(rr, ff) and papan[rr * 8 + ff] == ("P" if up else "p"):
            return True
    for dr2, df2 in KUDA:
        rr, ff = r + dr2, f + df2
        if _di(rr, ff) and papan[rr * 8 + ff] == ("N" if up else "n"):
            return True
    for dr2, df2 in RAJA:
        rr, ff = r + dr2, f + df2
        if _di(rr, ff) and papan[rr * 8 + ff] == ("K" if up else "k"):
            return True
    for arah, jenis in ((LURUS, "RQ"), (SERONG, "BQ")):
        for dr2, df2 in arah:
            rr, ff = r + dr2, f + df2
            while _di(rr, ff):
                c = papan[rr * 8 + ff]
                if c != ".":
                    if warna(c) == oleh and c.upper() in jenis:
                        return True
                    break
                rr, ff = rr + dr2, ff + df2
    return False


def skak(pos: dict[str, Any], sisi: str | None = None) -> bool:
    sisi = sisi or pos["jalan"]
    raja = "K" if sisi == "w" else "k"
    i = pos["papan"].find(raja)
    return i >= 0 and diserang(pos["papan"], i, "b" if sisi == "w" else "w")


def _semu(pos: dict[str, Any]) -> list[str]:
    """Langkah semu (belum dicek raja aman)."""
    p, sisi = pos["papan"], pos["jalan"]
    out: list[str] = []
    maju = 1 if sisi == "w" else -1
    baris_awal, baris_promosi = (1, 7) if sisi == "w" else (6, 0)
    for i, c in enumerate(p):
        if warna(c) != sisi:
            continue
        r, f = divmod(i, 8)
        t = c.lower()
        if t == "p":
            rr = r + maju
            if _di(rr, f) and p[rr * 8 + f] == ".":
                for m in _promosi(i, rr * 8 + f, rr == baris_promosi):
                    out.append(m)
                if r == baris_awal and p[(r + 2 * maju) * 8 + f] == ".":
                    out.append(kotak(i) + kotak((r + 2 * maju) * 8 + f))
            for df in (-1, 1):
                ff = f + df
                if not _di(rr, ff):
                    continue
                j = rr * 8 + ff
                if (p[j] != "." and warna(p[j]) != sisi) or (pos["ep"] is not None and j == pos["ep"]):
                    out.extend(_promosi(i, j, rr == baris_promosi))
        elif t in "nk":
            for dr, df in (KUDA if t == "n" else RAJA):
                rr, ff = r + dr, f + df
                if _di(rr, ff) and warna(p[rr * 8 + ff]) != sisi:
                    out.append(kotak(i) + kotak(rr * 8 + ff))
            if t == "k":
                out.extend(_rokade(pos, i))
        else:
            arah = LURUS if t == "r" else SERONG if t == "b" else LURUS + SERONG
            for dr, df in arah:
                rr, ff = r + dr, f + df
                while _di(rr, ff):
                    j = rr * 8 + ff
                    if p[j] == ".":
                        out.append(kotak(i) + kotak(j))
                    else:
                        if warna(p[j]) != sisi:
                            out.append(kotak(i) + kotak(j))
                        break
                    rr, ff = rr + dr, ff + df
    return out


def _promosi(i: int, j: int, promosi: bool) -> list[str]:
    m = kotak(i) + kotak(j)
    return [m + x for x in "qrbn"] if promosi else [m]


def _rokade(pos: dict[str, Any], i: int) -> list[str]:
    """Rokade umum (berlaku juga untuk Catur960): raja ke g/c, benteng ke f/d; semua kotak yang dilewati raja dan
    benteng kosong (kecuali raja dan benteng itu sendiri); raja tidak sedang, melewati, atau berakhir di kotak diserang."""
    p, sisi, hak = pos["papan"], pos["jalan"], pos["rokade"]
    baris = 0 if sisi == "w" else 7
    if i // 8 != baris or not hak:
        return []
    bt = pos.get("benteng") or BENTENG_STANDAR
    lawan = "b" if sisi == "w" else "w"
    benteng = "R" if sisi == "w" else "r"
    c960 = pos.get("c960", False)
    out = []
    for huruf, f_raja, f_benteng in (("K", 6, 5), ("Q", 2, 3)):
        h = huruf if sisi == "w" else huruf.lower()
        if h not in hak:
            continue
        r = bt[h]
        if p[r] != benteng:
            continue
        kd, rd = baris * 8 + f_raja, baris * 8 + f_benteng
        lo, hi = min(i, kd, r, rd), max(i, kd, r, rd)
        if any(p[k] != "." for k in range(lo, hi + 1) if k not in (i, r)):
            continue
        a, b = sorted((i, kd))
        if any(diserang(p, k, lawan) for k in range(a, b + 1)):
            continue
        out.append(kotak(i) + kotak(r if c960 else kd))
    return out


def adalah_rokade(pos: dict[str, Any], m: str) -> bool:
    p = pos["papan"]
    i, j = indeks(m[:2]), indeks(m[2:4])
    c = p[i]
    if c.lower() != "k":
        return False
    if pos.get("c960"):
        return p[j] == ("R" if c == "K" else "r")
    return abs(j - i) == 2


def jalankan(pos: dict[str, Any], m: str) -> dict[str, Any]:
    """Posisi baru setelah langkah m (dianggap sudah sah)."""
    p = list(pos["papan"])
    i, j = indeks(m[:2]), indeks(m[2:4])
    c = p[i]
    t = c.lower()
    sisi = pos["jalan"]
    bt = pos.get("benteng") or BENTENG_STANDAR
    makan = p[j] != "." and warna(p[j]) != sisi
    ep = None
    hak = pos["rokade"]
    if t == "k" and adalah_rokade(pos, m):
        baris = i // 8
        kanan = j > i
        r = j if pos.get("c960") else bt[("K" if kanan else "Q") if sisi == "w" else ("k" if kanan else "q")]
        b = p[r]
        p[i], p[r] = ".", "."
        p[baris * 8 + (6 if kanan else 2)] = c
        p[baris * 8 + (5 if kanan else 3)] = b
        makan = False
    else:
        if t == "p":
            if pos["ep"] is not None and j == pos["ep"] and p[j] == ".":
                p[j + (-8 if sisi == "w" else 8)] = "."
                makan = True
            if abs(j - i) == 16:
                ep = (i + j) // 2
            if len(m) == 5:
                c = m[4].upper() if sisi == "w" else m[4]
        p[j], p[i] = c, "."
    if hak:
        if t == "k":
            hak = "".join(x for x in hak if (x.isupper()) != (sisi == "w"))
        for h in "KQkq":
            if h in hak and (i == bt[h] or j == bt[h]):
                hak = hak.replace(h, "")
    baru = {"papan": "".join(p), "jalan": "b" if sisi == "w" else "w", "rokade": hak, "ep": ep,
            "setengah": 0 if (t == "p" or makan) else pos["setengah"] + 1,
            "langkah_ke": pos["langkah_ke"] + (1 if sisi == "b" else 0)}
    if "benteng" in pos:
        baru["benteng"] = pos["benteng"]
        baru["c960"] = pos.get("c960", False)
    return baru


def langkah_sah(pos: dict[str, Any]) -> list[str]:
    sisi = pos["jalan"]
    return [m for m in _semu(pos) if not skak(jalankan(pos, m), sisi)]


def kunci_posisi(pos: dict[str, Any]) -> str:
    """Kunci pengulangan posisi (papan, giliran, hak rokade, en passant yang benar-benar bisa dipakai)."""
    ep = pos["ep"]
    if ep is not None:
        pion = "P" if pos["jalan"] == "w" else "p"
        r, f = divmod(ep, 8)
        asal = r - 1 if pos["jalan"] == "w" else r + 1
        if not any(_di(asal, f + d) and pos["papan"][asal * 8 + f + d] == pion for d in (-1, 1)):
            ep = None
    return f"{pos['papan']}|{pos['jalan']}|{pos['rokade']}|{ep}"


def sisi_kurang(papan: str, sisi: str) -> bool:
    """Sisi ini sendiri tidak mungkin men-skakmat: hanya raja, atau raja + satu kuda/gajah (dipakai saat waktu habis)."""
    milik = [c for c in papan if c != "." and warna(c) == sisi and c.lower() != "k"]
    return not milik or (len(milik) == 1 and milik[0].lower() in "nb")


def materi_kurang(papan: str) -> bool:
    """Tidak mungkin skakmat: raja lawan raja, atau raja + satu kuda/gajah lawan raja."""
    sisa = [c for c in papan if c not in ".Kk"]
    return not sisa or (len(sisa) == 1 and sisa[0].lower() in "nb")


def san(pos: dict[str, Any], m: str, sah: list[str] | None = None) -> str:
    sah = sah if sah is not None else langkah_sah(pos)
    p = pos["papan"]
    i, j = indeks(m[:2]), indeks(m[2:4])
    c = p[i]
    t = c.upper()
    if t == "K" and adalah_rokade(pos, m):
        s = "O-O" if j > i else "O-O-O"
    else:
        makan = p[j] != "." or (t == "P" and pos["ep"] is not None and j == pos["ep"])
        if t == "P":
            s = (m[0] + "x" if makan else "") + m[2:4] + ("=" + m[4].upper() if len(m) == 5 else "")
        else:
            lain = [x for x in sah if x[2:4] == m[2:4] and x[:2] != m[:2] and p[indeks(x[:2])] == c]
            ber = ""
            if lain:
                if all(x[0] != m[0] for x in lain):
                    ber = m[0]
                elif all(x[1] != m[1] for x in lain):
                    ber = m[1]
                else:
                    ber = m[:2]
            s = t + ber + ("x" if makan else "") + m[2:4]
    baru = jalankan(pos, m)
    if skak(baru):
        s += "#" if not langkah_sah(baru) else "+"
    return s


def materi(papan: str) -> int:
    """Selisih nilai bidak putih − hitam."""
    return sum(NILAI[c.lower()] * (1 if c.isupper() else -1) for c in papan if c != ".")


# ---------------------------------------------------------------- penilaian & pencarian (untuk bot)
NILAI_CP = {"p": 100, "n": 320, "b": 330, "r": 500, "q": 900, "k": 0}
# bonus posisi sederhana (dari sudut putih, baris 1 → 8); hitam memakai cermin baris
_TENGAH = [0, 1, 2, 3, 3, 2, 1, 0]
SKAK_MAT = 100_000


def _bonus(c: str, i: int) -> int:
    r, f = divmod(i, 8)
    t = c.lower()
    if c.islower():
        r = 7 - r
    sentral = _TENGAH[r] + _TENGAH[f]
    if t == "p":
        return r * 6 + (8 if 2 <= f <= 5 and r >= 3 else 0) - (4 if r == 1 and 3 <= f <= 4 else 0)
    if t == "n":
        return sentral * 5 - 12
    if t == "b":
        return sentral * 3
    if t == "q":
        return sentral
    if t == "r":
        return 12 if r == 6 else 0
    if t == "k":
        return 10 if r == 0 and f in (1, 2, 6) else (-10 if r >= 2 else 0)
    return 0


def evaluasi(pos: dict[str, Any]) -> int:
    """Nilai posisi dalam centipawn dari sudut putih: materi + bonus posisi sederhana."""
    n = 0
    for i, c in enumerate(pos["papan"]):
        if c == ".":
            continue
        v = NILAI_CP[c.lower()] + _bonus(c, i)
        n += v if c.isupper() else -v
    return n


def _urut(pos: dict[str, Any], sah: list[str]) -> list[str]:
    p = pos["papan"]

    def kunci(m: str) -> int:
        sasaran = p[indeks(m[2:4])]
        k = 0
        if sasaran != "." and warna(sasaran) != pos["jalan"]:
            k += 10 * NILAI_CP[sasaran.lower()] - NILAI_CP[p[indeks(m[:2])].lower()] // 10 + 1000
        if len(m) == 5:
            k += NILAI_CP[m[4]] + 500
        return -k
    return sorted(sah, key=kunci)


def _negamax(pos: dict[str, Any], dalam: int, alfa: int, beta: int, ply: int, hitung: list[int]) -> int:
    hitung[0] += 1
    sah = langkah_sah(pos)
    if not sah:
        return -(SKAK_MAT - ply) if skak(pos) else 0
    if pos["setengah"] >= 100 or materi_kurang(pos["papan"]):
        return 0
    if dalam == 0:
        e = evaluasi(pos)
        return e if pos["jalan"] == "w" else -e
    terbaik = -SKAK_MAT * 2
    for m in _urut(pos, sah):
        n = -_negamax(jalankan(pos, m), dalam - 1, -beta, -alfa, ply + 1, hitung)
        if n > terbaik:
            terbaik = n
        if n > alfa:
            alfa = n
        if alfa >= beta:
            break
    return terbaik


def cari(pos: dict[str, Any], dalam: int, hindari: set[str] | None = None) -> tuple[str | None, int, int]:
    """Minimax alfa-beta sedalam ``dalam`` ply. Hasil (langkah terbaik, nilai dari sudut yang jalan, jumlah simpul).
    ``hindari`` = kunci posisi yang ingin dihindari (misalnya supaya tidak mengulang posisi saat unggul)."""
    sah = langkah_sah(pos)
    if not sah:
        return None, (-(SKAK_MAT) if skak(pos) else 0), 1
    hitung = [0]
    alfa, beta = -SKAK_MAT * 2, SKAK_MAT * 2
    terbaik, nilai = sah[0], -SKAK_MAT * 2
    for m in _urut(pos, sah):
        baru = jalankan(pos, m)
        n = -_negamax(baru, dalam - 1, -beta, -alfa, 1, hitung)
        if hindari and n > 0 and kunci_posisi(baru) in hindari:
            n = 0                                       # mengulang posisi = mengarah ke remis
        if n > nilai:
            terbaik, nilai = m, n
        if n > alfa:
            alfa = n
    return terbaik, nilai, hitung[0]

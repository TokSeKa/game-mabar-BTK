"""Tebak Coretan (gaya skribbl.io): satu orang menggambar kata rahasia, yang lain berlomba mengetik tebakan.

Game berdetak (0,3 dtk per langkah): server melangkah sendiri dan semua waktu dihitung dari jumlah detak, jadi replay
tetap deterministik dari seed + aksi tiap langkah. Penggambar mengirim ``{"ops_dari": k, "ops": [...]}`` (semua op
sejak indeks k; diterapkan idempoten: potong ke k lalu tambahkan), penebak mengirim ``{"tebak": "...", "no": n}``.
Tampilan tiap detak hanya membawa jendela op terakhir; seluruh op dikirim tiap 10 detak (keyframe) atau saat fase
berganti, supaya pesan tetap kecil. Khusus manusia.
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng
from .kanvas import bersihkan_ops

DATA = Path(__file__).parent / "data" / "kata_gambar.txt"
DETAK = 0.3
GAMBAR_BYTES = 40_000
JENDELA = 8          # op terakhir yang ikut di tiap detak
KEYFRAME = 10        # tiap sekian detak seluruh op dikirim
UMPAN_MAKS = 30
TEBAK_MAKS = 40


@lru_cache(maxsize=1)
def bank_kata() -> list[str]:
    return [b.strip() for b in DATA.read_text(encoding="utf-8").splitlines() if b.strip()]


def norm(t: Any) -> str:
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t.replace("-", " "))
    return " ".join(t.split())


def levenshtein(a: str, b: str) -> int:
    if abs(len(a) - len(b)) > 1:
        return 2
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def bersih_kustom(v: Any) -> str:
    """Kata kustom host: satu per baris, 2–24 huruf (huruf, spasi, tanda hubung), maksimal 200 kata."""
    out, seen = [], set()
    for baris in str(v or "").splitlines():
        k = " ".join(baris.strip().lower().split())
        if not k or not re.fullmatch(r"[a-z\- ]+", k):
            continue
        if not 2 <= len(k.replace(" ", "").replace("-", "")) <= 24 or k in seen:
            continue
        seen.add(k)
        out.append(k)
        if len(out) >= 200:
            break
    return "\n".join(out)


def detak_dari(detik: float) -> int:
    return max(1, round(float(detik) / DETAK))


class TebakCoretan(Game):
    id = "tebakcoretan"
    nama = "Tebak Coretan"
    ringkas = "Satu orang menggambar kata rahasia, yang lain berlomba menebak. Makin cepat benar, makin besar poinnya. Gaya skribbl.io, 2–12 orang."
    kategori = "tick"
    min_pemain = 2
    max_pemain = 12
    bot = False
    hint_aksi = '{"pilih": 0..2}, {"ops_dari": k, "ops": [...]}, atau {"tebak": "...", "no": n}'
    timer = 80
    label_skor = "Poin"
    max_frames = 300
    settings = [
        Setting("ronde", "Giliran menggambar per pemain", "int", 2, 1, 3),
        Setting("waktu_gambar", "Waktu menggambar (detik)", "int", 80, 30, 180),
        Setting("waktu_pilih", "Waktu memilih kata (detik)", "int", 15, 5, 30),
        Setting("petunjuk", "Huruf petunjuk (terbuka di 50% dan 75% waktu)", "bool", True, grup="aturan"),
        Setting("kata_kustom", "Kata kustom (satu per baris)", "teks", "", grup="aturan", cleaner=bersih_kustom,
                ket="Kata tambahan dari host, misalnya nama teman atau istilah tongkrongan. 2–24 huruf, maksimal 200 kata."),
        Setting("hanya_kustom", "Hanya pakai kata kustom", "bool", False, grup="aturan",
                ket="Butuh minimal 3 kata kustom; kalau kurang, bank kata bawaan tetap dipakai."),
    ]
    aturan = """
- Tiap giliran ada satu **penggambar**. Dia memilih 1 dari 3 kata (15 detik; waktu habis = kata pertama), lalu **menggambar**
  selama 80 detik. Yang lain **mengetik tebakan** sebanyak-banyaknya.
- Panjang kata (dan spasi) terlihat sejak awal. **Huruf petunjuk**: satu huruf terbuka di 50% waktu dan satu lagi di 75%.
- Tebakan salah **terlihat semua orang**. Tebakan yang **hampir benar** (beda 1 huruf, kata ≥ 4 huruf) hanya memberi tanda
  "hampir!" ke penebaknya. Tebakan benar tidak ditampilkan isinya, hanya "Budi menebak!".
- **Poin**: penebak benar mendapat 50 + 250 × sisa waktu / total waktu. Penggambar mendapat +40 untuk tiap penebak yang benar.
  Kalau semua sudah benar, giliran selesai lebih awal. Kata diperlihatkan 5 detik di akhir giliran.
- Tiap pemain jadi penggambar 2 kali (bisa diatur). Host bisa menambah **kata kustom**.
"""
    format_aksi = """- Penggambar saat memilih kata: `{"pilih": 0}` (0, 1, atau 2).
- Penggambar saat menggambar: `{"ops_dari": k, "ops": [...]}` = semua operasi gambar sejak indeks k.
- Penebak: `{"tebak": "kucing", "no": 3}` (nomor tebakan naik terus)."""

    # ------------------------------------------------------------ util
    def detak(self, cfg):
        return DETAK

    def _pool(self, cfg) -> list[str]:
        kustom = [k for k in str(cfg.get("kata_kustom") or "").splitlines() if k]
        if cfg.get("hanya_kustom") and len(kustom) >= 3:
            return kustom
        return list(dict.fromkeys(bank_kata() + kustom))

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {
            "seed": seed, "cfg": dict(cfg), "names": list(names), "n": n,
            "urutan": [p for _ in range(cfg["ronde"]) for p in range(n)], "g": -1, "t": 0,
            "fase": "pilih", "mulai": 0, "pilihan": [], "kata": None, "ops": [], "terbuka": [],
            "benar": {}, "umpan": [], "hampir": {}, "no_tebak": {}, "skor": [0] * n, "n_benar": [0] * n,
            "dipakai": [], "galeri": [], "selesai": False,
        }
        self._giliran_baru(s, [])
        return s

    def _penggambar(self, s) -> int:
        return s["urutan"][s["g"]]

    def _giliran_baru(self, s, ev) -> None:
        s["g"] += 1
        if s["g"] >= len(s["urutan"]):
            s["fase"], s["selesai"] = "selesai", True
            ev.append({"jenis": "tc_selesai"})
            return
        pool = self._pool(s["cfg"])
        segar = [k for k in pool if k not in s["dipakai"]]
        if len(segar) < 3:
            segar = pool
        s["pilihan"] = rng(s, "kata", s["g"]).sample(segar, 3)
        s["fase"], s["mulai"], s["kata"], s["ops"] = "pilih", s["t"], None, []
        s["benar"], s["umpan"], s["hampir"], s["terbuka"] = {}, [], {}, []
        ev.append({"jenis": "tc_giliran", "penggambar": s["names"][self._penggambar(s)], "ke": s["g"] + 1,
                   "total": len(s["urutan"])})

    def _mulai_gambar(self, s, i, ev) -> None:
        kata = s["pilihan"][i]
        s["kata"], s["fase"], s["mulai"] = kata, "gambar", s["t"]
        s["dipakai"].append(kata)
        huruf = [k for k, c in enumerate(kata) if c not in " -"]
        jumlah = min(2, max(0, len(huruf) - 1))
        s["terbuka"] = rng(s, "huruf", s["g"]).sample(huruf, jumlah) if jumlah else []
        ev.append({"jenis": "tc_gambar", "penggambar": s["names"][self._penggambar(s)], "panjang": len(kata)})

    def _lama(self, s) -> int:
        cfg = s["cfg"]
        return {"pilih": detak_dari(cfg["waktu_pilih"]), "gambar": detak_dari(cfg["waktu_gambar"]),
                "lihat": detak_dari(5)}.get(s["fase"], 1)

    def _berjalan(self, s) -> int:
        return s["t"] - s["mulai"]

    def _pola(self, s) -> str:
        kata = s["kata"] or ""
        if not kata:
            return ""
        lama, jalan = self._lama(s), self._berjalan(s)
        buka = set()
        if s["cfg"]["petunjuk"] and s["fase"] == "gambar":
            if jalan >= lama * 0.5 and s["terbuka"]:
                buka.add(s["terbuka"][0])
            if jalan >= lama * 0.75 and len(s["terbuka"]) > 1:
                buka.add(s["terbuka"][1])
        return "".join(c if c in " -" or k in buka or s["fase"] != "gambar" else "_" for k, c in enumerate(kata))

    def _penebak(self, s) -> list[int]:
        pg = self._penggambar(s)
        return [p for p in range(s["n"]) if p != pg]

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        return [] if s["selesai"] else list(range(s["n"]))

    def _view(self, s, p: Any) -> dict[str, Any]:
        """p: nomor kursi, None (penonton berkabut), atau "semua" (tampilan lengkap)."""
        if s["selesai"]:
            return {"fase": "selesai", "skor": list(s["skor"]), "n_benar": list(s["n_benar"]), "giliran": len(s["urutan"]),
                    "total_giliran": len(s["urutan"])}
        pg = self._penggambar(s)
        lama, jalan = self._lama(s), self._berjalan(s)
        tahu = p == "semua" or p == pg or (isinstance(p, int) and str(p) in s["benar"]) or s["fase"] == "lihat"
        n = len(s["ops"])
        v: dict[str, Any] = {
            "fase": s["fase"], "penggambar": pg, "giliran": s["g"] + 1, "total_giliran": len(s["urutan"]),
            "sisa": round(max(0, lama - jalan) * DETAK, 1), "lama": round(lama * DETAK, 1),
            "pola": self._pola(s), "kata": s["kata"] if tahu else None,
            "benar": sorted(int(k) for k in s["benar"]), "umpan": [dict(x) for x in s["umpan"]],
            "skor": list(s["skor"]), "n_benar": list(s["n_benar"]), "t": s["t"],
            "ops_n": n, "ops_awal": max(0, n - JENDELA), "ops_jendela": s["ops"][max(0, n - JENDELA):],
            "kunci_giliran": f"{s['g']}:{s['fase']}",
        }
        if jalan < 2 or s["t"] % KEYFRAME == 0 or s["fase"] == "lihat":
            v["ops_semua"] = s["ops"]
        if s["fase"] == "pilih" and (p == pg or p == "semua"):
            v["pilihan"] = list(s["pilihan"])
        if isinstance(p, int):
            v["no_tebak"] = s["no_tebak"].get(str(p), 0)
            if str(p) in s["hampir"]:
                v["hampir"] = s["hampir"][str(p)]
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        return {**self._view(s, p), "saya": p, "nama_saya": s["names"][p]}

    def frame_view(self, s):
        # frame replay tiap detak tanpa op gambar (gambar akhir tiap giliran ada di galeri hasil akhir)
        v = self._view(s, "semua")
        for k in ("ops_jendela", "ops_semua"):
            v.pop(k, None)
        v["umpan"] = v.get("umpan", [])[-8:]
        return v

    def event_for(self, s, e, viewer):
        return e

    def validate(self, s, p, a):
        if a is None or a == {}:
            return None
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        if s["selesai"]:
            raise ActionError("Game sudah selesai.")
        pg = self._penggambar(s)
        if "pilih" in a:
            if p != pg or s["fase"] != "pilih":
                raise ActionError("Hanya penggambar yang memilih kata, saat fase pilih.")
            i = as_int(a["pilih"], "pilihan")
            if not 0 <= i < len(s["pilihan"]):
                raise ActionError("Pilihan kata 0, 1, atau 2.")
            return {"pilih": i}
        if "ops_dari" in a:
            if p != pg or s["fase"] != "gambar":
                raise ActionError("Hanya penggambar yang bisa menggambar.")
            k = as_int(a["ops_dari"], "ops_dari")
            if not 0 <= k <= len(s["ops"]):
                raise ActionError("ops_dari di luar jangkauan.")
            ops = bersihkan_ops(a.get("ops"), GAMBAR_BYTES)
            if ops is None or bersihkan_ops(s["ops"][:k] + ops, GAMBAR_BYTES) is None:
                raise ActionError("Gambar tidak valid atau terlalu besar.")
            return {"ops_dari": k, "ops": ops}
        if "tebak" in a:
            if p == pg:
                raise ActionError("Penggambar tidak boleh menebak.")
            if s["fase"] != "gambar":
                raise ActionError("Belum waktunya menebak.")
            if str(p) in s["benar"]:
                raise ActionError("Kamu sudah menebak dengan benar.")
            if not isinstance(a["tebak"], str):
                raise ActionError("Tebakan harus berupa teks.")
            teks = " ".join(a["tebak"].split())[:TEBAK_MAKS]
            if not norm(teks):
                raise ActionError("Tebakan kosong.")
            return {"tebak": teks, "no": as_int(a.get("no", 0), "nomor tebakan")}
        raise ActionError("Aksi tidak dikenal.")

    def default(self, s, p):
        return None

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        s["t"] += 1
        pg = self._penggambar(s)
        acts = {}
        for p in range(s["n"]):
            try:
                acts[p] = self.validate(s, p, actions.get(p))
            except ActionError:
                acts[p] = None
        if s["fase"] == "pilih":
            a = acts.get(pg)
            if a and "pilih" in a:
                self._mulai_gambar(s, a["pilih"], ev)
            elif self._berjalan(s) >= self._lama(s):
                self._mulai_gambar(s, 0, ev)
            return ev
        if s["fase"] == "gambar":
            a = acts.get(pg)
            if a and "ops_dari" in a:
                k = min(a["ops_dari"], len(s["ops"]))
                s["ops"] = s["ops"][:k] + a["ops"]
            lama = self._lama(s)
            kata = norm(s["kata"])
            for p in self._penebak(s):
                a = acts.get(p)
                if not a or "tebak" not in a or str(p) in s["benar"]:
                    continue
                if a["no"] <= s["no_tebak"].get(str(p), 0) and a["no"] != 0:
                    continue
                s["no_tebak"][str(p)] = max(a["no"], s["no_tebak"].get(str(p), 0))
                tebak = norm(a["tebak"])
                nm = s["names"][p]
                if tebak == kata:
                    sisa = max(0, lama - self._berjalan(s))
                    poin = 50 + round(250 * sisa / lama)
                    s["benar"][str(p)] = s["t"]
                    s["skor"][p] += poin
                    s["n_benar"][p] += 1
                    s["skor"][pg] += 40
                    s["hampir"].pop(str(p), None)
                    s["umpan"].append({"jenis": "benar", "nama": nm})
                    ev.append({"jenis": "tc_benar", "nama": nm, "poin": poin, "penggambar": s["names"][pg]})
                elif len(kata.replace(" ", "")) >= 4 and levenshtein(tebak, kata) == 1:
                    s["hampir"][str(p)] = a["tebak"]
                else:
                    s["umpan"].append({"jenis": "salah", "nama": nm, "teks": a["tebak"]})
                s["umpan"] = s["umpan"][-UMPAN_MAKS:]
            semua = all(str(p) in s["benar"] for p in self._penebak(s))
            if semua or self._berjalan(s) >= lama:
                s["fase"], s["mulai"] = "lihat", s["t"]
                s["galeri"].append({"penggambar": s["names"][pg], "kata": s["kata"], "ops": list(s["ops"]),
                                    "benar": [s["names"][int(k)] for k in s["benar"]]})
                ev.append({"jenis": "tc_kata", "kata": s["kata"], "penggambar": s["names"][pg],
                           "benar": len(s["benar"]), "dari": len(self._penebak(s)), "semua": semua})
            return ev
        if s["fase"] == "lihat" and self._berjalan(s) >= self._lama(s):
            self._giliran_baru(s, ev)
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def tiebreak(self, s):
        return list(s["n_benar"])

    def reveal(self, s):
        return {"galeri": [dict(x) for x in s["galeri"]],
                "benar": {s["names"][p]: s["n_benar"][p] for p in range(s["n"])}}

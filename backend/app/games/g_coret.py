"""Coret Berantai (gaya Gartic Phone): telepon berantai pakai gambar.

Langkah 0 semua menulis kalimat, lalu bergantian menggambar kalimat orang lain dan menebak isi gambar orang lain.
Pada langkah j kursi p memegang rantai (p − j) mod n, jadi tidak pernah mendapat rantainya sendiri. Di akhir semua rantai
dibuka sebagai album dan tiap pemain memberi ❤️ ke hasil orang lain; jumlah ❤️ yang diterima = skor. Khusus manusia.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng
from .kanvas import bersihkan_ops

DATA = Path(__file__).parent / "data" / "coret_kalimat.txt"
TEKS_MAKS = 80
GAMBAR_BYTES = 60_000
TIDAK_MENEBAK = "(tidak menebak)"


@lru_cache(maxsize=1)
def bank_kalimat() -> list[str]:
    return [b.strip() for b in DATA.read_text(encoding="utf-8").splitlines() if b.strip()]


def bersih_teks(v: Any) -> str:
    if not isinstance(v, str):
        raise ActionError("Tulisan harus berupa teks.")
    t = " ".join(v.split())
    if not t:
        raise ActionError("Tulis sesuatu dulu.")
    return t[:TEKS_MAKS]


class CoretBerantai(Game):
    id = "coret"
    nama = "Coret Berantai"
    ringkas = "Telepon berantai pakai gambar: tulis kalimat, gambar kalimat orang, tebak gambar orang. Di akhir album dibuka dan semua memberi ❤️. 4–12 orang."
    kategori = "simultan"
    min_pemain = 4
    max_pemain = 12
    bot = False
    hint_aksi = '{"teks": "..."} untuk menulis/menebak, {"gambar": [op, ...]} untuk menggambar, {"suka": [[rantai, item], ...]} di album'
    timer = 90
    label_skor = "❤️"
    settings = [
        Setting("langkah", "Jumlah langkah", "pilihan", "penuh",
                pilihan=[["penuh", "Sebanyak pemain"], ["setengah", "Setengah (minimal 3)"]] + [[str(k), f"{k} langkah"] for k in range(3, 13)],
                ket="Langkah 1 menulis, lalu bergantian menggambar dan menebak. Tidak bisa lebih dari jumlah pemain."),
        Setting("waktu_tulis", "Waktu menulis kalimat (detik)", "int", 40, 10, 180),
        Setting("waktu_gambar", "Waktu menggambar (detik)", "int", 90, 20, 300),
        Setting("waktu_tebak", "Waktu menebak (detik)", "int", 40, 10, 180),
        Setting("waktu_album", "Waktu melihat album & memberi ❤️ (detik)", "int", 120, 20, 600),
        Setting("suka_maks", "❤️ per pemain", "int", 3, 1, 10, grup="aturan"),
    ]
    aturan = """
- **Langkah 1**: semua menulis satu kalimat lucu (misalnya *kucing naik sepeda sambil makan martabak*).
- **Langkah 2**: kamu mendapat kalimat orang lain dan **menggambarnya**. **Langkah 3**: kamu mendapat gambar orang lain dan
  **menebak** isinya dengan satu kalimat. Lalu digambar lagi, ditebak lagi, dan seterusnya. Kamu tidak pernah mendapat rantaimu sendiri.
- Waktu habis → coretan/tulisan yang sedang di layar terkirim apa adanya. Kalimat awal kosong diganti kalimat acak.
- Di akhir semua **rantai dibuka sebagai album**. Tiap pemain memberi **❤️** ke maksimal 3 hasil milik orang lain (kalimat,
  gambar, atau tebakan). Jumlah ❤️ yang kamu terima = skormu.
- Kanvas: warna, tebal, penghapus, ember isi, undo, hapus semua. Bisa digambar dengan jari di HP.
"""
    format_aksi = """- Langkah tulis/tebak: `{"teks": "kucing naik sepeda"}` (maksimal 80 huruf).
- Langkah gambar: `{"gambar": [{"t": "g", "w": 0, "s": 1, "p": [x0, y0, x1, y1, ...]}, {"t": "i", "w": 5, "x": 100, "y": 80}, ...]}`.
- Album: `{"suka": [[nomor_rantai, nomor_item], ...]}`."""

    # ------------------------------------------------------------ util
    def total_langkah(self, cfg, n) -> int:
        v = cfg["langkah"]
        if v == "penuh":
            t = n
        elif v == "setengah":
            t = max(3, math.ceil(n / 2))
        else:
            t = int(v)
        return max(2, min(n, t))

    @staticmethod
    def jenis(j: int) -> str:
        return "tulis" if j == 0 else "gambar" if j % 2 == 1 else "tebak"

    @staticmethod
    def rantai_dipegang(n: int, p: int, j: int) -> int:
        return (p - j) % n

    def init(self, cfg, names, seed):
        n = len(names)
        return {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "j": 0,
                "total": self.total_langkah(cfg, n), "rantai": [[] for _ in range(n)], "fase": "main",
                "suka": {}, "skor": [0] * n, "selesai": False}

    def _tugas(self, s) -> str:
        return "album" if s["fase"] == "album" else self.jenis(s["j"])

    def batas_waktu(self, s, p):
        t = self._tugas(s)
        return float(s["cfg"]["waktu_album" if t == "album" else f"waktu_{t}"])

    def _milik(self, s, k, i) -> int | None:
        r = s["rantai"]
        if not (0 <= k < len(r) and 0 <= i < len(r[k])):
            return None
        return r[k][i]["oleh"]

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        return [] if s["selesai"] else list(range(s["n"]))

    def _rantai_publik(self, s):
        return [[{"jenis": it["jenis"], "oleh": it["oleh"], "nama": s["names"][it["oleh"]], "isi": it["isi"]} for it in r]
                for r in s["rantai"]]

    def public(self, s):
        v: dict[str, Any] = {"fase": s["fase"], "langkah": s["j"], "total": s["total"], "tugas": self._tugas(s),
                             "kunci_giliran": f"{s['fase']}:{s['j']}"}
        if s["fase"] in ("album", "selesai"):
            v["rantai"] = self._rantai_publik(s)
            v["suka_maks"] = s["cfg"]["suka_maks"]
        if s["fase"] == "selesai":
            v["suka_item"] = self._suka_item(s)
            v["skor"] = list(s["skor"])
        return v

    def full_view(self, s):
        v = self.public(s)
        if s["fase"] == "main":
            v["rantai"] = self._rantai_publik(s)
        return v

    def frame_view(self, s):
        # replay: isi rantai baru disimpan di frame album/selesai (frame tiap langkah cukup kemajuan saja, supaya
        # pesan hasil akhir tidak membengkak oleh gambar yang sama di setiap frame)
        return dict(self.public(s))

    def observe(self, s, p):
        v = {**self.public(s), "saya": p, "nama_saya": s["names"][p]}
        if s["fase"] == "main" and s["j"] > 0:
            k = self.rantai_dipegang(s["n"], p, s["j"])
            it = s["rantai"][k][-1]
            v["sumber"] = {"jenis": it["jenis"], "isi": it["isi"]}
        return v

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Game sudah selesai.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        t = self._tugas(s)
        if t == "album":
            sk = a.get("suka")
            if not isinstance(sk, list) or len(sk) > s["cfg"]["suka_maks"]:
                raise ActionError(f"Pilih maksimal {s['cfg']['suka_maks']} ❤️.")
            out, dilihat = [], set()
            for x in sk:
                if not isinstance(x, (list, tuple)) or len(x) != 2:
                    raise ActionError("Tiap ❤️ berbentuk [nomor_rantai, nomor_item].")
                k, i = as_int(x[0], "nomor rantai"), as_int(x[1], "nomor item")
                oleh = self._milik(s, k, i)
                if oleh is None:
                    raise ActionError("Item itu tidak ada.")
                if oleh == p:
                    raise ActionError("Tidak boleh memberi ❤️ ke hasil sendiri.")
                if (k, i) in dilihat:
                    raise ActionError("Satu item cukup satu ❤️.")
                dilihat.add((k, i))
                out.append([k, i])
            return {"suka": out}
        if t == "gambar":
            ops = bersihkan_ops(a.get("gambar"), GAMBAR_BYTES)
            if ops is None:
                raise ActionError("Gambar tidak valid atau terlalu besar.")
            return {"gambar": ops}
        return {"teks": bersih_teks(a.get("teks"))}

    def default(self, s, p):
        t = self._tugas(s)
        if t == "album":
            return {"suka": []}
        if t == "gambar":
            return {"gambar": []}
        if t == "tulis":
            bank = bank_kalimat()
            return {"teks": bank[rng(s, "kalimat", p).randrange(len(bank))]}
        return {"teks": TIDAK_MENEBAK}

    def apply(self, s, actions):
        n = s["n"]
        if s["selesai"]:
            return []
        if s["fase"] == "album":
            for p in range(n):
                a = actions.get(p)
                try:
                    a = self.validate(s, p, a)
                except ActionError:
                    a = self.default(s, p)
                s["suka"][str(p)] = a["suka"]
                for k, i in a["suka"]:
                    s["skor"][s["rantai"][k][i]["oleh"]] += 1
            s["fase"], s["selesai"] = "selesai", True
            return [{"jenis": "cb_suka", "hasil": {s["names"][p]: s["skor"][p] for p in range(n)}}]
        j, jenis = s["j"], self.jenis(s["j"])
        for p in range(n):
            a = actions.get(p)
            try:
                a = self.validate(s, p, a)
            except ActionError:
                a = self.default(s, p)
            if jenis == "tulis" and not a.get("teks"):
                a = self.default(s, p)
            isi = a["gambar"] if jenis == "gambar" else a["teks"]
            s["rantai"][self.rantai_dipegang(n, p, j)].append({"jenis": jenis, "oleh": p, "isi": isi})
        s["j"] += 1
        if s["j"] >= s["total"]:
            s["fase"] = "album"
            return [{"jenis": "cb_album", "rantai": n}]
        return [{"jenis": "cb_langkah", "langkah": s["j"], "total": s["total"], "tugas": self.jenis(s["j"])}]

    def _suka_item(self, s) -> dict[str, int]:
        hit: dict[str, int] = {}
        for lst in s["suka"].values():
            for k, i in lst:
                hit[f"{k}:{i}"] = hit.get(f"{k}:{i}", 0) + 1
        return hit

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def reveal(self, s):
        return {"suka_item": self._suka_item(s), "skor": {s["names"][p]: s["skor"][p] for p in range(s["n"])}}

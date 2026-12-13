"""Kuis Kilat (gaya Kahoot): soal pilihan ganda, semua menjawab bersamaan; makin cepat benar makin banyak poin.

Bank ±300 soal buatan sendiri (6 kategori) di data/kuis.json, plus soal host. Satu langkah room = satu soal. Waktu menjawab
diukur di browser sejak soal tampil (dibatasi ke 0..waktu). Urutan soal dan pilihan diacak lewat rng(state).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

DATA = Path(__file__).parent / "data" / "kuis.json"
KATEGORI = [("umum", "Umum"), ("indonesia", "Indonesia"), ("sains", "Sains"), ("olahraga", "Olahraga"),
            ("hiburan", "Hiburan"), ("bahasa", "Bahasa")]
BONUS_BERUNTUN = 100


@lru_cache(maxsize=1)
def bank_kuis() -> list[dict[str, Any]]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def bersih_soal_host(v: Any) -> str:
    """Baris `Pertanyaan | benar | salah 1 | salah 2 | salah 3`; baris rusak dibuang; maksimal 100 soal."""
    out = []
    for b in str(v or "").splitlines():
        bag = [" ".join(x.split()) for x in b.split("|")]
        if len(bag) != 5 or not all(bag) or len(set(bag[1:])) != 4 or len(bag[0]) > 200 or any(len(x) > 60 for x in bag[1:]):
            continue
        baris = " | ".join(bag)
        if baris not in out:
            out.append(baris)
        if len(out) >= 100:
            break
    return "\n".join(out)


def poin_benar(ms: int, waktu_ms: int) -> int:
    ms = min(max(ms, 0), waktu_ms)
    return int(500 + 500 * (waktu_ms - ms) / waktu_ms + 0.5)


class KuisKilat(Game):
    id = "kuis"
    nama = "Kuis Kilat"
    ringkas = "Kuis pilihan ganda kilat: jawab benar secepat mungkin! 300+ soal Umum, Indonesia, Sains, Olahraga, Hiburan, Bahasa. 1–20 orang."
    kategori = "simultan"
    min_pemain = 1
    max_pemain = 20
    bot = False
    timer = 20
    label_skor = "Poin"
    jeda_pada, jeda_hasil = ("kz_hasil",), 5
    hint_aksi = '{"jawab": 0..3, "ms": milidetik} atau {"jawab": null}'
    settings = [
        Setting("jumlah", "Jumlah soal", "int", 15, 5, 30),
        Setting("waktu", "Waktu per soal (detik)", "int", 20, 10, 30),
        *[Setting(f"kat_{k}", f"Kategori {nama}", "bool", True, grup="aturan") for k, nama in KATEGORI],
        Setting("sumber", "Sumber soal", "pilihan", "bank", grup="aturan",
                pilihan=[["bank", "Bank bawaan"], ["kustom", "Soal host"], ["campur", "Campur"]]),
        Setting("soal_host", "Soal host (satu per baris)", "teks", "", grup="aturan", cleaner=bersih_soal_host,
                jika={"sumber": ["kustom", "campur"]},
                ket="Format: Pertanyaan | jawaban benar | salah 1 | salah 2 | salah 3. Baris rusak dibuang, maksimal 100."),
    ]
    aturan = """
- Tiap soal punya **4 pilihan** (▲ ◆ ● ■). Semua menjawab bersamaan; jawaban **tidak bisa diubah** setelah dikirim.
- **Poin** jawaban benar = 500 + 500 × sisa waktu ÷ waktu total (jawab seketika ≈ 1000, di detik terakhir ≈ 500). Salah atau
  tidak menjawab = 0. Benar **3 kali beruntun** atau lebih → +100 per soal.
- Waktu dihitung di layarmu sejak soal muncul (bawaan 20 detik per soal).
- Setelah tiap soal: jawaban benar, sebaran pilihan, dan 5 teratas papan skor.
- Bank 300+ soal buatan sendiri dalam 6 kategori (bisa dipilih), atau soal host dengan format
  `Pertanyaan | jawaban benar | salah 1 | salah 2 | salah 3`.
"""
    format_aksi = """`{"jawab": 0..3, "ms": milidetik_sejak_soal_tampil}` atau `{"jawab": null}`."""

    # ------------------------------------------------------------ mulai
    def _kumpulan(self, cfg) -> list[dict[str, Any]]:
        kat = {k for k, _ in KATEGORI if cfg.get(f"kat_{k}", True)} or {k for k, _ in KATEGORI}
        bank = [x for x in bank_kuis() if x["k"] in kat]
        host = []
        for b in (cfg.get("soal_host") or "").splitlines():
            q, a, *sal = b.split(" | ")
            host.append({"k": "host", "q": q, "a": a, "s": sal})
        if cfg["sumber"] == "kustom" and host:
            return host
        if cfg["sumber"] == "campur":
            return host + bank
        return bank

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n}
        kum = self._kumpulan(cfg)
        r = rng(s, "soal")
        pilih = r.sample(kum, min(cfg["jumlah"], len(kum)))
        soal = []
        for i, x in enumerate(pilih):
            opsi = [x["a"], *x["s"]]
            rng(s, "opsi", i).shuffle(opsi)
            soal.append({"q": x["q"], "k": x["k"], "pilihan": opsi, "benar": opsi.index(x["a"])})
        s.update(soal=soal, no=0, skor=[0] * n, beruntun=[0] * n, benar=[0] * n, riwayat=[], hasil=None, selesai=False)
        return s

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else list(range(s["n"]))

    def batas_waktu(self, s, p):
        return s["cfg"]["waktu"] + 1.0          # +1 dtk untuk jeda jaringan; poin dihitung dari waktu di layar

    def _view(self, s, kunci: bool):
        v: dict[str, Any] = {"no": s["no"], "total": len(s["soal"]), "waktu": s["cfg"]["waktu"], "skor": list(s["skor"]),
                             "beruntun": list(s["beruntun"]), "hasil": dict(s["hasil"]) if s["hasil"] else None,
                             "selesai": s["selesai"], "kunci_giliran": f"kz{s['no']}"}
        if not s["selesai"]:
            x = s["soal"][s["no"]]
            v["soal"] = {"q": x["q"], "k": x["k"], "pilihan": list(x["pilihan"])}
            if kunci:
                v["kunci"] = x["benar"]
        return v

    def public(self, s):
        return self._view(s, False)

    def full_view(self, s):
        return self._view(s, True)

    def observe(self, s, p):
        return {**self._view(s, False), "saya": p, "nama_saya": s["names"][p]}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Kuis sudah selesai.")
        if not isinstance(a, dict) or "jawab" not in a:
            raise ActionError('Kirim {"jawab": 0..3, "ms": milidetik} atau {"jawab": null}.')
        if a["jawab"] is None:
            return {"jawab": None, "ms": None}
        i = as_int(a["jawab"], "pilihan")
        if not 0 <= i < 4:
            raise ActionError("Pilihan 0–3.")
        w = s["cfg"]["waktu"] * 1000
        try:
            ms = int(float(a.get("ms", w)))
        except (TypeError, ValueError):
            ms = w
        return {"jawab": i, "ms": min(max(ms, 0), w)}

    def default(self, s, p):
        return {"jawab": None, "ms": None}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        n, nm = s["n"], s["names"]
        x = s["soal"][s["no"]]
        w = s["cfg"]["waktu"] * 1000
        sebaran = [0, 0, 0, 0]
        poin = [0] * n
        jawab: list[int | None] = [None] * n
        for p in range(n):
            try:
                a = self.validate(s, p, actions.get(p))
            except ActionError:
                a = self.default(s, p)
            jawab[p] = a["jawab"]
            if a["jawab"] is not None:
                sebaran[a["jawab"]] += 1
            if a["jawab"] == x["benar"]:
                s["beruntun"][p] += 1
                s["benar"][p] += 1
                poin[p] = poin_benar(a["ms"], w) + (BONUS_BERUNTUN if s["beruntun"][p] >= 3 else 0)
            else:
                s["beruntun"][p] = 0
            s["skor"][p] += poin[p]
        top = sorted(range(n), key=lambda q: (-s["skor"][q], q))[:5]
        s["hasil"] = {"no": s["no"], "q": x["q"], "pilihan": list(x["pilihan"]), "benar": x["benar"], "sebaran": sebaran,
                      "poin": poin, "jawab": jawab, "top": [[q, s["skor"][q]] for q in top]}
        s["riwayat"].append({"no": s["no"], "benar": x["benar"], "sebaran": sebaran})
        ev.append({"jenis": "kz_hasil", "no": s["no"] + 1, "jawaban": x["pilihan"][x["benar"]],
                   "benar": sum(1 for p in range(n) if jawab[p] == x["benar"]), "dari": n})
        s["no"] += 1
        if s["no"] >= len(s["soal"]):
            s["selesai"] = True
            ev.append({"jenis": "kz_akhir"})
        else:
            ev.append({"jenis": "kz_soal", "no": s["no"] + 1})
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def tiebreak(self, s):
        return [float(x) for x in s["benar"]]

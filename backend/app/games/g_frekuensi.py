"""Satu Frekuensi (gaya Wavelength): pemberi petunjuk melihat target rahasia di sebuah skala (misalnya Dingin ↔ Panas) dan
memberi satu petunjuk; timnya menggeser jarum bersama ke tempat yang mereka kira. Tim lawan menebak target di kiri atau kanan.

Mode tim (2 tim, bawaan untuk ≥ 4 pemain) atau koop (semua satu tim, bawaan 2–3 pemain). Mode mandiri: banyak orang boleh
menggeser jarum kapan saja dan semua melihatnya. Target diacak lewat rng(state).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

DATA = Path(__file__).parent / "data" / "frekuensi.txt"
PETUNJUK_MAKS = 40
RONDE_TIM_MAKS = 40       # pengaman mode tim (kalau terus seri)


@lru_cache(maxsize=1)
def bank_skala() -> list[list[str]]:
    out = []
    for b in DATA.read_text(encoding="utf-8").splitlines():
        if "|" in b:
            k, n = (x.strip() for x in b.split("|", 1))
            out.append([k, n])
    return out


def bersih_skala(v: Any) -> str:
    out = []
    for b in str(v or "").splitlines():
        if "|" not in b:
            continue
        k, n = (" ".join(x.split()) for x in b.split("|", 1))
        if 1 <= len(k) <= 30 and 1 <= len(n) <= 30:
            baris = f"{k} | {n}"
            if baris not in out:
                out.append(baris)
        if len(out) >= 100:
            break
    return "\n".join(out)


def poin_jarak(target: int, jarum: int) -> int:
    d = abs(target - jarum)
    return 4 if d <= 4 else 3 if d <= 12 else 2 if d <= 20 else 0


class SatuFrekuensi(Game):
    id = "frekuensi"
    nama = "Satu Frekuensi"
    ringkas = "Beri petunjuk supaya timmu menggeser jarum tepat ke target rahasia di skala Dingin–Panas, Murah–Mahal… Gaya Wavelength, 2–12 orang."
    kategori = "simultan"
    mandiri = True
    min_pemain = 2
    max_pemain = 12
    bot = False
    timer = 60
    label_skor = "Poin"
    jeda_pada, jeda_hasil = ("fq_buka",), 7
    hint_aksi = '{"petunjuk": "teks"}, {"geser": 0..100}, {"kunci": true}, {"arah": "kiri"|"kanan"|null}'
    settings = [
        Setting("mode", "Mode", "pilihan", "otomatis",
                pilihan=[["otomatis", "Otomatis (tim kalau ≥ 4 pemain)"], ["tim", "Dua tim"], ["koop", "Kerja sama (satu tim)"]]),
        Setting("target_poin", "Poin untuk menang (mode tim)", "int", 10, 5, 25),
        Setting("ronde_koop", "Jumlah ronde (mode kerja sama)", "int", 8, 3, 15),
        Setting("sumber", "Sumber skala", "pilihan", "bank", grup="aturan",
                pilihan=[["bank", "Bank bawaan"], ["kustom", "Skala kustom"], ["campur", "Campur"]]),
        Setting("skala", "Skala kustom (satu per baris: kiri | kanan)", "teks", "", grup="aturan", cleaner=bersih_skala,
                jika={"sumber": ["kustom", "campur"]}, ket="Contoh: Dingin | Panas. Maksimal 100 baris, tiap sisi 1–30 huruf."),
    ]
    aturan = """
- Tiap ronde ada **skala** dua kutub (misalnya *Dingin ↔ Panas*) dan **target rahasia** di antara 0–100.
- **Pemberi petunjuk** (bergilir) melihat target lalu mengetik satu petunjuk (maksimal 40 huruf), misalnya "kopi tubruk".
- **Timnya** menggeser **jarum bersama** (semua anggota boleh menggeser, posisi terakhir yang dipakai). Siapa saja di tim boleh
  menekan **Kunci**.
- **Tim lawan** lalu menebak: target ada di **kiri** atau **kanan** jarum (suara terbanyak; seri = tidak menebak).
- **Poin** tim penebak: selisih ≤ 4 → **4**, ≤ 12 → **3**, ≤ 20 → **2**, selain itu 0. Tebakan arah lawan yang benar **+1**.
- **Mode tim** (bawaan kalau ≥ 4 pemain, dibagi acak & rata): tim bergiliran; yang pertama mencapai 10 poin menang (seri → ronde
  tambahan). **Mode kerja sama** (bawaan 2–3 pemain): 8 ronde, skor bersama; tim menang kalau rata-rata ≥ 2 poin per ronde.
- Waktu tiap langkah mengikuti waktu room (bawaan 60 detik). Waktu habis: petunjuk kosong, jarum dikunci di posisinya, lawan
  tidak menebak.
"""
    format_aksi = """- Fase `petunjuk` (pemberi): `{"petunjuk": "teks"}`.
- Fase `tebak` (tim penebak, selain pemberi): `{"geser": 0..100}` (boleh berkali-kali), `{"kunci": true}`.
- Fase `arah` (tim lawan): `{"arah": "kiri"}`, `{"arah": "kanan"}`, atau `{"arah": null}`."""

    # ------------------------------------------------------------ mode
    def is_koop(self, cfg):
        if "_koop" in cfg:
            return bool(cfg["_koop"])
        return cfg.get("mode") == "koop"

    def init(self, cfg, names, seed):
        n = len(names)
        cfg = dict(cfg)
        mode = cfg["mode"]
        koop = mode == "koop" or (mode == "otomatis" and n < 4) or (mode == "tim" and n < 4)
        cfg["_koop"] = koop
        urut = list(range(n))
        rng({"seed": seed}, "tim").shuffle(urut)
        tim = [sorted(urut)] if koop else [sorted(urut[0::2]), sorted(urut[1::2])]
        kustom = [b.split(" | ", 1) for b in (cfg["skala"] or "").splitlines() if " | " in b]
        sumber = cfg["sumber"]
        skala = kustom if sumber == "kustom" and len(kustom) >= 3 else (kustom + bank_skala() if sumber != "bank" else bank_skala())
        skala = [list(x) for x in skala]
        s: dict[str, Any] = {"seed": seed, "cfg": cfg, "names": list(names), "n": n, "koop": koop, "tim": tim,
                             "skor_tim": [0] * len(tim), "giliran_tim": 0, "ptr": [0] * len(tim), "ronde": 0,
                             "urut_skala": skala, "riwayat": [], "selesai": False, "menang": None, "n_aksi": [0] * n}
        rng(s, "skala").shuffle(s["urut_skala"])
        self._ronde_baru(s, [])
        return s

    def _ronde_baru(self, s, ev):
        s["ronde"] += 1
        t = s["giliran_tim"]
        anggota = s["tim"][t]
        s["pemberi"] = anggota[s["ptr"][t] % len(anggota)]
        s["skala_kini"] = list(s["urut_skala"][(s["ronde"] - 1) % len(s["urut_skala"])])
        s["target"] = rng(s, "target", s["ronde"]).randint(0, 100)
        s.update(petunjuk=None, jarum=50, fase="petunjuk", suara={}, penggeser=None)
        ev.append({"jenis": "fq_ronde", "ronde": s["ronde"], "pemberi": s["names"][s["pemberi"]],
                   "skala": list(s["skala_kini"])})

    def _penebak(self, s) -> list[int]:
        return [p for p in s["tim"][s["giliran_tim"]] if p != s["pemberi"]]

    def _lawan(self, s) -> list[int]:
        return [] if s["koop"] else list(s["tim"][1 - s["giliran_tim"]])

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        if s["selesai"]:
            return []
        f = s["fase"]
        if f == "petunjuk":
            return [s["pemberi"]]
        if f == "tebak":
            return self._penebak(s)
        return [p for p in self._lawan(s) if str(p) not in s["suara"]]

    def _view(self, s, target: bool):
        v = {"mode": "koop" if s["koop"] else "tim", "tim": [list(t) for t in s["tim"]], "skor_tim": list(s["skor_tim"]),
             "giliran_tim": s["giliran_tim"], "pemberi": s["pemberi"], "skala": list(s["skala_kini"]), "fase": s["fase"],
             "petunjuk": s["petunjuk"], "jarum": s["jarum"], "penggeser": s["penggeser"], "ronde": s["ronde"],
             "ronde_koop": s["cfg"]["ronde_koop"], "target_poin": s["cfg"]["target_poin"],
             "sudah_arah": sorted(int(k) for k in s["suara"]), "riwayat": [dict(r) for r in s["riwayat"][-6:]],
             "menang": s["menang"], "selesai": s["selesai"], "kunci_giliran": f"{s['ronde']}:{s['fase']}"}
        if target:
            v["target"] = s["target"]
        return v

    def public(self, s):
        return self._view(s, False)

    def full_view(self, s):
        return self._view(s, True)

    def observe(self, s, p):
        return {**self._view(s, p == s["pemberi"]), "saya": p, "nama_saya": s["names"][p], "aksi_saya": s["n_aksi"][p]}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        f = s["fase"]
        if f == "petunjuk":
            t = a.get("petunjuk")
            if not isinstance(t, str) or not " ".join(t.split()):
                raise ActionError('Kirim {"petunjuk": "teks"}.')
            return {"petunjuk": " ".join(t.split())[:PETUNJUK_MAKS]}
        if f == "tebak":
            if a.get("kunci") is True:
                return {"kunci": True}
            if "geser" in a:
                x = as_int(a["geser"], "posisi jarum")
                if not 0 <= x <= 100:
                    raise ActionError("Posisi jarum 0–100.")
                return {"geser": x}
            raise ActionError('Kirim {"geser": 0..100} atau {"kunci": true}.')
        arah = a.get("arah", "x")
        if arah not in ("kiri", "kanan", None):
            raise ActionError('Kirim {"arah": "kiri"}, {"arah": "kanan"}, atau {"arah": null}.')
        return {"arah": arah}

    def default(self, s, p):
        f = s["fase"]
        return {"petunjuk": "(tanpa petunjuk)"} if f == "petunjuk" else {"kunci": True} if f == "tebak" else {"arah": None}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        for p, a in sorted(actions.items()):
            if s["selesai"] or p not in self.pending(s):
                continue
            try:
                a = self.validate(s, p, a)
            except ActionError:
                a = self.default(s, p)
            s["n_aksi"][p] += 1
            self._satu(s, p, a, ev)
        return ev

    def _satu(self, s, p, a, ev):
        nm = s["names"]
        if "petunjuk" in a:
            s["petunjuk"], s["fase"] = a["petunjuk"], "tebak"
            ev.append({"jenis": "fq_petunjuk", "p": nm[p], "petunjuk": a["petunjuk"]})
            if not self._penebak(s):          # pengaman (tim satu orang): langsung kunci
                self._kunci(s, ev)
            return
        if "geser" in a:
            s["jarum"], s["penggeser"] = a["geser"], p
            return
        if "kunci" in a:
            ev.append({"jenis": "fq_kunci", "p": nm[p], "jarum": s["jarum"]})
            self._kunci(s, ev)
            return
        s["suara"][str(p)] = a["arah"]
        if all(str(q) in s["suara"] for q in self._lawan(s)):
            self._buka(s, ev)

    def _kunci(self, s, ev):
        if self._lawan(s):
            s["fase"] = "arah"
        else:
            self._buka(s, ev)

    def _buka(self, s, ev):
        t, nm = s["giliran_tim"], s["names"]
        poin = poin_jarak(s["target"], s["jarum"])
        s["skor_tim"][t] += poin
        kiri = sum(1 for x in s["suara"].values() if x == "kiri")
        kanan = sum(1 for x in s["suara"].values() if x == "kanan")
        arah = "kiri" if kiri > kanan else "kanan" if kanan > kiri else None
        benar = arah is not None and s["target"] != s["jarum"] and (arah == "kiri") == (s["target"] < s["jarum"])
        if benar:
            s["skor_tim"][1 - t] += 1
        r = {"ronde": s["ronde"], "tim": t, "pemberi": nm[s["pemberi"]], "skala": list(s["skala_kini"]),
             "petunjuk": s["petunjuk"], "target": s["target"], "jarum": s["jarum"], "poin": poin, "arah": arah,
             "arah_benar": benar}
        s["riwayat"].append(r)
        s["fase"] = "buka"
        ev.append({"jenis": "fq_buka", **{k: r[k] for k in ("target", "jarum", "poin", "arah", "arah_benar")}})
        # selesai?
        if s["koop"]:
            if s["ronde"] >= s["cfg"]["ronde_koop"]:
                s["menang"] = s["skor_tim"][0] >= 2 * s["ronde"]
                return self._akhir(s, ev)
        else:
            a, b = s["skor_tim"]
            if (max(a, b) >= s["cfg"]["target_poin"] and a != b) or s["ronde"] >= RONDE_TIM_MAKS:
                return self._akhir(s, ev)
        s["ptr"][t] += 1
        if not s["koop"]:
            s["giliran_tim"] = 1 - t
        self._ronde_baru(s, ev)

    def _akhir(self, s, ev):
        s["selesai"] = True
        ev.append({"jenis": "fq_akhir", "skor_tim": list(s["skor_tim"]), "menang": s["menang"]})

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        out = [0.0] * s["n"]
        for t, anggota in enumerate(s["tim"]):
            for p in anggota:
                out[p] = float(s["skor_tim"][t])
        return out

    def menang_tim(self, s):
        return bool(s["menang"])

    def skor_tim(self, s):
        return float(s["skor_tim"][0])

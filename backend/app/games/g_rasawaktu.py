"""Rasa Waktu: tebak durasi tanpa melihat jam.

Pemain menekan MULAI, menghitung dalam hati, lalu menekan lagi saat merasa durasinya sama dengan target. Durasi diukur
di browser masing-masing (selisih dua tekanan, ``performance.now()``), jadi koneksi lambat tidak berpengaruh; server
hanya menerima angka milidetiknya. Selama menghitung tidak ada angka apa pun di layar pemain (bar waktu room juga
disembunyikan lewat ``sembunyi_timer``).

Asal target: tetap, acak dalam rentang (dari seed), ditentukan pemain bergiliran, atau "tiru": tiap peserta merekam
durasi sesukanya lalu meniru rekaman peserta lain (lampu menyala sepanjang rekaman itu diputar di layar peniru).

Format: semua lawan semua, 1 lawan 1 bergiliran (babak sistem Swiss, duel dimainkan satu per satu sementara yang lain
menonton), tim lawan tim, dan turnamen gugur. Room memakai mode mandiri: tiap peserta beraksi sendiri-sendiri, jadi
status "sedang menghitung" langsung terlihat penonton.
"""

from __future__ import annotations

import math
from typing import Any

from .base import ActionError, Game, Setting, rng

TIM_NAMA = ["Merah", "Biru", "Hijau", "Kuning"]
POIN_PERINGKAT = [10, 7, 5, 4, 3, 2, 1]
JITU_MS = 100            # selisih < 0,1 detik = jitu
JITU_PERSEN = 3.0        # mode tiru: selisih < 3% = jitu
BONUS_JITU = 3
BONUS_PEMBERI = 2        # mode tiru (format semua): peniru rekamanmu meleset >= SULIT_PERSEN
SULIT_PERSEN = 20.0
MS_MAKS = 120_000
FORMAT = [["semua", "Semua lawan semua"], ["duel", "1 lawan 1 bergiliran"], ["tim", "Tim lawan tim"],
          ["turnamen", "Turnamen gugur"]]
TARGET = [["tetap", "Tetap"], ["acak", "Acak dalam rentang"], ["pemain", "Ditentukan pemain (bergiliran)"],
          ["tiru", "Tiru waktu pemain lain"]]


def _ms(v: Any) -> int | None:
    """Angka milidetik dari klien (None = menyerah / tidak ada)."""
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ActionError("durasi harus angka milidetik")
    if not math.isfinite(v):
        raise ActionError("durasi harus angka milidetik")
    return int(round(max(0.0, min(float(MS_MAKS), float(v)))))


def _cari_pasangan(pool: list[int], lawan: list[list[int]]) -> list[list[int]] | None:
    """Pasangkan pemain berurutan (yang atas dengan lawan terdekat di bawahnya) tanpa tanding ulang."""
    if not pool:
        return []
    a = pool[0]
    for j in range(1, len(pool)):
        b = pool[j]
        if b in lawan[a]:
            continue
        sisa = _cari_pasangan(pool[1:j] + pool[j + 1:], lawan)
        if sisa is not None:
            return [[a, b]] + sisa
    return None


class RasaWaktu(Game):
    id = "rasawaktu"
    nama = "Rasa Waktu"
    ringkas = ("Tebak durasi tanpa melihat jam: tekan mulai, hitung dalam hati, tekan lagi tepat di target. Semua lawan "
               "semua, 1 lawan 1, tim, atau turnamen, plus mode tiru waktu temanmu.")
    kategori = "simultan"
    min_pemain = 1
    max_pemain = 12
    mandiri = True
    bot = False
    timer = 90
    jeda_pada, jeda_hasil = ("rw_ronde",), 6.0
    label_skor = "Poin"
    sembunyi_timer = True
    settings = [
        Setting("format", "Format pertandingan", "pilihan", "semua", pilihan=FORMAT,
                ket="1 lawan 1 & turnamen: dua orang bertanding, yang lain menonton."),
        Setting("target_mode", "Asal target", "pilihan", "tetap", pilihan=TARGET,
                ket="Tiru: tiap peserta merekam durasi sesukanya (tanpa angka), lalu meniru rekaman peserta lain."),
        Setting("detik", "Target (detik)", "float", 5.0, 0.5, 60, jika={"target_mode": "tetap"}),
        Setting("min_detik", "Paling pendek (detik)", "float", 3.0, 0.5, 60, jika={"target_mode": ["acak", "pemain", "tiru"]}),
        Setting("maks_detik", "Paling panjang (detik)", "float", 12.0, 1.0, 60, jika={"target_mode": ["acak", "pemain", "tiru"]}),
        Setting("ronde", "Jumlah ronde", "int", 5, 1, 20, jika={"format": ["semua", "tim"]}),
        Setting("babak", "Jumlah babak duel", "int", 3, 1, 10, jika={"format": "duel"},
                ket="Tiap babak semua pemain dipasangkan dengan lawan sepadan (sistem Swiss, sebisa mungkin tidak bertemu "
                    "dua kali). Jumlah pemain ganjil: satu pemain bye (+1)."),
        Setting("bo", "Ronde per duel", "pilihan", "3", pilihan=[["1", "1 ronde"], ["3", "Best of 3"], ["5", "Best of 5"]],
                jika={"format": ["duel", "turnamen"]}),
        Setting("tim_jumlah", "Jumlah tim", "int", 2, 2, 4, jika={"format": "tim"}),
        Setting("tim_acak", "Tim diacak", "bool", False, jika={"format": "tim"},
                ket="Mati: tim dibagi selang-seling menurut urutan kursi."),
        Setting("tidak_lewat", "Tidak boleh lewat", "bool", False, grup="aturan",
                ket="Melebihi target = 0 poin (seperti kuis tebak harga)."),
        Setting("bip", "Bunyi bip di lampu tiru", "bool", True, grup="aturan", jika={"target_mode": "tiru"}),
        Setting("penonton_lihat", "Penonton melihat timer berjalan", "bool", True, grup="informasi",
                ket="Matikan kalau takut ada yang membisiki hitungan lewat Discord."),
        Setting("gangguan", "Mode gangguan", "bool", False, grup="kejutan",
                ket="Saat menghitung, layar menampilkan angka palsu dan kedipan acak untuk mengacaukan hitunganmu."),
    ]
    presets = [
        {"id": "jitu", "nama": "Detik Jitu", "ket": "Target acak 2–20 detik, tidak boleh lewat.",
         "nilai": {"tidak_lewat": True}},
        {"id": "kacau", "nama": "Kacau", "ket": "Mode gangguan + penonton tidak melihat timer.",
         "nilai": {"gangguan": True, "penonton_lihat": False}},
    ]
    aturan = """
**Tujuan:** tekan dua kali dengan jarak waktu **sepersis mungkin** dengan target, tanpa melihat jam.

1. Tekan **MULAI** (tombol besar di layar, **Spasi**, atau **Enter**), hitung dalam hati, lalu tekan lagi untuk
   **BERHENTI**. Klik di luar tombol tidak dihitung. Waktu diukur di browser-mu sendiri, jadi koneksi lambat tidak
   berpengaruh.
2. Selama menghitung tidak ada angka atau jam di layarmu (bar waktu room juga disembunyikan). Hasil semua peserta dibuka
   setelah semua selesai.

**Asal target**
- **Tetap** (misalnya 5 detik), **acak** dalam rentang, atau **ditentukan pemain** (bergiliran mengetik angka).
- **Tiru waktu:** tiap peserta merekam durasi sesukanya (juga tanpa angka). Lalu kamu melihat **lampu menyala** sepanjang
  rekaman peserta lain (sekali saja, ada bunyi bip), dan harus menirunya. Penilaian memakai selisih **persen**.

**Format**
- **Semua lawan semua:** tiap ronde yang paling dekat dapat 10 / 7 / 5 / 4 / 3 / 2 / 1 poin.
- **1 lawan 1 bergiliran:** tiap babak semua dipasangkan dengan lawan sepadan (sistem Swiss); duel dimainkan satu per
  satu sementara yang lain menonton. Menang duel = 1 poin. Jumlah ganjil: satu pemain bye (+1).
- **Tim lawan tim:** rata-rata selisih anggota tim; tim terbaik tiap ronde dapat poin terbanyak.
- **Turnamen gugur:** bagan duel; yang kalah menonton sampai final.
- Duel memakai 1 ronde, best of 3, atau best of 5. Ronde seri tidak dihitung.

**Bonus:** selisih di bawah 0,1 detik (mode tiru: di bawah 3%) = **Jitu +3**. Mode tiru di semua lawan semua: kalau
peniru rekamanmu meleset 20% atau lebih, kamu dapat **+2**. Opsi **tidak boleh lewat**: melebihi target = 0 poin.
"""
    format_aksi = """`{"mulai": true}` saat tekanan pertama (untuk status penonton), lalu `{"stop": 5012}` = durasi milidetik antara
dua tekanan (`{"stop": null}` = menyerah). Mode tiru: `{"rekam": 7300}` saat merekam. Penentu (asal target pemain):
`{"target": 7.5}` dalam detik."""

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        c = dict(cfg)
        lo, hi = sorted((float(c["min_detik"]), float(c["maks_detik"])))
        if hi - lo < 0.5:
            hi = lo + 0.5
        c["min_detik"], c["maks_detik"] = lo, hi
        fmt = c["format"]
        if fmt in ("duel", "turnamen") and n < 2:
            fmt = "semua"
        if fmt == "tim":
            c["tim_jumlah"] = max(2, min(int(c["tim_jumlah"]), n))
            if n < 2:
                fmt = "semua"
        s: dict[str, Any] = {
            "seed": seed, "names": list(names), "cfg": c, "fmt": fmt, "tmode": c["target_mode"],
            "skor": [0] * n, "galat": [[] for _ in range(n)], "jitu": [0] * n, "ronde_menang": [0] * n,
            "laga": None, "laga_no": 0, "ronde_id": 0, "fase": "main", "penentu": None, "giliran_penentu": 0,
            "target": None, "ref": [None] * n, "tiru_dari": [None] * n, "status": [None] * n, "hasil": [None] * n,
            "hasil_ronde": None, "riwayat": [], "langkah": 0, "selesai": False, "pemenang": None,
            "tim": None, "skor_tim": [], "galat_tim": [], "antre": [], "babak": 1, "duel_menang": [0] * n,
            "lawan": [[] for _ in range(n)], "sudah_bye": [], "urut": [], "bracket": [], "br": 0, "tahap": [0] * n,
            "juara": None,
        }
        urut = list(range(n))
        rng(s, "urut").shuffle(urut)
        s["urut"] = [urut.index(p) for p in range(n)]          # peringkat acak tetap (pemecah seri pemasangan)
        if fmt == "tim":
            k = c["tim_jumlah"]
            order = list(range(n))
            if c["tim_acak"]:
                rng(s, "tim").shuffle(order)
            tim = [0] * n
            for i, p in enumerate(order):
                tim[p] = i % k
            s["tim"], s["skor_tim"], s["galat_tim"] = tim, [0] * k, [[] for _ in range(k)]
        if fmt in ("semua", "tim"):
            s["laga"] = {"no": 1, "peserta": list(range(n)), "ronde": 1}
            self._mulai_ronde(s)
        elif fmt == "duel":
            self._laga_berikut(s)
        else:
            self._bagan_awal(s)
            self._laga_berikut(s)
        return s

    # ------------------------------------------------------------ ronde
    def _rentang_ms(self, s) -> tuple[int, int]:
        c = s["cfg"]
        return int(round(c["min_detik"] * 1000)), int(round(c["maks_detik"] * 1000))

    def _acak_ms(self, s, *kunci) -> int:
        lo, hi = self._rentang_ms(s)
        return int(round(rng(s, *kunci).uniform(lo, hi) / 100.0)) * 100

    def _mulai_ronde(self, s) -> None:
        peserta = s["laga"]["peserta"]
        n = len(s["names"])
        s["ronde_id"] += 1
        s["status"] = [("belum" if p in peserta else None) for p in range(n)]
        s["hasil"], s["ref"], s["tiru_dari"] = [None] * n, [None] * n, [None] * n
        s["target"], s["penentu"] = None, None
        t = s["tmode"]
        if t == "tetap":
            s["target"] = int(round(s["cfg"]["detik"] * 1000))
            s["fase"] = "main"
        elif t == "acak":
            s["target"] = self._acak_ms(s, "target", s["ronde_id"])
            s["fase"] = "main"
        elif t == "pemain":
            s["penentu"] = peserta[s["giliran_penentu"] % len(peserta)]
            s["giliran_penentu"] += 1
            s["fase"] = "atur"
        else:
            s["fase"] = "atur"

    def _siap_tiru(self, s) -> None:
        """Semua peserta sudah merekam: tentukan siapa meniru rekaman siapa, lalu masuk fase main."""
        peserta = s["laga"]["peserta"]
        m = len(peserta)
        if m == 1:
            s["tiru_dari"][peserta[0]] = peserta[0]
        else:
            geser = 1 + (s["ronde_id"] - 1) % (m - 1)
            for i, p in enumerate(peserta):
                s["tiru_dari"][p] = peserta[(i + geser) % m]
        for p in peserta:
            s["status"][p] = "belum"
        s["fase"] = "main"

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        if s["selesai"] or not s["laga"]:
            return []
        if s["fase"] == "atur" and s["tmode"] == "pemain":
            return [s["penentu"]]
        return [p for p in s["laga"]["peserta"] if s["status"][p] != "selesai"]

    def over(self, s):
        return s["selesai"]

    def _rata_persen(self, s, p) -> float:
        g = s["galat"][p]
        return sum(g) / len(g) if g else 100.0

    def scores(self, s):
        n = len(s["names"])
        f = s["fmt"]
        if f == "tim":
            return [float(s["skor_tim"][s["tim"][p]]) for p in range(n)]
        if f == "duel":
            return [float(x) for x in s["duel_menang"]]
        if f == "turnamen":
            return [float(x) for x in s["tahap"]]
        return [float(x) for x in s["skor"]]

    def tiebreak(self, s):
        n = len(s["names"])
        return [s["ronde_menang"][p] * 1000 - min(999.0, self._rata_persen(s, p)) for p in range(n)]

    # ------------------------------------------------------------ tampilan
    def _view(self, s, semua: bool) -> dict[str, Any]:
        n = s["names"]
        c = s["cfg"]
        laga = s["laga"]
        peserta = laga["peserta"] if laga else []
        v: dict[str, Any] = {
            "format": s["fmt"], "target_mode": s["tmode"], "fase": s["fase"], "ronde_id": s["ronde_id"],
            "langkah": s["langkah"], "ronde": laga["ronde"] if laga else 0,
            "ronde_total": c["ronde"] if s["fmt"] in ("semua", "tim") else None,
            "peserta": [n[p] for p in peserta], "status": {n[p]: s["status"][p] for p in peserta},
            "target": s["target"], "penentu": n[s["penentu"]] if s["penentu"] is not None else None,
            "min_detik": c["min_detik"], "maks_detik": c["maks_detik"], "tidak_lewat": c["tidak_lewat"],
            "penonton_lihat": c["penonton_lihat"], "bip": c["bip"], "gangguan": c["gangguan"],
            "skor": dict(zip(n, self.scores(s))), "hasil_ronde": s["hasil_ronde"], "riwayat": s["riwayat"][-20:],
            "selesai": s["selesai"], "pemenang": [n[p] for p in s["pemenang"]] if s["pemenang"] else None,
            "rata_persen": {n[p]: round(self._rata_persen(s, p), 1) for p in range(len(n)) if s["galat"][p]},
        }
        if s["fmt"] in ("duel", "turnamen") and laga:
            perlu = int(c["bo"]) // 2 + 1
            v["laga"] = {"no": laga["no"], "menang": {n[p]: laga["menang"][i] for i, p in enumerate(peserta)},
                         "perlu": perlu, "bo": int(c["bo"])}
        if s["fmt"] == "duel":
            v.update({"babak": min(s["babak"], c["babak"]), "babak_total": c["babak"],
                      "antre": [[n[a], n[b]] for a, b in s["antre"]], "duel_menang": dict(zip(n, s["duel_menang"]))})
        if s["fmt"] == "turnamen":
            nm = lambda p: n[p] if p is not None else None  # noqa: E731
            v["bracket"] = [[{"a": nm(m["a"]), "b": nm(m["b"]), "pemenang": nm(m["pemenang"]), "skor": list(m["skor"])}
                             for m in r] for r in s["bracket"]]
            v["juara"] = nm(s["juara"])
        if s["fmt"] == "tim":
            v.update({"tim": {n[p]: s["tim"][p] for p in range(len(n))}, "tim_nama": TIM_NAMA[:len(s["skor_tim"])],
                      "skor_tim": list(s["skor_tim"])})
        if semua:
            v["hasil_berjalan"] = {n[p]: s["hasil"][p] for p in peserta if s["status"][p] == "selesai"}
            if s["tmode"] == "tiru":
                v["rekaman"] = {n[p]: s["ref"][p] for p in peserta if s["ref"][p] is not None}
        return v

    def public(self, s):
        return self._view(s, False)

    def full_view(self, s):
        return self._view(s, True)

    def _tugas(self, s, p) -> str:
        if s["selesai"]:
            return "selesai"
        if not s["laga"] or p not in s["laga"]["peserta"]:
            return "nonton"
        if s["fase"] == "atur":
            if s["tmode"] == "pemain":
                return "atur_target" if p == s["penentu"] else "tunggu_penentu"
            return "rekam" if s["status"][p] != "selesai" else "tunggu"
        if s["status"][p] == "selesai":
            return "tunggu"
        return "tiru" if s["tmode"] == "tiru" else "tebak"

    def observe(self, s, p):
        v = self._view(s, False)
        tugas = self._tugas(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "tugas": tugas, "status_saya": s["status"][p],
                  "kunci_giliran": f"rw{s['ronde_id']}:{s['fase']}:{tugas}"})
        if s["fase"] == "main" and s["tmode"] == "tiru" and s["tiru_dari"][p] is not None:
            q = s["tiru_dari"][p]
            v["ref_ms"], v["ref_dari"] = s["ref"][q], s["names"][q]
        return v

    # ------------------------------------------------------------ validasi
    def validate(self, s, p, a):
        if s["selesai"] or p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Format aksi salah.")
        f, t = s["fase"], s["tmode"]
        if "target" in a:
            if not (f == "atur" and t == "pemain" and p == s["penentu"]):
                raise ActionError("Bukan giliranmu menentukan target.")
            x = a["target"]
            if x is None:
                return {"target": None}
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
                raise ActionError("Target harus angka detik.")
            c = s["cfg"]
            if not c["min_detik"] - 1e-9 <= x <= c["maks_detik"] + 1e-9:
                raise ActionError(f"Target harus antara {c['min_detik']:g} dan {c['maks_detik']:g} detik.")
            return {"target": int(round(float(x) * 10)) * 100}
        if s["status"][p] not in ("belum", "jalan"):
            raise ActionError("Kamu sudah selesai untuk ronde ini.")
        if a.get("mulai") is True and len(a) == 1:
            if f == "atur" and t == "pemain":
                raise ActionError("Tunggu target ditentukan.")
            return {"mulai": True}
        if "rekam" in a:
            if not (f == "atur" and t == "tiru"):
                raise ActionError("Bukan saatnya merekam.")
            ms = _ms(a["rekam"])
            lo, hi = self._rentang_ms(s)
            if ms is not None and ms < lo:
                raise ActionError(f"Rekamanmu terlalu pendek (minimal {lo / 1000:g} detik). Ulangi.")
            if ms is not None and ms > hi:
                raise ActionError(f"Rekamanmu terlalu panjang (maksimal {hi / 1000:g} detik). Ulangi.")
            return {"rekam": ms}
        if "stop" in a:
            if f != "main":
                raise ActionError("Bukan saatnya menebak.")
            return {"stop": _ms(a["stop"])}
        raise ActionError('Kirim {"mulai": true}, {"stop": milidetik}, {"rekam": milidetik}, atau {"target": detik}.')

    def default(self, s, p):
        if s["fase"] == "atur":
            return {"target": None} if s["tmode"] == "pemain" else {"rekam": None}
        return {"stop": None}

    # ------------------------------------------------------------ jalannya game
    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        for p, a in sorted(actions.items()):
            if s["selesai"]:
                break
            if "target" in a:
                s["target"] = a["target"] if a["target"] is not None else self._acak_ms(s, "penentu", s["ronde_id"])
                s["fase"] = "main"
                ev.append({"jenis": "rw_target", "pemain": n[p], "target": s["target"], "acak": a["target"] is None})
            elif "mulai" in a:
                s["status"][p] = "jalan"
            elif "rekam" in a:
                s["ref"][p] = a["rekam"] if a["rekam"] is not None else self._acak_ms(s, "rekam", s["ronde_id"], p)
                s["status"][p] = "selesai"
                if all(s["status"][q] == "selesai" for q in s["laga"]["peserta"]):
                    self._siap_tiru(s)
            elif "stop" in a:
                s["hasil"][p] = a["stop"]
                s["status"][p] = "selesai"
                if all(s["status"][q] == "selesai" for q in s["laga"]["peserta"]):
                    ev += self._akhir_ronde(s)
        s["langkah"] += 1
        return ev

    def _nilai(self, s, p) -> dict[str, Any]:
        """Hasil satu peserta di ronde ini."""
        tiru = s["tmode"] == "tiru"
        target = s["ref"][s["tiru_dari"][p]] if tiru else s["target"]
        ms = s["hasil"][p]
        r: dict[str, Any] = {"p": p, "target": target, "ms": ms, "gagal": ms is None}
        if ms is None:
            r.update(selisih=None, persen=100.0, lewat=False, jitu=False)
        else:
            sel = abs(ms - target)
            persen = sel * 100.0 / max(1, target)
            r.update(selisih=sel, persen=round(persen, 2), lewat=ms > target,
                     jitu=(persen < JITU_PERSEN) if tiru else (sel < JITU_MS))
        if tiru:
            r["dari"] = s["tiru_dari"][p]
        # kunci urutan: gagal paling bawah; "tidak boleh lewat" → yang lewat di bawah yang tidak lewat
        hangus = r["gagal"] or (s["cfg"]["tidak_lewat"] and r["lewat"])
        nilai = r["persen"] if tiru else (r["selisih"] if r["selisih"] is not None else math.inf)
        r["kunci"] = (2 if r["gagal"] else (1 if hangus else 0), nilai)
        r["hangus"] = hangus
        return r

    def _akhir_ronde(self, s) -> list[dict[str, Any]]:
        n = s["names"]
        laga = s["laga"]
        peserta = laga["peserta"]
        baris = sorted((self._nilai(s, p) for p in peserta), key=lambda r: (r["kunci"], s["urut"][r["p"]]))
        for r in baris:
            p = r["p"]
            s["galat"][p].append(min(r["persen"], 999.0))
            if r["jitu"] and not r["hangus"]:
                s["jitu"][p] += 1
        f = s["fmt"]
        label = self._label(s)
        ev: list[dict[str, Any]] = []
        info: dict[str, Any] = {}
        if f == "semua":
            # poin peringkat (seri = poin sama), bonus jitu, bonus pemberi (tiru)
            peringkat, sebelum = 0, None
            for i, r in enumerate(baris):
                if r["kunci"] != sebelum:
                    peringkat, sebelum = i, r["kunci"]
                r["poin"] = 0 if r["hangus"] else POIN_PERINGKAT[min(peringkat, len(POIN_PERINGKAT) - 1)]
                if r["jitu"] and not r["hangus"]:
                    r["poin"] += BONUS_JITU
            if s["tmode"] == "tiru" and len(peserta) > 1:
                for r in baris:
                    if r["gagal"] or r["persen"] >= SULIT_PERSEN:
                        q = r["dari"]
                        for r2 in baris:
                            if r2["p"] == q:
                                r2["poin"] += BONUS_PEMBERI
                                r2["bonus_pemberi"] = r2.get("bonus_pemberi", 0) + BONUS_PEMBERI
            for r in baris:
                s["skor"][r["p"]] += r["poin"]
            if baris and not baris[0]["hangus"]:
                s["ronde_menang"][baris[0]["p"]] += 1
        elif f == "tim":
            info = self._nilai_tim(s, baris)
        else:
            a, b = baris[0], baris[1]
            if a["kunci"] == b["kunci"] or (a["hangus"] and b["hangus"]):
                info = {"seri": True}
            else:
                i = peserta.index(a["p"])
                laga["menang"][i] += 1
                s["ronde_menang"][a["p"]] += 1
                info = {"pemenang_ronde": n[a["p"]]}
        hasil = {"ronde_id": s["ronde_id"], "label": label, "target_mode": s["tmode"], "info": info,
                 "baris": [{"nama": n[r["p"]], "target": r["target"], "ms": r["ms"], "selisih": r["selisih"],
                            "persen": r["persen"], "lewat": r["lewat"], "gagal": r["gagal"], "jitu": r["jitu"],
                            "hangus": r["hangus"], "poin": r.get("poin"), "bonus_pemberi": r.get("bonus_pemberi", 0),
                            "dari": n[r["dari"]] if r.get("dari") is not None else None} for r in baris]}
        s["hasil_ronde"] = hasil
        terbaik = baris[0]
        ringkas = {"label": label, "terbaik": n[terbaik["p"]], "selisih": terbaik["selisih"], "persen": terbaik["persen"]}
        if f == "tim":
            ringkas["tim"] = info.get("pemenang")
        s["riwayat"].append(ringkas)
        ev.append({"jenis": "rw_ronde", **ringkas, "seri": info.get("seri", False)})
        ev += self._lanjut(s)
        return ev

    def _nilai_tim(self, s, baris) -> dict[str, Any]:
        k = len(s["skor_tim"])
        nilai: list[list[float]] = [[] for _ in range(k)]
        for r in baris:
            nilai[s["tim"][r["p"]]].append(100.0 if r["hangus"] else r["persen"])
        rata = [sum(x) / len(x) if x else math.inf for x in nilai]
        urut = sorted(range(k), key=lambda t: rata[t])
        poin = [0] * k
        for i, t in enumerate(urut):
            setara = [u for u in range(k) if rata[u] == rata[t]]
            poin[t] = k - 1 - min(urut.index(u) for u in setara) if rata[t] != math.inf else 0
        for t in range(k):
            s["skor_tim"][t] += poin[t]
            if rata[t] != math.inf:
                s["galat_tim"][t].append(rata[t])
        return {"rata_tim": [round(x, 2) if x != math.inf else None for x in rata], "poin_tim": poin,
                "pemenang": TIM_NAMA[urut[0]] if rata[urut[0]] != math.inf else None}

    def _label(self, s) -> str:
        laga = s["laga"]
        f = s["fmt"]
        n = s["names"]
        if f in ("semua", "tim"):
            return f"Ronde {laga['ronde']}/{s['cfg']['ronde']}"
        duo = " vs ".join(n[p] for p in laga["peserta"])
        if f == "duel":
            return f"Babak {s['babak']} · {duo} · ronde {laga['ronde']}"
        return f"{self._nama_babak_bagan(s)} · {duo} · ronde {laga['ronde']}"

    def _nama_babak_bagan(self, s) -> str:
        total, size = 0, 2 * len(s["bracket"][0])
        while size > 1:
            total, size = total + 1, size // 2
        sisa = total - 1 - s["br"]
        return {0: "Final", 1: "Semifinal", 2: "Perempat final"}.get(sisa, f"Babak {s['br'] + 1}")

    # ------------------------------------------------------------ alur laga
    def _lanjut(self, s) -> list[dict[str, Any]]:
        f = s["fmt"]
        laga = s["laga"]
        ev: list[dict[str, Any]] = []
        if f in ("semua", "tim"):
            if laga["ronde"] < s["cfg"]["ronde"]:
                laga["ronde"] += 1
                self._mulai_ronde(s)
            else:
                ev += self._akhir(s)
            return ev
        perlu = int(s["cfg"]["bo"]) // 2 + 1
        a, b = laga["peserta"]
        wa, wb = laga["menang"]
        batas = int(s["cfg"]["bo"]) + 4
        if max(wa, wb) < perlu and laga["ronde"] < batas:
            laga["ronde"] += 1
            self._mulai_ronde(s)
            return ev
        if wa != wb:
            menang = a if wa > wb else b
        else:  # masih seri setelah batas ronde: rata-rata selisih persen di laga ini, lalu urutan acak tetap
            menang = min((a, b), key=lambda p: (sum(s["galat"][p][-laga["ronde"]:]), s["urut"][p]))
        kalah = b if menang == a else a
        n = s["names"]
        ev.append({"jenis": "rw_laga", "pemenang": n[menang], "kalah": n[kalah], "skor": [max(wa, wb), min(wa, wb)]})
        if f == "duel":
            s["duel_menang"][menang] += 1
            s["lawan"][a].append(b)
            s["lawan"][b].append(a)
        else:
            m = s["bracket"][s["br"]][laga["bagan"]]
            m["pemenang"] = menang
            m["skor"] = [wa, wb] if m["a"] == a else [wb, wa]
            s["tahap"][menang] += 1
        ev += self._laga_berikut(s)
        return ev

    def _laga_berikut(self, s) -> list[dict[str, Any]]:
        """Siapkan duel berikutnya (atau akhiri game). Event bye/akhir ditambahkan ke daftar yang dikembalikan."""
        ev: list[dict[str, Any]] = []
        if s["fmt"] == "duel":
            if not s["antre"]:
                if s["laga_no"] > 0:
                    s["babak"] += 1
                if s["babak"] > s["cfg"]["babak"]:
                    return self._akhir(s)
                self._pasangkan(s, ev)
            a, b = s["antre"].pop(0)
            self._laga_baru(s, a, b)
            return ev
        # turnamen
        while True:
            ronde = s["bracket"][s["br"]]
            sisa = [i for i, m in enumerate(ronde) if m["pemenang"] is None]
            if sisa:
                i = sisa[0]
                m = ronde[i]
                self._laga_baru(s, m["a"], m["b"])
                s["laga"]["bagan"] = i
                return ev
            pemenang = [m["pemenang"] for m in ronde]
            if len(pemenang) == 1:
                s["juara"] = pemenang[0]
                s["tahap"][pemenang[0]] += 1
                return ev + self._akhir(s)
            baru = []
            for j in range(0, len(pemenang), 2):
                baru.append(self._pertandingan(s, pemenang[j], pemenang[j + 1] if j + 1 < len(pemenang) else None))
            s["bracket"].append(baru)
            s["br"] += 1

    def _pertandingan(self, s, a, b) -> dict[str, Any]:
        m = {"a": a, "b": b, "pemenang": None, "skor": [0, 0]}
        if a is None or b is None:          # bye: langsung lolos
            m["pemenang"] = a if a is not None else b
            if m["pemenang"] is not None:
                s["tahap"][m["pemenang"]] += 1
        return m

    def _bagan_awal(self, s) -> None:
        n = len(s["names"])
        order = list(range(n))
        rng(s, "bagan").shuffle(order)
        size = 1
        while size < n:
            size *= 2
        slot = order + [None] * (size - n)
        s["bracket"] = [[self._pertandingan(s, slot[i], slot[size - 1 - i]) for i in range(size // 2)]]
        s["br"] = 0

    def _pasangkan(self, s, ev: list[dict[str, Any]]) -> None:
        """Satu babak sistem Swiss: urut menurut menang duel, pasangkan yang sepadan, hindari lawan yang sama
        (dicari dengan backtracking; kalau mustahil baru boleh tanding ulang)."""
        n = len(s["names"])
        urut = sorted(range(n), key=lambda p: (-s["duel_menang"][p], s["urut"][p]))
        bye, pasangan = None, None
        if n % 2 == 1:
            calon = [p for p in reversed(urut) if p not in s["sudah_bye"]] or list(reversed(urut))
            for c in calon:
                hasil = _cari_pasangan([q for q in urut if q != c], s["lawan"])
                if hasil is not None:
                    bye, pasangan = c, hasil
                    break
            if bye is None:
                bye = calon[0]
        pool = [q for q in urut if q != bye]
        if pasangan is None:
            pasangan = _cari_pasangan(pool, s["lawan"])
        if pasangan is None:                      # semua kemungkinan sudah pernah bertemu: pasangkan berurutan
            pasangan = [[pool[i], pool[i + 1]] for i in range(0, len(pool), 2)]
        if bye is not None:
            s["sudah_bye"].append(bye)
            s["duel_menang"][bye] += 1
            ev.append({"jenis": "rw_bye", "pemain": s["names"][bye], "babak": s["babak"]})
            s["riwayat"].append({"label": f"Babak {s['babak']}", "terbaik": s["names"][bye], "bye": True,
                                 "selisih": None, "persen": None})
        s["antre"] = pasangan

    def _laga_baru(self, s, a, b) -> None:
        s["laga_no"] += 1
        s["laga"] = {"no": s["laga_no"], "peserta": [a, b], "menang": [0, 0], "ronde": 1}
        self._mulai_ronde(s)

    def _akhir(self, s) -> list[dict[str, Any]]:
        s["selesai"] = True
        s["fase"] = "selesai"
        sk = self.scores(s)
        tb = self.tiebreak(s)
        top = max(sk)
        cal = [p for p, x in enumerate(sk) if x == top]
        if s["fmt"] != "tim":
            best = max(tb[p] for p in cal)
            cal = [p for p in cal if tb[p] == best]
        s["pemenang"] = cal
        n = s["names"]
        teks = (f"Tim {TIM_NAMA[s['tim'][cal[0]]]}" if s["fmt"] == "tim" else " & ".join(n[p] for p in cal))
        s["riwayat"].append({"label": "Selesai", "terbaik": teks, "selisih": None, "persen": None})
        return [{"jenis": "rw_akhir", "pemenang": teks}]

    def reveal(self, s):
        n = s["names"]
        return {"ringkas": {n[p]: {"percobaan": len(s["galat"][p]), "rata_persen": round(self._rata_persen(s, p), 1),
                                   "jitu": s["jitu"][p]} for p in range(len(n))}}

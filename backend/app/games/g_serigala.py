"""Serigala Semalam (gaya One Night Ultimate Werewolf): satu malam peran rahasia, diskusi di Discord, lalu voting.

Kartu = jumlah pemain + 3 (3 di tengah). Semua pemain beraksi bersamaan di malam hari (peran tanpa aksi menekan "Tidur"
supaya waktu menekan tidak membocorkan peran), lalu aksi diselesaikan berurutan: Serigala → Kaki Tangan → Peramal → Pencuri
→ Pembuat Onar → Pemabuk → Insomnia. Menang dihitung dari kartu akhir. Beberapa malam = beberapa babak; tiap malam anggota tim
pemenang +1 poin. Khusus manusia; semua pengocokan dari seed.
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

NAMA = {"serigala": "Serigala", "kaki": "Kaki Tangan", "peramal": "Peramal", "pencuri": "Pencuri", "onar": "Pembuat Onar",
        "pemabuk": "Pemabuk", "insomnia": "Insomnia", "badut": "Badut", "warga": "Warga"}
TAMBAHAN = [("pemabuk", 5), ("insomnia", 6), ("kaki", 7), ("badut", 8)]
TIM_SERIGALA = {"serigala", "kaki"}


def set_peran(cfg: dict, n: int) -> list[str]:
    kartu = ["serigala"] * int(cfg["serigala"]) + ["peramal", "pencuri", "onar"]
    for peran, mulai in TAMBAHAN:
        pilih = cfg.get(peran, "otomatis")
        if pilih == "ya" or (pilih == "otomatis" and n >= mulai):
            kartu.append(peran)
    while len(kartu) > n + 3:              # terlalu banyak peran untuk pemain sedikit: buang tambahan dari belakang
        kartu.pop()
    return kartu + ["warga"] * (n + 3 - len(kartu))


class SerigalaSemalam(Game):
    id = "serigala"
    nama = "Serigala Semalam"
    ringkas = "Peran rahasia dalam satu malam: serigala, peramal, pencuri, pembuat onar… Diskusi di Discord, lalu tunjuk serigalanya. Gaya One Night Werewolf, 3–10 orang."
    kategori = "simultan"
    min_pemain = 3
    max_pemain = 10
    bot = False
    timer = 30
    label_skor = "Poin"
    hint_aksi = 'tergantung fase & peran: {"siap": true}, {"tidur": true}, {"lihat_pemain": q}, {"curi": q}, {"tukar": [a, b]}, {"pilih": q}, …'
    settings = [
        Setting("malam", "Jumlah malam (babak)", "int", 3, 1, 5),
        Setting("siang_menit", "Lama diskusi siang (menit)", "int", 4, 2, 10),
        Setting("serigala", "Kartu serigala", "int", 2, 1, 2, grup="aturan"),
        Setting("pemabuk", "Pemabuk 🍺", "pilihan", "otomatis", grup="aturan",
                pilihan=[["otomatis", "Otomatis (mulai 5 pemain)"], ["ya", "Selalu"], ["tidak", "Tidak"]]),
        Setting("insomnia", "Insomnia 😳", "pilihan", "otomatis", grup="aturan",
                pilihan=[["otomatis", "Otomatis (mulai 6 pemain)"], ["ya", "Selalu"], ["tidak", "Tidak"]]),
        Setting("kaki", "Kaki Tangan 😈", "pilihan", "otomatis", grup="aturan",
                pilihan=[["otomatis", "Otomatis (mulai 7 pemain)"], ["ya", "Selalu"], ["tidak", "Tidak"]]),
        Setting("badut", "Badut 🤡", "pilihan", "otomatis", grup="aturan",
                pilihan=[["otomatis", "Otomatis (mulai 8 pemain)"], ["ya", "Selalu"], ["tidak", "Tidak"]]),
    ]
    aturan = """
- Kartu peran = jumlah pemain + 3 (3 kartu di **tengah**). Tiap pemain melihat kartunya sendiri.
- **Malam** (30 detik, semua menekan sesuatu supaya tidak ketahuan): 🐺 **Serigala** saling kenal (serigala tunggal boleh mengintip
  1 kartu tengah) · 😈 **Kaki Tangan** tahu siapa serigala · 🔮 **Peramal** melihat kartu 1 pemain atau 2 kartu tengah ·
  🦹 **Pencuri** menukar kartunya dengan kartu pemain lain lalu melihat kartu barunya · 🌀 **Pembuat Onar** menukar kartu dua pemain
  lain tanpa melihat · 🍺 **Pemabuk** menukar kartunya dengan kartu tengah tanpa melihat · 😳 **Insomnia** melihat kartunya di akhir
  malam · 🤡 **Badut** dan 🧑‍🌾 **Warga** tidur. Urutan: Serigala → Kaki Tangan → Peramal → Pencuri → Pembuat Onar → Pemabuk → Insomnia.
- **Siang**: diskusi di Discord (bawaan 4 menit; kalau semua menekan **Siap voting**, langsung voting). Boleh berbohong!
- **Voting** serentak: tunjuk satu pemain (bukan diri sendiri) atau abstain. Suara terbanyak dengan **minimal 2 suara** mati; seri =
  semua yang seri mati.
- **Menang** (dari kartu **akhir**): Warga menang kalau ada serigala yang mati, atau tidak ada serigala di antara pemain dan tidak
  ada yang mati. Tim serigala menang kalau ada serigala di antara pemain, tidak ada serigala yang mati, dan Badut tidak mati. Badut
  menang kalau dia mati. Kaki Tangan tanpa serigala di antara pemain menang kalau ada orang lain yang mati.
- Beberapa malam (bawaan 3): kartu dikocok ulang tiap malam; anggota tim pemenang +1 poin.
"""
    format_aksi = """- Fase `kartu` dan `siang`: `{"siap": true}`. Fase `hasil`: `{"siap": true}` (lanjut ke malam berikutnya).
- Malam: Serigala tunggal `{"intip": 0..2}`; Peramal `{"lihat_pemain": q}` / `{"lihat_tengah": [a, b]}`; Pencuri `{"curi": q}` /
  `{"curi": null}`; Pembuat Onar `{"tukar": [a, b]}` / `{"tukar": null}`; Pemabuk `{"tengah": 0..2}`; peran lain `{"tidur": true}`.
- Voting: `{"pilih": q}` atau `{"pilih": null}` (abstain)."""

    # ------------------------------------------------------------ util
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "malam_ke": 0,
                             "skor": [0] * n, "riwayat": [], "selesai": False, "hasil": None}
        self._malam_baru(s, [])
        return s

    def _malam_baru(self, s, ev):
        s["malam_ke"] += 1
        kartu = set_peran(s["cfg"], s["n"])
        rng(s, "kartu", s["malam_ke"]).shuffle(kartu)
        s["peran_main"] = sorted(set(kartu), key=list(NAMA).index)
        s["kartu_awal"], s["kartu"] = list(kartu), list(kartu)
        s["fase"], s["info"], s["suara"], s["mati"], s["tukar_log"] = "kartu", {}, {}, [], []
        ev.append({"jenis": "sg_malam", "malam": s["malam_ke"]})

    def _awal(self, s, p) -> str:
        return s["kartu_awal"][p]

    def _serigala_awal(self, s) -> list[int]:
        return [p for p in range(s["n"]) if s["kartu_awal"][p] == "serigala"]

    def _tengah(self, s, t) -> int:
        return s["n"] + t

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        return [] if s["selesai"] else list(range(s["n"]))

    def batas_waktu(self, s, p):
        return {"kartu": 20.0, "malam": 30.0, "siang": s["cfg"]["siang_menit"] * 60.0, "vote": 30.0, "hasil": 25.0}[s["fase"]]

    def _view(self, s, saya):
        n = s["n"]
        buka = saya == "semua" or s["fase"] == "hasil" or s["selesai"]
        v: dict[str, Any] = {"malam_ke": s["malam_ke"], "malam": s["cfg"]["malam"], "fase": s["fase"],
                             "peran_main": list(s["peran_main"]), "skor": list(s["skor"]),
                             "riwayat": [dict(r) for r in s["riwayat"][-5:]],
                             "kunci_giliran": f"{s['malam_ke']}:{s['fase']}"}
        if s["fase"] == "vote" or buka:
            v["sudah_pilih"] = sorted(int(k) for k in s["suara"]) if not buka else []
        if buka and s["hasil"]:
            v["hasil"] = dict(s["hasil"])
        if saya == "semua":
            v["kartu_awal"], v["kartu"] = list(s["kartu_awal"]), list(s["kartu"])
            v["info"] = {k: list(x) for k, x in s["info"].items()}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = {**self._view(s, p), "saya": p, "nama_saya": s["names"][p]}
        v["peran_saya"] = self._awal(s, p)
        v["info_saya"] = list(s["info"].get(str(p), []))
        if s["fase"] == "malam":
            v["aksi_malam"] = self._jenis_aksi(s, p)
        return v

    def _jenis_aksi(self, s, p) -> str:
        r = self._awal(s, p)
        if r == "serigala":
            return "intip" if len(self._serigala_awal(s)) == 1 else "tidur"
        return {"peramal": "lihat", "pencuri": "curi", "onar": "tukar", "pemabuk": "tengah"}.get(r, "tidur")

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Game sudah selesai.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        n, f = s["n"], s["fase"]
        if f in ("kartu", "siang", "hasil"):
            if a.get("siap") is not True:
                raise ActionError('Kirim {"siap": true}.')
            return {"siap": True}
        if f == "vote":
            q = a.get("pilih", "x")
            if q is None:
                return {"pilih": None}
            q = as_int(q, "pilih")
            if not 0 <= q < n or q == p:
                raise ActionError("Pilih pemain lain (atau abstain).")
            return {"pilih": q}
        jenis = self._jenis_aksi(s, p)

        def pemain_lain(x, nama):
            q = as_int(x, nama)
            if not 0 <= q < n or q == p:
                raise ActionError("Pilih pemain lain.")
            return q

        def kartu_tengah(x):
            t = as_int(x, "kartu tengah")
            if not 0 <= t < 3:
                raise ActionError("Kartu tengah 0, 1, atau 2.")
            return t
        if jenis == "tidur":
            if a.get("tidur") is not True:
                raise ActionError('Peranmu tidur malam ini: kirim {"tidur": true}.')
            return {"tidur": True}
        if jenis == "intip":
            return {"intip": kartu_tengah(a.get("intip"))}
        if jenis == "lihat":
            if "lihat_pemain" in a:
                return {"lihat_pemain": pemain_lain(a["lihat_pemain"], "pemain")}
            x = a.get("lihat_tengah")
            if not isinstance(x, (list, tuple)) or len(x) != 2:
                raise ActionError('Peramal: {"lihat_pemain": q} atau {"lihat_tengah": [a, b]}.')
            t1, t2 = kartu_tengah(x[0]), kartu_tengah(x[1])
            if t1 == t2:
                raise ActionError("Pilih dua kartu tengah yang berbeda.")
            return {"lihat_tengah": sorted([t1, t2])}
        if jenis == "curi":
            if "curi" not in a:
                raise ActionError('Pencuri: {"curi": q} atau {"curi": null}.')
            return {"curi": None if a["curi"] is None else pemain_lain(a["curi"], "curi")}
        if jenis == "tukar":
            x = a.get("tukar", "x")
            if x is None:
                return {"tukar": None}
            if not isinstance(x, (list, tuple)) or len(x) != 2:
                raise ActionError('Pembuat Onar: {"tukar": [a, b]} atau {"tukar": null}.')
            q1, q2 = pemain_lain(x[0], "pemain"), pemain_lain(x[1], "pemain")
            if q1 == q2:
                raise ActionError("Pilih dua pemain yang berbeda.")
            return {"tukar": [q1, q2]}
        return {"tengah": kartu_tengah(a.get("tengah"))}

    def default(self, s, p):
        f = s["fase"]
        if f in ("kartu", "siang", "hasil"):
            return {"siap": True}
        if f == "vote":
            return {"pilih": None}
        return {"tidur": {"tidur": True}, "intip": {"intip": 0}, "lihat": {"lihat_tengah": [0, 1]}, "curi": {"curi": None},
                "tukar": {"tukar": None}, "tengah": {"tengah": 0}}[self._jenis_aksi(s, p)]

    def _resolusi(self, s, aksi):
        n, k, nm = s["n"], s["kartu"], s["names"]
        info: dict[str, list[str]] = {str(p): [] for p in range(n)}
        tampil = lambda x: NAMA[x]  # noqa: E731
        serigala = self._serigala_awal(s)
        for p in serigala:
            if len(serigala) == 2:
                info[str(p)].append(f"Serigala lain: {nm[[q for q in serigala if q != p][0]]}.")
            else:
                t = aksi[p].get("intip", 0)
                info[str(p)].append(f"Kamu serigala tunggal. Kartu tengah {t + 1}: {tampil(k[self._tengah(s, t)])}.")
        for p in range(n):
            if self._awal(s, p) == "kaki":
                info[str(p)].append("Serigala: " + (", ".join(nm[q] for q in serigala) if serigala else "tidak ada di antara pemain.") )
        for p in range(n):
            if self._awal(s, p) == "peramal":
                a = aksi[p]
                if "lihat_pemain" in a:
                    q = a["lihat_pemain"]
                    info[str(p)].append(f"Kartu {nm[q]}: {tampil(k[q])}.")
                else:
                    t1, t2 = a["lihat_tengah"]
                    info[str(p)].append(f"Kartu tengah {t1 + 1}: {tampil(k[self._tengah(s, t1)])}, kartu tengah {t2 + 1}: {tampil(k[self._tengah(s, t2)])}.")
        for p in range(n):
            if self._awal(s, p) == "pencuri":
                q = aksi[p].get("curi")
                if q is None:
                    info[str(p)].append("Kamu tidak mencuri.")
                else:
                    k[p], k[q] = k[q], k[p]
                    s["tukar_log"].append(f"Pencuri ({nm[p]}) menukar kartunya dengan {nm[q]}")
                    info[str(p)].append(f"Kamu mencuri kartu {nm[q]}: sekarang kamu {tampil(k[p])}.")
        for p in range(n):
            if self._awal(s, p) == "onar":
                x = aksi[p].get("tukar")
                if x is None:
                    info[str(p)].append("Kamu tidak menukar.")
                else:
                    a1, a2 = x
                    k[a1], k[a2] = k[a2], k[a1]
                    s["tukar_log"].append(f"Pembuat Onar ({nm[p]}) menukar kartu {nm[a1]} dan {nm[a2]}")
                    info[str(p)].append(f"Kamu menukar kartu {nm[a1]} dan {nm[a2]}.")
        for p in range(n):
            if self._awal(s, p) == "pemabuk":
                t = aksi[p].get("tengah", 0)
                c = self._tengah(s, t)
                k[p], k[c] = k[c], k[p]
                s["tukar_log"].append(f"Pemabuk ({nm[p]}) menukar kartunya dengan kartu tengah {t + 1}")
                info[str(p)].append(f"Kamu menukar kartumu dengan kartu tengah {t + 1} (tanpa melihat).")
        for p in range(n):
            if self._awal(s, p) == "insomnia":
                info[str(p)].append(f"Di akhir malam kartumu: {tampil(k[p])}.")
        s["info"] = info

    def _pemenang(self, s) -> tuple[list[int], list[str]]:
        n, k, mati = s["n"], s["kartu"], set(s["mati"])
        serigala = [p for p in range(n) if k[p] == "serigala"]
        serigala_mati = any(k[p] == "serigala" for p in mati)
        badut_mati = any(k[p] == "badut" for p in mati)
        warga = serigala_mati or (not serigala and not mati)
        tim_serigala = bool(serigala) and not serigala_mati and not badut_mati
        menang, tim = [], []
        if warga:
            tim.append("warga")
        if tim_serigala:
            tim.append("serigala")
        if badut_mati:
            tim.append("badut")
        for p in range(n):
            r = k[p]
            if r == "serigala":
                ok = tim_serigala
            elif r == "kaki":
                ok = tim_serigala if serigala else any(q != p for q in mati)
                if ok and not serigala and "kaki" not in tim:
                    tim.append("kaki")
            elif r == "badut":
                ok = p in mati
            else:
                ok = warga
            if ok:
                menang.append(p)
        return menang, tim

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        n, nm = s["n"], s["names"]
        aksi = {}
        for p in range(n):
            try:
                aksi[p] = self.validate(s, p, actions.get(p))
            except ActionError:
                aksi[p] = self.default(s, p)
        f = s["fase"]
        if f == "kartu":
            s["fase"] = "malam"
        elif f == "malam":
            self._resolusi(s, aksi)
            s["fase"] = "siang"
            ev.append({"jenis": "sg_siang", "malam": s["malam_ke"]})
        elif f == "siang":
            s["fase"] = "vote"
        elif f == "vote":
            s["suara"] = {str(p): aksi[p]["pilih"] for p in range(n)}
            hit: dict[int, int] = {}
            for q in s["suara"].values():
                if q is not None:
                    hit[q] = hit.get(q, 0) + 1
            m = max(hit.values(), default=0)
            s["mati"] = sorted(q for q, c in hit.items() if c == m) if m >= 2 else []
            menang, tim = self._pemenang(s)
            for p in menang:
                s["skor"][p] += 1
            s["hasil"] = {"malam": s["malam_ke"], "kartu_awal": list(s["kartu_awal"]), "kartu": list(s["kartu"]),
                          "tukar": list(s["tukar_log"]), "suara": dict(s["suara"]), "mati": list(s["mati"]),
                          "menang": menang, "tim": tim, "info": {kk: list(x) for kk, x in s["info"].items()}}
            s["riwayat"].append({"malam": s["malam_ke"], "mati": [nm[q] for q in s["mati"]], "tim": tim,
                                 "menang": [nm[p] for p in menang]})
            ev.append({"jenis": "sg_vote", "suara": {nm[p]: (nm[q] if q is not None else None) for p, q in
                                                       ((int(a), b) for a, b in s["suara"].items())},
                       "mati": [nm[q] for q in s["mati"]]})
            ev.append({"jenis": "sg_menang", "tim": tim, "pemenang": [nm[p] for p in menang]})
            if s["malam_ke"] >= s["cfg"]["malam"]:
                s["selesai"] = True
            else:
                s["fase"] = "hasil"
        elif f == "hasil":
            self._malam_baru(s, ev)
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def reveal(self, s):
        return {"riwayat": [dict(r) for r in s["riwayat"]], "hasil": dict(s["hasil"]) if s["hasil"] else None}

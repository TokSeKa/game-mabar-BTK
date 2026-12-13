"""Catur: aturan FIDE lengkap (rokade, en passant, promosi, skakmat, remis pat / 50 langkah / pengulangan 3 kali / materi
kurang), jam catur dengan tambahan waktu, tawaran remis, dan varian Catur960. Warna dibagi acak (rng) kecuali diatur.
Langkah gaya UCI ("e2e4", "e7e8q").
"""

from __future__ import annotations

from typing import Any

from . import catur_mesin as cm
from .base import ActionError, Game, Setting, rng

BATAS_LANGKAH = 300          # pengaman: setelah 300 langkah penuh dianggap remis
TAWAR_MAKS = 3               # tawaran remis per pemain per match
JAM = {"3+2": (3, 2), "5+3": (5, 3), "10+0": (10, 0), "15+10": (15, 10)}
CARA_TEKS = {"skakmat": "skakmat", "pat": "remis (pat)", "materi": "remis (materi tidak cukup)", "50langkah": "remis (50 langkah)",
             "ulang": "remis (posisi berulang 3×)", "batas": "remis (batas langkah)", "menyerah": "menyerah", "sepakat": "remis (sepakat)",
             "waktu": "waktu habis", "waktu_remis": "remis (waktu habis, lawan tidak bisa skakmat)"}


class Catur(Game):
    id = "catur"
    nama = "Catur"
    ringkas = "Catur klasik dengan aturan lengkap, jam catur, tawaran remis, dan varian Catur960. Lawan teman atau bot."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 2
    bot = True
    bot_langkah = 100_000
    timer = 60
    label_skor = "Poin"
    hint_aksi = '{"langkah": "e2e4"} (promosi: "e7e8q"), {"remis": "tawar"|"terima"|"tolak"}, atau {"menyerah": true}'
    settings = [
        Setting("jam", "Jam catur", "pilihan", "10+0",
                pilihan=[["3+2", "3 menit + 2 detik"], ["5+3", "5 menit + 3 detik"], ["10+0", "10 menit"],
                         ["15+10", "15 menit + 10 detik"], ["tanpa", "Tanpa jam (waktu per langkah)"]],
                ket="Bank waktu tiap pemain + tambahan detik setiap selesai melangkah. Waktu habis = kalah."),
        Setting("putih", "Yang memegang putih", "pilihan", "acak",
                pilihan=[["acak", "Acak"], ["pertama", "Kursi pertama"], ["kedua", "Kursi kedua"]], grup="aturan"),
        Setting("c960", "Catur960 (Fischer Random)", "bool", False, grup="aturan",
                ket="Bidak belakang diacak (salah satu dari 960 susunan, sama untuk kedua sisi). Rokade: raja ke kotak bentengnya."),
    ]
    aturan = """
- Aturan catur standar (FIDE). Putih jalan duluan; **warna dibagi acak** (bisa diatur). Pion maju satu (dua dari baris awal),
  makan serong; **en passant** berlaku.
- **Rokade** pendek/panjang kalau raja dan benteng belum pernah bergerak, kotak di antaranya kosong, dan raja tidak sedang,
  melewati, atau berakhir di kotak yang diserang. Pion yang sampai baris terakhir **promosi** (ratu, benteng, gajah, atau kuda;
  waktu habis saat memilih = ratu).
- **Skakmat** = menang (1 poin). **Remis** (½ poin) kalau pat, 50 langkah tanpa makan/gerak pion, posisi sama muncul 3 kali,
  materi tidak cukup untuk skakmat, atau kedua pemain **sepakat remis** (tawarkan saat giliranmu; lawan menerima, menolak,
  atau menolak dengan langsung melangkah; maksimal 3 tawaran per pemain). Boleh **menyerah**. Pengaman: 300 langkah = remis.
- **Jam catur** (bawaan 10 menit): jam pemain berjalan saat gilirannya; pilihan 3+2, 5+3, 15+10 menambah detik setiap selesai
  melangkah. **Waktu habis = kalah**, kecuali lawan tinggal raja (atau raja + satu kuda/gajah) → remis. Tanpa jam: waktu per
  langkah mengikuti room; waktu habis = langkah otomatis.
- **Catur960** (opsional): bidak belakang diacak dengan gajah di warna kotak berbeda dan raja di antara kedua benteng. Rokade
  tetap berakhir dengan raja di g/c dan benteng di f/d; untuk rokade ketuk raja lalu benteng sendiri.
"""
    format_aksi = """`{"langkah": "e2e4"}` gaya UCI (kotak asal + kotak tujuan, promosi tambah huruf: `"e7e8q"`). Rokade = gerak raja
dua kotak (`"e1g1"`); di Catur960 raja ke kotak bentengnya (`"b1a1"`). Semua langkah sah ada di `langkah_legal()`.
Remis: `{"remis": "tawar"}` (boleh digabung dengan langkah: `{"langkah": "e2e4", "remis": "tawar"}`), lalu lawan menjawab
`{"remis": "terima"}` atau `{"remis": "tolak"}` (melangkah biasa juga berarti menolak). `{"menyerah": true}` untuk menyerah."""
    format_info = """```
{ "papan": "RNBQKBNRPPPPPPPP................................pppppppprnbqkbnr",   # a1..h1, a2..h2, ..., a8..h8
  "jalan": "w" | "b", "putih": 0, "giliran": 0, "skak": false, "riwayat": ["e4", "e5", "Nf3"],
  "terakhir": "g1f3", "jam": [600.0, 594.5] | null, "tawaran": null | 0 | 1, "c960": false, "nomor960": null,
  "hasil": null | {"jenis": "skakmat" | "pat" | "waktu" | ..., "pemenang": 0 | 1 | null} }
```"""
    lib_docs = [
        {"nama": "langkah_legal", "jenis": "fungsi", "tanda": "langkah_legal()", "ket": 'Semua langkah sah sekarang, misalnya ["e2e4", "g1f3", ...]. Sama dengan langkah_sah().'},
        {"nama": "evaluasi", "jenis": "fungsi", "tanda": "evaluasi()",
         "ket": "Nilai posisi sekarang dari sisimu dalam centipawn (100 = satu pion): materi + bonus posisi sederhana."},
        {"nama": "coba", "jenis": "fungsi", "tanda": "coba(m)",
         "ket": 'Akibat langkah m tanpa menjalankannya: {"evaluasi": nilai posisi sesudahnya dari sisimu, "materi": selisih materi, '
                '"skak": bool, "skakmat": bool, "remis": bool, "dimakan": nilai bidak yang dimakan, "balasan_terburuk": materi setelah balasan terbaik lawan}.'},
        {"nama": "terbaik", "jenis": "fungsi", "tanda": "terbaik(kedalaman)",
         "ket": 'Pencarian minimax alfa-beta sedalam 1–3 ply: {"langkah": "e2e4", "nilai": centipawn dari sisimu}. Saat unggul, langkah yang mengulang posisi dihindari.'},
        {"nama": "tawaran", "jenis": "fungsi", "tanda": "tawaran()", "ket": "True kalau lawan sedang menawarkan remis (jawab dengan {\"remis\": \"terima\"} atau melangkah)."},
        {"nama": "warna_saya", "jenis": "fungsi", "tanda": "warna_saya()", "ket": '"w" (putih) atau "b" (hitam).'},
        {"nama": "bidak_di", "jenis": "fungsi", "tanda": "bidak_di(k)", "ket": 'Isi kotak k ("e4"): huruf bidak (besar = putih) atau ".".'},
        {"nama": "langkah_sah", "jenis": "fungsi", "tanda": "langkah_sah()", "ket": "Sama dengan langkah_legal()."},
    ]
    templates = [
        {"id": "mudah", "nama": "Mudah", "ket": "Minimax 2 ply: melihat langkahnya dan balasan terbaik lawan. Menerima remis kalau tertinggal.",
         "kode": '''
def aksi():
    if tawaran() and evaluasi() < -300:
        return {"remis": "terima"}
    return {"langkah": terbaik(2)["langkah"]}
'''},
        {"id": "sedang", "nama": "Sedang", "ket": "Minimax 3 ply dengan pemangkasan alfa-beta. Menerima remis kalau tertinggal.",
         "kode": '''
def aksi():
    if tawaran() and evaluasi() < -200:
        return {"remis": "terima"}
    return {"langkah": terbaik(3)["langkah"]}
'''},
        {"id": "rakus", "nama": "Rakus", "ket": "Contoh memakai coba(): skakmat kalau bisa; kalau tidak, makan bidak paling berharga.",
         "kode": '''
def aksi():
    terbaik_m, nilai = None, -99999
    for m in langkah_legal():
        c = coba(m)
        n = 100000 if c["skakmat"] else c["dimakan"] * 1000 + c["evaluasi"]
        if n > nilai:
            terbaik_m, nilai = m, n
    return {"langkah": terbaik_m}
'''},
    ]

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        r = {"seed": seed}
        nomor = rng(r, "catur960").randrange(960) if cfg["c960"] else None
        pos = cm.posisi_awal(cm.susunan_960(nomor) if nomor is not None else None)
        pos.pop("_raja", None)
        if cfg["putih"] == "acak":
            putih = rng(r, "putih").randrange(2)
        else:
            putih = 0 if cfg["putih"] == "pertama" else 1
        jam = JAM.get(cfg["jam"])
        return {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": 2, "pos": pos, "putih": putih, "nomor960": nomor,
                "ulang": {cm.kunci_posisi(pos): 1}, "riwayat": [], "langkah_uci": [], "hasil": None, "selesai": False,
                "jam": [jam[0] * 60.0] * 2 if jam else None, "tambah": jam[1] if jam else 0, "jatuh": None,
                "tawaran": None, "tawar_sisa": [TAWAR_MAKS, TAWAR_MAKS], "aksi": 0}

    def _p_jalan(self, s) -> int:
        return s["putih"] if s["pos"]["jalan"] == "w" else 1 - s["putih"]

    # ------------------------------------------------------------ jam catur
    def batas_waktu(self, s, p):
        if not s.get("jam") or s["selesai"]:
            return None
        return max(0.1, s["jam"][p])

    def pakai_waktu(self, s, dipakai):
        if not s.get("jam") or s["selesai"]:
            return
        for p, t in dipakai.items():
            t = max(0.0, float(t))
            if t >= s["jam"][p] - 0.05:
                s["jam"][p] = 0.0
                s["jatuh"] = p
            else:
                s["jam"][p] = round(s["jam"][p] - t, 1)

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else [self._p_jalan(s)]

    def _view(self, s):
        pos = s["pos"]
        return {"papan": pos["papan"], "jalan": pos["jalan"], "putih": s["putih"], "giliran": self._p_jalan(s) if not s["selesai"] else None,
                "skak": cm.skak(pos), "riwayat": list(s["riwayat"]), "terakhir": s["langkah_uci"][-1] if s["langkah_uci"] else None,
                "materi": cm.materi(pos["papan"]), "hasil": dict(s["hasil"]) if s["hasil"] else None, "selesai": s["selesai"],
                "jam": list(s["jam"]) if s["jam"] else None, "tambah": s["tambah"], "tawaran": s["tawaran"],
                "tawar_sisa": list(s["tawar_sisa"]), "c960": pos.get("c960", False), "nomor960": s["nomor960"],
                "kunci_giliran": f"{len(s['langkah_uci'])}:{s['aksi']}"}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s)

    def observe(self, s, p):
        v = {**self._view(s), "saya": p, "nama_saya": s["names"][p]}
        if not s["selesai"] and self._p_jalan(s) == p:
            v["sah"] = cm.langkah_sah(s["pos"])
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if isinstance(a, str):
            a = {"langkah": a}
        if not isinstance(a, dict):
            raise ActionError('Kirim {"langkah": "e2e4"}.')
        if a.get("menyerah") is True:
            return {"menyerah": True}
        remis = a.get("remis")
        if remis is not None:
            if remis not in ("tawar", "terima", "tolak"):
                raise ActionError('remis harus "tawar", "terima", atau "tolak".')
            if remis in ("terima", "tolak"):
                if s["tawaran"] != 1 - p:
                    raise ActionError("Tidak ada tawaran remis dari lawan.")
                return {"remis": remis}
            if s["tawaran"] is not None:
                raise ActionError("Masih ada tawaran remis yang belum dijawab.")
            if s["tawar_sisa"][p] <= 0:
                raise ActionError(f"Tawaran remis sudah {TAWAR_MAKS} kali.")
            if a.get("langkah") is None:
                return {"remis": "tawar"}
        m = a.get("langkah")
        if not isinstance(m, str):
            raise ActionError('Kirim {"langkah": "e2e4"}.')
        m = m.strip().lower()
        sah = cm.langkah_sah(s["pos"])
        if m not in sah and len(m) == 4 and m + "q" in sah:
            m += "q"                                  # promosi tanpa huruf → ratu
        if m not in sah:
            raise ActionError(f"Langkah {m} tidak sah.")
        return {"langkah": m, "remis": "tawar"} if remis == "tawar" else {"langkah": m}

    def default(self, s, p):
        """Langkah otomatis saat waktu habis: makan bidak paling berharga atau promosi (selalu ratu); kalau tidak ada,
        langkah sah pertama."""
        pos = s["pos"]
        sah = cm.langkah_sah(pos)

        def untung(m: str) -> int:
            c = pos["papan"][cm.indeks(m[2:4])]
            n = cm.NILAI.get(c.lower(), 0) if c != "." and not cm.adalah_rokade(pos, m) else 0
            if len(m) == 5:
                n += cm.NILAI[m[4]] - 1
            return n if n > 0 else -1
        best = max(sah, key=lambda m: (untung(m), -sah.index(m)))
        return {"langkah": best}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        p = self._p_jalan(s)
        nm = s["names"]
        s["aksi"] += 1
        if s.get("jatuh") is not None:
            q = s["jatuh"]
            warna_lawan = "b" if q == s["putih"] else "w"
            if cm.sisi_kurang(s["pos"]["papan"], warna_lawan):
                return self._akhir(s, "waktu_remis", None, ev)
            return self._akhir(s, "waktu", 1 - q, ev)
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
        if "menyerah" in a:
            return self._akhir(s, "menyerah", 1 - p, ev)
        if a.get("remis") == "terima":
            ev.append({"jenis": "ct_remis", "p": nm[p], "jawab": "terima"})
            return self._akhir(s, "sepakat", None, ev)
        if a.get("remis") == "tolak":
            s["tawaran"] = None
            ev.append({"jenis": "ct_remis", "p": nm[p], "jawab": "tolak"})
            return ev
        if a.get("remis") == "tawar" and "langkah" not in a:
            s["tawaran"] = p
            s["tawar_sisa"][p] -= 1
            ev.append({"jenis": "ct_remis", "p": nm[p], "jawab": "tawar"})
            return ev
        if s["tawaran"] == 1 - p:
            s["tawaran"] = None                      # melangkah = menolak tawaran lawan
            ev.append({"jenis": "ct_remis", "p": nm[p], "jawab": "tolak"})
        pos = s["pos"]
        m = a["langkah"]
        notasi = cm.san(pos, m)
        baru = cm.jalankan(pos, m)
        s["pos"] = baru
        s["riwayat"].append(notasi)
        s["langkah_uci"].append(m)
        if s["jam"]:
            s["jam"][p] = round(s["jam"][p] + s["tambah"], 1)
        k = cm.kunci_posisi(baru)
        s["ulang"][k] = s["ulang"].get(k, 0) + 1
        ev.append({"jenis": "ct_langkah", "p": nm[p], "san": notasi, "uci": m})
        if a.get("remis") == "tawar":
            s["tawaran"] = p
            s["tawar_sisa"][p] -= 1
            ev.append({"jenis": "ct_remis", "p": nm[p], "jawab": "tawar"})
        sah = cm.langkah_sah(baru)
        if not sah:
            return self._akhir(s, "skakmat" if cm.skak(baru) else "pat", p if cm.skak(baru) else None, ev)
        if cm.materi_kurang(baru["papan"]):
            return self._akhir(s, "materi", None, ev)
        if baru["setengah"] >= 100:
            return self._akhir(s, "50langkah", None, ev)
        if s["ulang"][k] >= 3:
            return self._akhir(s, "ulang", None, ev)
        if baru["langkah_ke"] > BATAS_LANGKAH:
            return self._akhir(s, "batas", None, ev)
        return ev

    def _akhir(self, s, jenis, pemenang, ev):
        s["selesai"] = True
        s["tawaran"] = None
        s["hasil"] = {"jenis": jenis, "pemenang": pemenang}
        ev.append({"jenis": "ct_akhir", "cara": jenis, "teks": CARA_TEKS.get(jenis, jenis),
                   "pemenang": s["names"][pemenang] if pemenang is not None else None})
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        h = s["hasil"]
        if not h:
            return [0.0, 0.0]
        if h["pemenang"] is None:
            return [0.5, 0.5]
        return [1.0 if q == h["pemenang"] else 0.0 for q in (0, 1)]

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        tanda = 1 if (s["putih"] == p) else -1

        def langkah_sah():
            return cm.langkah_sah(s["pos"]) if self._p_jalan(s) == p and not s["selesai"] else []

        def coba(m):
            m = str(m).lower()
            pos = s["pos"]
            sah = cm.langkah_sah(pos)
            if m not in sah:
                raise ActionError(f"langkah {m} tidak sah")
            sasaran = pos["papan"][cm.indeks(m[2:4])]
            if cm.adalah_rokade(pos, m):
                dimakan = 0
            else:
                dimakan = cm.NILAI[sasaran.lower()] if sasaran != "." else (1 if pos["papan"][cm.indeks(m[:2])].lower() == "p" and m[0] != m[2] else 0)
            baru = cm.jalankan(pos, m)
            balas = cm.langkah_sah(baru)
            mat = cm.skak(baru) and not balas
            remis = not balas and not mat or cm.materi_kurang(baru["papan"])
            materi = cm.materi(baru["papan"]) * tanda
            terburuk = materi
            if balas and not remis:
                terburuk = min(cm.materi(cm.jalankan(baru, b)["papan"]) * tanda for b in balas)
            return {"evaluasi": cm.evaluasi(baru) * tanda, "materi": materi, "skak": cm.skak(baru), "skakmat": mat,
                    "remis": bool(remis), "dimakan": dimakan, "balasan_terburuk": terburuk}

        def evaluasi():
            return cm.evaluasi(s["pos"]) * tanda

        def terbaik(kedalaman=2):
            d = int(kedalaman) if isinstance(kedalaman, (int, float)) else 2
            d = max(1, min(3, d))
            if self._p_jalan(s) != p or s["selesai"]:
                return {"langkah": None, "nilai": 0}
            m, n, _ = cm.cari(s["pos"], d, hindari=set(s["ulang"]))
            return {"langkah": m, "nilai": n}

        def tawaran():
            return s["tawaran"] == 1 - p

        def warna_saya():
            return "w" if s["putih"] == p else "b"

        def bidak_di(k):
            k = str(k)
            if len(k) != 2 or k[0] not in "abcdefgh" or k[1] not in "12345678":
                raise ActionError("kotak seperti 'e4'")
            return s["pos"]["papan"][cm.indeks(k)]

        return {"langkah_sah": langkah_sah, "langkah_legal": langkah_sah, "coba": coba, "evaluasi": evaluasi, "terbaik": terbaik,
                "tawaran": tawaran, "warna_saya": warna_saya, "bidak_di": bidak_di}

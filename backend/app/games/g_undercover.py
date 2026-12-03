"""Undercover: semua dapat kata rahasia, kecuali Mr. White. Impostor dapat kata yang mirip tapi beda.

Tiap ronde semua pemain yang masih main memberi satu petunjuk bergiliran (Mr. White tidak pernah giliran pertama), lalu
semua memilih siapa yang dikeluarkan. Mr. White yang keluar boleh menebak kata Normal: benar = ia menang.
"""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng
from .g_tebakgambar import bersihkan_daftar, mirip, norm

NORMAL, IMPOSTOR, WHITE = "normal", "impostor", "white"
NAMA_PERAN = {NORMAL: "Normal", IMPOSTOR: "Impostor", WHITE: "Mr. White"}
POIN = {NORMAL: 2, IMPOSTOR: 10, WHITE: 6}      # poin kalau menang (seperti aplikasi Undercover)
MAKS_PETUNJUK = 40

# pasangan kata bawaan: (kata A, kata B); mana yang jadi kata Normal diacak tiap game
KATA: dict[str, list[tuple[str, str]]] = {
    "makanan": [
        ("nasi goreng", "mi goreng"), ("bakso", "mi ayam"), ("rendang", "semur"), ("pempek", "siomay"), ("soto", "sop"),
        ("gado-gado", "pecel"), ("bubur ayam", "nasi uduk"), ("keripik", "kerupuk"), ("lontong", "ketupat"),
        ("ayam geprek", "ayam penyet"), ("seblak", "cilok"), ("cireng", "cimol"), ("klepon", "onde-onde"),
        ("pizza", "burger"), ("kentang goreng", "singkong goreng"), ("kopi", "teh"), ("susu", "yogurt"),
        ("boba", "cendol"), ("sirup", "soda"), ("es krim", "es campur"), ("martabak", "roti bakar"), ("sate", "gulai"),
        ("tahu", "tempe"), ("donat", "bolu"), ("sambal", "saus tomat"), ("apel", "pir"), ("jeruk", "lemon"),
        ("semangka", "melon"), ("durian", "nangka"), ("stroberi", "ceri"), ("rambutan", "kelengkeng"),
        ("salak", "manggis"), ("madu", "gula"),
    ],
    "hewan": [
        ("kucing", "harimau"), ("anjing", "serigala"), ("ayam", "bebek"), ("sapi", "kerbau"), ("kuda", "zebra"),
        ("buaya", "komodo"), ("ular", "cacing"), ("lumba-lumba", "hiu"), ("kupu-kupu", "capung"), ("nyamuk", "lalat"),
        ("semut", "rayap"), ("kelinci", "hamster"), ("monyet", "gorila"), ("gajah", "badak"),
        ("burung hantu", "kelelawar"), ("kambing", "domba"), ("katak", "kadal"), ("penguin", "angsa"),
        ("singa", "macan tutul"), ("paus", "lumba-lumba"), ("kura-kura", "siput"), ("burung beo", "burung merpati"),
    ],
    "tempat": [
        ("sekolah", "kampus"), ("pantai", "kolam renang"), ("bioskop", "teater"), ("rumah sakit", "puskesmas"),
        ("pasar", "mal"), ("bandara", "stasiun"), ("perpustakaan", "toko buku"), ("hotel", "kos-kosan"),
        ("gunung", "bukit"), ("kafe", "warung"), ("kantor polisi", "penjara"), ("kebun binatang", "taman safari"),
        ("dapur", "kamar mandi"), ("lapangan", "stadion"), ("danau", "sungai"), ("hutan", "kebun"),
        ("minimarket", "supermarket"), ("salon", "tukang cukur"),
    ],
    "benda": [
        ("sendok", "garpu"), ("pensil", "pulpen"), ("kursi", "sofa"), ("bantal", "guling"), ("laptop", "tablet"),
        ("jam tangan", "gelang"), ("payung", "jas hujan"), ("sepatu", "sandal"), ("topi", "helm"),
        ("sikat gigi", "sisir"), ("kunci", "gembok"), ("lilin", "senter"), ("gitar", "ukulele"), ("handuk", "selimut"),
        ("gunting", "pisau"), ("televisi", "radio"), ("kipas angin", "AC"), ("motor", "sepeda"), ("bus", "truk"),
        ("pesawat", "helikopter"), ("kapal", "perahu"), ("kereta api", "trem"), ("dompet", "tas"),
        ("kacamata", "lensa kontak"), ("piring", "mangkuk"), ("ember", "gayung"), ("kalender", "jam dinding"),
    ],
    "kegiatan": [
        ("sepak bola", "futsal"), ("badminton", "tenis"), ("basket", "voli"), ("renang", "menyelam"),
        ("lari", "jalan cepat"), ("catur", "monopoli"), ("tidur", "rebahan"), ("karaoke", "konser"),
        ("mudik", "liburan"), ("ulang tahun", "pernikahan"), ("dokter", "perawat"), ("guru", "dosen"),
        ("polisi", "satpam"), ("pilot", "pramugari"), ("koki", "pelayan"), ("youtuber", "selebgram"),
        ("petani", "nelayan"), ("programmer", "hacker"), ("pacar", "gebetan"), ("matahari", "bulan"),
        ("hujan", "salju"), ("pocong", "kuntilanak"), ("gosip", "hoaks"), ("instagram", "tiktok"),
        ("whatsapp", "telegram"), ("mandi", "cuci muka"), ("piknik", "kemah"), ("ujian", "ulangan"),
    ],
}


def pasangan_host(teks: str) -> list[tuple[str, str]]:
    """Baris "kata A / kata B" (pemisah juga boleh koma, titik koma, atau "vs")."""
    out = []
    for ln in (teks or "").split("\n"):
        for sep in ("/", "|", ";", ",", " vs "):
            if sep in ln:
                a, b = (x.strip()[:30] for x in ln.split(sep, 1))
                if a and b and norm(a) and norm(b) and norm(a) != norm(b):
                    out.append((a, b))
                break
    return out


class Undercover(Game):
    id = "undercover"
    nama = "Undercover"
    ringkas = ("Semua dapat kata rahasia, tapi Impostor dapat kata yang mirip dan Mr. White tidak dapat kata sama sekali. "
               "Beri petunjuk bergiliran, lalu vote siapa yang dikeluarkan!")
    kategori = "giliran"
    min_pemain = 3
    max_pemain = 12
    bot = False
    timer = 60
    jeda_pada, jeda_hasil = ("uc_keluar",), 4.0
    label_skor = "Poin"
    settings = [
        Setting("impostor", "Jumlah Impostor", "int", 1, 1, 3,
                ket="Dapat kata yang mirip tapi beda. Menang kalau bertahan sampai akhir (tidak ke-vote keluar)."),
        Setting("mr_white", "Jumlah Mr. White", "int", 1, 0, 2,
                ket="Tidak dapat kata. Kalau ke-vote keluar, ia menebak kata Normal: benar = Mr. White menang. "
                    "Jumlahnya dikurangi otomatis kalau pemain terlalu sedikit (Normal harus lebih banyak)."),
        Setting("petunjuk", "Cara memberi petunjuk", "pilihan", "ketik",
                pilihan=[["ketik", "Diketik di layar (terlihat semua)"], ["lisan", "Diucapkan (voice/langsung), tekan Selesai"]]),
        Setting("sumber", "Sumber kata", "pilihan", "bawaan",
                pilihan=[["bawaan", "Pasangan kata bawaan"], ["host", "Diketik host"]]),
        Setting("kategori", "Kategori kata", "pilihan", "campur", jika={"sumber": "bawaan"},
                pilihan=[["campur", "Campur"], ["makanan", "Makanan & minuman"], ["hewan", "Hewan"], ["tempat", "Tempat"],
                         ["benda", "Benda & kendaraan"], ["kegiatan", "Kegiatan, profesi & lain-lain"]]),
        Setting("kata_host", "Pasangan kata (satu per baris: kata A / kata B)", "teks", "kopi / teh\nkucing / harimau",
                grup="dasar", cleaner=bersihkan_daftar, jika={"sumber": "host"},
                ket="Satu baris dipilih acak. Mana yang jadi kata Normal juga diacak."),
        Setting("seri", "Kalau suara seri", "pilihan", "ulang", grup="aturan",
                pilihan=[["ulang", "Yang seri memberi 1 petunjuk lagi, lalu vote ulang"],
                         ["acak", "Diundi di antara yang seri"], ["aman", "Tidak ada yang keluar"]]),
        Setting("tebak_typo", "Tebakan Mr. White boleh salah ketik 1 huruf", "bool", True, grup="aturan"),
        Setting("impostor_tahu", "Impostor diberi tahu perannya", "bool", False, grup="informasi",
                ket="Bawaan: tidak ada yang diberi tahu (kecuali Mr. White), seperti game Undercover aslinya. "
                    "Kalau dinyalakan, semua pemain tahu perannya."),
        Setting("ungkap_peran", "Umumkan peran pemain yang keluar", "bool", True, grup="informasi"),
    ]
    presets = [
        {"id": "klasik", "nama": "Klasik", "ket": "1 Impostor + 1 Mr. White, peran dirahasiakan.",
         "nilai": {"seri": "ulang", "impostor_tahu": False, "ungkap_peran": True}},
        {"id": "gelap", "nama": "Gelap total", "ket": "Peran yang keluar tidak diumumkan sampai akhir.",
         "nilai": {"ungkap_peran": False}},
    ]
    aturan = """
**Peran**
- **Normal** (paling banyak): dapat kata yang sama. Menang kalau semua Impostor dan Mr. White sudah keluar.
- **Impostor**: dapat kata yang mirip tapi beda (misalnya *kopi* vs *teh*). Menang kalau bertahan sampai akhir.
- **Mr. White**: tidak dapat kata. Kalau ke-vote keluar, ia menebak kata Normal: benar = Mr. White langsung menang.
- Bawaan: Normal dan Impostor tidak diberi tahu perannya, hanya katanya. Tebak sendiri dari petunjuk orang lain!

**Jalannya ronde**
1. Bergiliran, tiap pemain memberi **satu petunjuk** tentang katanya (tidak boleh menyebut katanya). Mr. White tidak
   pernah mendapat giliran pertama.
2. Semua memilih satu pemain untuk dikeluarkan. Suara terbanyak keluar (seri: yang seri memberi petunjuk lagi lalu
   vote ulang, bisa diganti di pengaturan).
3. Impostor & Mr. White menang bersama kalau Normal tinggal 1 orang.

**Poin menang:** Normal 2 (semua Normal, termasuk yang sudah keluar), Mr. White 6, Impostor 10 (hanya yang masih
bertahan).
"""
    format_aksi = """`{"petunjuk": "teks"}` (mode lisan: `"selesai"`), `{"pilih": nomor_kursi}` atau `"lewat"` saat vote,
`{"tebak": "kata"}` untuk Mr. White yang keluar."""

    # ------------------------------------------------------------ setup
    def _komposisi(self, cfg, n: int) -> tuple[int, int]:
        imp, mw = int(cfg["impostor"]), int(cfg["mr_white"])
        while imp + mw > 0 and n - imp - mw < imp + mw + 1:
            if mw > 0:
                mw -= 1
            elif imp > 1:
                imp -= 1
            else:
                break
        return max(imp, 1), mw

    def _pasangan(self, s) -> tuple[str, str]:
        cfg = s["cfg"]
        daftar = pasangan_host(cfg.get("kata_host", "")) if cfg["sumber"] == "host" else []
        if not daftar:
            kat = cfg.get("kategori", "campur")
            daftar = [x for k, v in KATA.items() if kat in ("campur", k) for x in v]
        r = rng(s, "kata")
        a, b = r.choice(daftar)
        return (a, b) if r.random() < 0.5 else (b, a)

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg}
        imp, mw = self._komposisi(cfg, n)
        peran = [IMPOSTOR] * imp + [WHITE] * mw + [NORMAL] * (n - imp - mw)
        rng(s, "peran").shuffle(peran)
        normal, impostor = self._pasangan(s)
        s.update({
            "peran": peran, "kata": {NORMAL: normal, IMPOSTOR: impostor}, "hidup": [True] * n,
            "ronde": 0, "fase": "petunjuk", "urutan": [], "idx": 0, "calon": None,
            "petunjuk": [], "vote": [], "keluar": [], "tebakan": [], "pemenang": None, "menang": [],
            "skor": [0] * n, "langkah": 0, "maks_ronde": n + 2,
        })
        self._ronde_baru(s)
        return s

    def _ronde_baru(self, s):
        s["ronde"] += 1
        hidup = [p for p, h in enumerate(s["hidup"]) if h]
        boleh = [p for p in hidup if s["peran"][p] != WHITE] or hidup
        mulai = rng(s, "urutan", s["ronde"]).choice(boleh)
        k = hidup.index(mulai)
        s["urutan"], s["idx"], s["calon"], s["fase"] = hidup[k:] + hidup[:k], 0, None, "petunjuk"

    # ------------------------------------------------------------ giliran
    def _pemilih(self, s) -> list[int]:
        return [p for p, h in enumerate(s["hidup"]) if h]

    def pending(self, s):
        f = s["fase"]
        if f in ("petunjuk", "seri_petunjuk"):
            return [s["urutan"][s["idx"]]]
        if f in ("vote", "seri_vote"):
            return self._pemilih(s)
        if f == "tebak":
            return [s["keluar"][-1]["pemain"]]
        return []

    def over(self, s):
        return s["fase"] == "selesai"

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    # ------------------------------------------------------------ tampilan
    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        selesai = s["fase"] == "selesai"
        buka = selesai or viewer == "semua"
        ungkap = s["cfg"]["ungkap_peran"] or selesai
        imp, mw = s["peran"].count(IMPOSTOR), s["peran"].count(WHITE)
        v: dict[str, Any] = {
            "fase": s["fase"], "ronde": s["ronde"], "langkah": s["langkah"], "cara": s["cfg"]["petunjuk"],
            "hidup": {n[p]: h for p, h in enumerate(s["hidup"])},
            "komposisi": {"normal": len(n) - imp - mw, "impostor": imp, "mr_white": mw},
            "urutan": [n[p] for p in s["urutan"]], "giliran": n[s["urutan"][s["idx"]]]
            if s["fase"] in ("petunjuk", "seri_petunjuk") else None,
            "calon": [n[p] for p in s["calon"]] if s["calon"] else None,
            "petunjuk": [{**x, "pemain": n[x["pemain"]]} for x in s["petunjuk"]],
            "vote": [{"ronde": x["ronde"], "seri_ulang": x["seri_ulang"], "keluar": n[x["keluar"]] if x["keluar"] is not None else None,
                      "suara": {n[a]: (n[b] if b is not None else None) for a, b in x["suara"].items()},
                      "seri": [n[p] for p in x["seri"]]} for x in s["vote"]],
            "keluar": [{"pemain": n[x["pemain"]], "ronde": x["ronde"],
                        "peran": NAMA_PERAN[s["peran"][x["pemain"]]] if (ungkap or viewer == "semua"
                                                                         or s["peran"][x["pemain"]] == WHITE) else None}
                       for x in s["keluar"]],
            "tebakan": [{**x, "pemain": n[x["pemain"]]} for x in s["tebakan"]],
            "pemenang": s["pemenang"], "menang": [n[p] for p in s["menang"]],
            "skor": {n[p]: x for p, x in enumerate(s["skor"])},
        }
        if buka:
            v["kata"] = {"normal": s["kata"][NORMAL], "impostor": s["kata"][IMPOSTOR]}
            v["peran"] = {n[p]: NAMA_PERAN[r] for p, r in enumerate(s["peran"])}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        r = s["peran"][p]
        tahu = r == WHITE or s["cfg"]["impostor_tahu"] or s["fase"] == "selesai"
        v.update({"saya": p, "nama_saya": s["names"][p], "kata_saya": None if r == WHITE else s["kata"][r],
                  "peran_saya": NAMA_PERAN[r] if tahu else None})
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        f = s["fase"]
        if p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if f in ("petunjuk", "seri_petunjuk"):
            if s["cfg"]["petunjuk"] == "lisan" and (a == "selesai" or (isinstance(a, dict) and "selesai" in a)):
                return {"petunjuk": None}
            teks = a.get("petunjuk") if isinstance(a, dict) else None
            if not isinstance(teks, str) or not teks.strip():
                raise ActionError("Tulis petunjukmu dulu." if s["cfg"]["petunjuk"] == "ketik" else "Tekan Selesai kalau sudah bicara.")
            teks = " ".join(teks.split())[:MAKS_PETUNJUK]
            r = s["peran"][p]
            if r != WHITE:
                kata = norm(s["kata"][r])
                if kata and kata in norm(teks):
                    raise ActionError("Petunjuk tidak boleh memuat kata rahasiamu.")
            return {"petunjuk": teks}
        if f in ("vote", "seri_vote"):
            if a in ("lewat", None) or (isinstance(a, dict) and a.get("pilih") is None):
                return {"pilih": None}
            t = as_int(a.get("pilih") if isinstance(a, dict) else a, "pilihan")
            calon = s["calon"] if f == "seri_vote" else self._pemilih(s)
            if t == p:
                raise ActionError("Tidak boleh memilih diri sendiri.")
            if t not in calon:
                raise ActionError("Pilih salah satu pemain yang masih main" + (" (yang seri)." if f == "seri_vote" else "."))
            return {"pilih": t}
        if f == "tebak":
            teks = a.get("tebak") if isinstance(a, dict) else a
            if not isinstance(teks, str):
                raise ActionError("Tulis tebakan kata Normal.")
            return {"tebak": " ".join(teks.split())[:30]}
        raise ActionError("Game sudah selesai.")

    def default(self, s, p):
        f = s["fase"]
        if f in ("petunjuk", "seri_petunjuk"):
            return {"petunjuk": None}
        if f == "tebak":
            return {"tebak": ""}
        return {"pilih": None}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        f = s["fase"]
        if f in ("petunjuk", "seri_petunjuk"):
            p = s["urutan"][s["idx"]]
            teks = actions[p]["petunjuk"]
            s["petunjuk"].append({"ronde": s["ronde"], "pemain": p, "teks": teks, "tambahan": f == "seri_petunjuk"})
            ev.append({"jenis": "uc_petunjuk", "pemain": n[p], "teks": teks, "ronde": s["ronde"]})
            s["idx"] += 1
            if s["idx"] >= len(s["urutan"]):
                s["fase"] = "seri_vote" if f == "seri_petunjuk" else "vote"
        elif f in ("vote", "seri_vote"):
            self._hitung_suara(s, actions, ev)
        elif f == "tebak":
            p = s["keluar"][-1]["pemain"]
            teks = actions[p]["tebak"]
            a, b = norm(teks), norm(s["kata"][NORMAL])
            benar = bool(a) and (a == b or (s["cfg"]["tebak_typo"] and mirip(a, b)))
            s["tebakan"].append({"pemain": p, "teks": teks, "benar": benar})
            ev.append({"jenis": "uc_tebak", "pemain": n[p], "teks": teks, "benar": benar})
            if benar:
                self._selesai(s, WHITE, [p], ev)
            else:
                self._lanjut(s, ev)
        s["langkah"] += 1
        return ev

    def _hitung_suara(self, s, actions, ev):
        n = s["names"]
        seri_ulang = s["fase"] == "seri_vote"
        suara = {p: actions[p]["pilih"] for p in sorted(actions)}
        hitung: dict[int, int] = {}
        for t in suara.values():
            if t is not None:
                hitung[t] = hitung.get(t, 0) + 1
        keluar, seri = None, []
        if hitung:
            top = max(hitung.values())
            seri = sorted(t for t, c in hitung.items() if c == top)
            if len(seri) == 1:
                keluar, seri = seri[0], []
            elif s["cfg"]["seri"] == "acak":
                keluar = rng(s, "seri", s["ronde"], s["langkah"]).choice(seri)
        rec = {"ronde": s["ronde"], "suara": suara, "keluar": keluar, "seri": seri, "seri_ulang": seri_ulang}
        s["vote"].append(rec)
        ev.append({"jenis": "uc_vote", "ronde": s["ronde"], "suara": {n[a]: (n[b] if b is not None else None) for a, b in suara.items()},
                   "keluar": n[keluar] if keluar is not None else None, "seri": [n[p] for p in seri]})
        if keluar is not None:
            self._keluarkan(s, keluar, ev)
        elif seri and s["cfg"]["seri"] == "ulang" and not seri_ulang:
            s["fase"], s["calon"], s["urutan"], s["idx"] = "seri_petunjuk", seri, list(seri), 0
            ev.append({"jenis": "uc_seri", "pemain": [n[p] for p in seri]})
        else:
            ev.append({"jenis": "uc_aman", "ronde": s["ronde"]})
            self._lanjut(s, ev)

    def _keluarkan(self, s, p, ev):
        s["hidup"][p] = False
        s["keluar"].append({"pemain": p, "ronde": s["ronde"]})
        r = s["peran"][p]
        tampil = s["cfg"]["ungkap_peran"] or r == WHITE
        ev.append({"jenis": "uc_keluar", "pemain": s["names"][p], "peran": NAMA_PERAN[r] if tampil else None})
        if r == WHITE:
            s["fase"], s["urutan"], s["idx"] = "tebak", [p], 0
        else:
            self._lanjut(s, ev)

    def _lanjut(self, s, ev):
        """Cek pemenang; kalau belum ada, mulai ronde baru."""
        hidup = [p for p, h in enumerate(s["hidup"]) if h]
        penyusup = [p for p in hidup if s["peran"][p] != NORMAL]
        normal = [p for p in hidup if s["peran"][p] == NORMAL]
        if not penyusup:
            self._selesai(s, NORMAL, [p for p, r in enumerate(s["peran"]) if r == NORMAL], ev)
        elif len(normal) <= 1 or s["ronde"] >= s["maks_ronde"]:
            self._selesai(s, "penyusup", penyusup, ev)
        else:
            self._ronde_baru(s)

    def _selesai(self, s, pihak: str, pemenang: list[int], ev):
        for p in pemenang:
            s["skor"][p] += POIN[s["peran"][p]]
        s["fase"], s["pemenang"], s["menang"] = "selesai", pihak, pemenang
        n = s["names"]
        ev.append({"jenis": "uc_akhir", "pihak": pihak, "menang": [n[p] for p in pemenang],
                   "kata": {"normal": s["kata"][NORMAL], "impostor": s["kata"][IMPOSTOR]}})

    def event_for(self, s, e, viewer):
        return e

    def reveal(self, s):
        n = s["names"]
        return {"kata": {"normal": s["kata"][NORMAL], "impostor": s["kata"][IMPOSTOR]},
                "peran": {n[p]: NAMA_PERAN[r] for p, r in enumerate(s["peran"])}, "pihak": s["pemenang"]}

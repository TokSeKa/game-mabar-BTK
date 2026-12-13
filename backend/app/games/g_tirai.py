"""Buka Tirai: pesta pilih tirai ala kuis TV (Super Deal). Isi tiap tirai beda: hadiah besar, hadiah biasa, atau ZONK.

Tiap ronde semua pemain diam-diam memilih satu tirai (tirai yang sama dibagi rata). Host lalu membuka satu tirai yang
tidak dipilih dan menawarkan amplop berisi uang pasti atau kotak misteri. Nilai hadiah terbanyak setelah semua ronde
menang. Di akhir ada babak Super Deal: berani pertaruhkan semua hadiah?
"""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

HURUF = "ABCDEFGH"
# hadiah: (emoji, nama, nilai dalam ribu rupiah)
HADIAH: dict[str, list[tuple[str, str, int]]] = {
    "zonk": [("🍌", "Setandan pisang", 25), ("🩴", "Sandal jepit", 15), ("🪣", "Ember & gayung", 30),
             ("🧹", "Sapu lidi", 10), ("🥚", "Sekilo telur", 30), ("🍘", "Kerupuk sekaleng", 40),
             ("🧦", "Kaus kaki belang", 5), ("🧻", "Tisu gulung", 12), ("🥥", "Kelapa muda", 15), ("📰", "Koran bekas", 2),
             ("🪀", "Yoyo", 8), ("🐟", "Ikan asin", 20)],
    "kecil": [("🍳", "Set panci", 900), ("🍚", "Rice cooker", 600), ("🌀", "Kipas angin", 350), ("👕", "Kaos keren", 150),
              ("🧺", "Paket sembako", 300), ("🔥", "Kompor gas", 450), ("🎧", "Headset", 250), ("🥤", "Blender & mixer", 800),
              ("☂️", "Payung jumbo", 120), ("🪑", "Kursi santai", 500)],
    "sedang": [("📱", "HP baru", 4000), ("📺", "TV 50 inci", 7000), ("🧊", "Kulkas 2 pintu", 5500), ("🚲", "Sepeda lipat", 3000),
               ("💻", "Laptop", 9000), ("🏨", "Voucher hotel", 2500), ("🧳", "Tiket pesawat PP", 3500),
               ("⌚", "Jam tangan pintar", 2000), ("🎮", "Konsol game", 6000)],
    "besar": [("🏍️", "Motor matik", 20000), ("🕋", "Paket umrah", 35000), ("🏝️", "Liburan ke Bali", 12000),
              ("🥇", "Emas 10 gram", 15000), ("💵", "Uang tunai", 25000)],
    "utama": [("🚗", "Mobil baru", 150000)],
}
KALI_SUPER = [2, 1, 0]          # isi tirai Super Deal (diacak): hadiah dobel, tetap, atau hangus


class Tirai(Game):
    id = "tirai"
    nama = "Buka Tirai"
    ringkas = ("Pesta kuis ala Super Deal: pilih tirai, terima amplop atau kotak misteri, awas ZONK! "
               "Nilai hadiah terbanyak menang.")
    kategori = "simultan"
    min_pemain = 2
    max_pemain = 10
    bot = True
    timer = 30
    jeda_pada, jeda_hasil = ("tr_buka", "tr_super"), 6.0
    label_skor = "Nilai (ribu Rp)"
    settings = [
        Setting("ronde", "Jumlah ronde", "int", 5, 2, 12),
        Setting("jumlah_tirai", "Jumlah tirai", "int", 0, 0, 8, ket="0 = otomatis: jumlah pemain + 1 (3 sampai 6 tirai)."),
        Setting("tawaran", "Tawaran amplop", "bool", True, grup="aturan",
                ket="Setelah semua memilih, tiap pemain ditawari amplop berisi uang pasti sebagai ganti tirainya."),
        Setting("kotak", "Kotak misteri", "bool", True, grup="aturan", jika={"tawaran": True},
                ket="Pilihan ketiga saat tawaran: tukar tirai dengan kotak misteri (bisa zonk, bisa hadiah besar)."),
        Setting("intip", "Host membuka satu tirai yang tidak dipilih", "bool", True, grup="informasi"),
        Setting("daftar_hadiah", "Tampilkan daftar hadiah ronde ini", "bool", True, grup="informasi",
                ket="Isi semua tirai ditampilkan (tanpa letaknya), jadi kamu tahu ada hadiah apa saja."),
        Setting("super_deal", "Babak Super Deal di akhir", "bool", True, grup="kejutan",
                ket="Boleh pertaruhkan semua hadiahmu di 1 dari 3 tirai: dobel, tetap, atau hangus."),
    ]
    presets = [
        {"id": "nekat", "nama": "Nekat", "ket": "Tanpa tawaran, tanpa intip: murni keberuntungan.",
         "nilai": {"tawaran": False, "intip": False, "daftar_hadiah": False}},
    ]
    aturan = """
**Tujuan:** kumpulkan hadiah dengan nilai (rupiah) terbanyak.

1. **Pilih tirai.** Semua pemain diam-diam memilih satu tirai. Tirai yang dipilih beberapa orang isinya **dibagi rata**.
   Isinya bisa hadiah besar (motor, umrah, bahkan mobil), hadiah biasa, atau **ZONK** (pisang, sandal jepit, ...).
2. **Host mengintip:** satu tirai yang tidak dipilih siapa pun dibuka dulu.
3. **Tawaran:** tiap pemain ditawari **amplop** (uang pasti) atau **kotak misteri**. Tetap di tirai, ambil amplop, atau
   tukar ke kotak? Kalau teman setirai mengambil amplop, isi tirai jadi milikmu sendiri.
4. **Buka tirai!** Semua isi dibuka dan nilainya ditambahkan.
5. **Super Deal** (akhir game): boleh pertaruhkan semua hadiah di 1 dari 3 tirai: ×2, tetap, atau hangus.
"""
    format_aksi = """`{"tirai": nomor}` (0 = A, 1 = B, ...), lalu `{"pilih": "tetap" | "amplop" | "kotak"}`,
di Super Deal `{"super": 0 | 1 | 2}` atau `{"super": null}` (simpan)."""
    format_info = """```
{ "fase": "pilih" | "tawar" | "super", "ronde": 2, "ronde_total": 5, "jumlah": 4,
  "tirai": [{"huruf": "A", "isi": null atau {...}, "pemilih": [...], "intip": false}, ...],
  "daftar": [{"nama": "Motor matik", "nilai": 20000, "jenis": "besar"}, ...],   # isi ronde ini tanpa letaknya
  "tirai_saya": 1, "tawaran": {"Ani": 2500, ...}, "skor": {"Ani": 1200, ...} }
```
Nilai dalam ribu rupiah."""
    lib_docs = [
        {"nama": "tirai_bebas", "jenis": "fungsi", "tanda": "tirai_bebas()", "ket": "Nomor tirai yang boleh dipilih sekarang."},
        {"nama": "harapan_tirai", "jenis": "fungsi", "tanda": "harapan_tirai()",
         "ket": "Fase tawar: perkiraan nilai tirai pilihanmu (rata-rata isi yang belum terbuka, dibagi jumlah pemilih tirai itu)."},
        {"nama": "harapan_kotak", "jenis": "fungsi", "tanda": "harapan_kotak()", "ket": "Perkiraan nilai rata-rata kotak misteri."},
        {"nama": "amplop", "jenis": "fungsi", "tanda": "amplop()", "ket": "Nilai amplop yang ditawarkan kepadamu (fase tawar), atau None."},
        {"nama": "selisih_juara", "jenis": "fungsi", "tanda": "selisih_juara()", "ket": "Skor pemimpin dikurangi skormu (0 kalau kamu memimpin)."},
    ]
    templates = [
        {"id": "aman", "nama": "Main Aman", "ket": "Ambil amplop kalau nilainya ≥ 80% perkiraan tirai; tidak ikut Super Deal.",
         "kode": '''
def aksi():
    f = info()["fase"]
    if f == "pilih":
        bebas = tirai_bebas()
        return {"tirai": bebas[(saya() + info()["ronde"]) % len(bebas)]}
    if f == "tawar":
        a = amplop()
        if a is not None and a >= 0.8 * harapan_tirai():
            return {"pilih": "amplop"}
        return {"pilih": "tetap"}
    return {"super": None}
'''},
        {"id": "hitung", "nama": "Hitung Nilai", "ket": "Pilih yang perkiraannya paling besar: tirai, amplop, atau kotak. Ikut Super Deal kalau tertinggal jauh.",
         "kode": '''
def aksi():
    f = info()["fase"]
    if f == "pilih":
        bebas = tirai_bebas()
        return {"tirai": bebas[(saya() * 2 + info()["ronde"]) % len(bebas)]}
    if f == "tawar":
        pilihan = [("tetap", harapan_tirai())]
        if amplop() is not None:
            pilihan.append(("amplop", amplop()))
        if info()["kotak_aktif"]:
            pilihan.append(("kotak", harapan_kotak()))
        terbaik = pilihan[0]
        for x in pilihan:
            if x[1] > terbaik[1]:
                terbaik = x
        return {"pilih": terbaik[0]}
    skor = info()["skor"][nama_saya()]
    if selisih_juara() > skor * 0.3:
        return {"super": (saya() + 1) % 3}
    return {"super": None}
'''},
        {"id": "nekat", "nama": "Nekat", "ket": "Selalu bertahan di tirai dan selalu ikut Super Deal kalau tidak memimpin.",
         "kode": '''
def aksi():
    f = info()["fase"]
    if f == "pilih":
        bebas = tirai_bebas()
        return {"tirai": bebas[(saya() * 3 + info()["ronde"] * 2) % len(bebas)]}
    if f == "tawar":
        return {"pilih": "tetap"}
    return {"super": saya() % 3} if selisih_juara() > 0 else {"super": None}
'''},
    ]

    # ------------------------------------------------------------ setup
    def _k(self, s) -> int:
        k = int(s["cfg"]["jumlah_tirai"]) or len(s["names"]) + 1
        return min(max(k, 3), 8 if s["cfg"]["jumlah_tirai"] else 6)

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg, "skor": [0] * n, "ronde": 0,
                             "langkah": 0, "riwayat": [], "fase": "pilih", "super": None, "selesai": False}
        self._ronde_baru(s)
        return s

    def _isi_ronde(self, s) -> list[dict[str, Any]]:
        r = rng(s, "isi", s["ronde"])
        k = self._k(s)
        utama = r.random() < 0.08
        jenis = ["utama" if utama else "besar", "sedang", "kecil", "zonk"]
        while len(jenis) < k:
            jenis.append(r.choice(["zonk", "zonk", "kecil", "kecil", "sedang", "besar"]))
        jenis = jenis[:k]
        pakai: set[str] = set()
        isi = []
        for j in jenis:
            opsi = [h for h in HADIAH[j] if h[1] not in pakai] or HADIAH[j]
            e, nama, nilai = r.choice(opsi)
            pakai.add(nama)
            isi.append({"emoji": e, "nama": nama, "nilai": nilai, "jenis": j})
        r.shuffle(isi)
        return isi

    def _ronde_baru(self, s):
        s["ronde"] += 1
        s["fase"] = "pilih"
        s["isi"] = self._isi_ronde(s)
        s["pilihan"] = {}            # pemain -> tirai
        s["intip"] = None            # tirai yang dibuka host
        s["tawaran"] = {}            # pemain -> nilai amplop
        s["kotak"] = {}              # pemain -> isi kotak misteri (rahasia sampai dibuka)
        s["keputusan"] = {}
        s["dibuka"] = False

    def _kotak(self, s, p) -> dict[str, Any]:
        r = rng(s, "kotak", s["ronde"], p)
        x = r.random()
        j = "zonk" if x < 0.45 else "kecil" if x < 0.8 else "sedang" if x < 0.95 else "besar"
        e, nama, nilai = r.choice(HADIAH[j])
        return {"emoji": e, "nama": nama, "nilai": nilai, "jenis": j}

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        return [] if s["selesai"] else list(range(len(s["names"])))

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    # ------------------------------------------------------------ tampilan
    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        semua = viewer == "semua" or s["selesai"]
        k = len(s["isi"])
        tirai = []
        for i, it in enumerate(s["isi"]):
            terbuka = s["dibuka"] or s["intip"] == i or semua
            pemilih = [n[p] for p, t in sorted(s["pilihan"].items()) if t == i] if s["fase"] != "pilih" else []
            tirai.append({"huruf": HURUF[i], "isi": it if terbuka else None, "pemilih": pemilih, "intip": s["intip"] == i})
        v: dict[str, Any] = {
            "fase": s["fase"], "ronde": s["ronde"], "ronde_total": s["cfg"]["ronde"], "langkah": s["langkah"],
            "tirai": tirai, "jumlah": k, "skor": {n[p]: x for p, x in enumerate(s["skor"])},
            "riwayat": s["riwayat"], "super": s["super"], "kotak_aktif": bool(s["cfg"]["tawaran"] and s["cfg"]["kotak"]),
            "tawaran": {n[p]: x for p, x in s["tawaran"].items()} if s["fase"] != "pilih" else {},
        }
        if s["cfg"]["daftar_hadiah"] or semua:
            v["daftar"] = sorted(({"emoji": it["emoji"], "nama": it["nama"], "nilai": it["nilai"], "jenis": it["jenis"]}
                                  for it in s["isi"]), key=lambda x: -x["nilai"])
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p]})
        if s["fase"] != "pilih" and p in s["pilihan"]:
            v["tirai_saya"] = s["pilihan"][p]
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        f = s["fase"]
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa objek, misalnya {\"tirai\": 0}.")
        if f == "pilih":
            t = as_int(a.get("tirai"), "nomor tirai")
            if not 0 <= t < len(s["isi"]):
                raise ActionError("Tirai itu tidak ada.")
            if t == s["intip"]:
                raise ActionError("Tirai itu sudah dibuka.")
            return {"tirai": t}
        if f == "tawar":
            x = a.get("pilih")
            boleh = ["tetap", "amplop"] + (["kotak"] if s["cfg"]["kotak"] else [])
            if x not in boleh:
                raise ActionError("Pilih: " + " / ".join(boleh) + ".")
            return {"pilih": x}
        if f == "super":
            x = a.get("super")
            if x is None:
                return {"super": None}
            t = as_int(x, "tirai Super Deal")
            if not 0 <= t < 3:
                raise ActionError("Tirai Super Deal hanya 1, 2, atau 3.")
            return {"super": t}
        raise ActionError("Game sudah selesai.")

    def default(self, s, p):
        f = s["fase"]
        if f == "pilih":
            return {"tirai": rng(s, "acak", s["ronde"], p).randrange(len(s["isi"]))}
        if f == "tawar":
            return {"pilih": "tetap"}
        return {"super": None}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        f = s["fase"]
        if f == "pilih":
            self._setelah_pilih(s, actions, ev)
        elif f == "tawar":
            s["keputusan"] = {p: a["pilih"] for p, a in actions.items()}
            self._buka(s, ev)
        elif f == "super":
            self._buka_super(s, actions, ev)
        s["langkah"] += 1
        return ev

    def _setelah_pilih(self, s, actions, ev):
        n = s["names"]
        s["pilihan"] = {p: a["tirai"] for p, a in actions.items()}
        dipilih = set(s["pilihan"].values())
        kosong = [i for i in range(len(s["isi"])) if i not in dipilih]
        if s["cfg"]["intip"] and kosong:
            s["intip"] = rng(s, "intip", s["ronde"]).choice(kosong)
        ev.append({"jenis": "tr_pilih", "ronde": s["ronde"],
                   "pilihan": {n[p]: HURUF[t] for p, t in sorted(s["pilihan"].items())},
                   "intip": None if s["intip"] is None else {"huruf": HURUF[s["intip"]], **s["isi"][s["intip"]]}})
        if not s["cfg"]["tawaran"]:
            s["keputusan"] = {p: "tetap" for p in s["pilihan"]}
            self._buka(s, ev)
            return
        sisa = [it["nilai"] for i, it in enumerate(s["isi"]) if i != s["intip"]]
        rata = sum(sisa) / len(sisa)
        for p, t in s["pilihan"].items():
            bagi = sum(1 for x in s["pilihan"].values() if x == t)
            faktor = rng(s, "amplop", s["ronde"], p).uniform(0.5, 1.05)
            x = rata / bagi * faktor
            bulat = 50 if x < 1000 else 250 if x < 10000 else 1000
            s["tawaran"][p] = max(bulat, int(round(x / bulat)) * bulat)
            if s["cfg"]["kotak"]:
                s["kotak"][p] = self._kotak(s, p)
        s["fase"] = "tawar"

    def _buka(self, s, ev):
        n = s["names"]
        penjaga: dict[int, list[int]] = {}
        for p, t in s["pilihan"].items():
            if s["keputusan"].get(p) == "tetap":
                penjaga.setdefault(t, []).append(p)
        hasil = {}
        for p in sorted(s["pilihan"]):
            t, k = s["pilihan"][p], s["keputusan"].get(p, "tetap")
            if k == "amplop":
                nilai, label = s["tawaran"][p], "✉️ Amplop"
            elif k == "kotak":
                it = s["kotak"][p]
                nilai, label = it["nilai"], f"📦 Kotak: {it['emoji']} {it['nama']}"
            else:
                it, bagi = s["isi"][t], len(penjaga[t])
                nilai = it["nilai"] // bagi
                label = f"{it['emoji']} {it['nama']}" + (f" (dibagi {bagi})" if bagi > 1 else "")
            s["skor"][p] += nilai
            hasil[n[p]] = {"tirai": HURUF[t], "keputusan": k, "nilai": nilai, "label": label,
                           "zonk": k != "amplop" and nilai < 100}
        s["dibuka"] = True
        rec = {"ronde": s["ronde"], "hasil": hasil, "isi": [{"huruf": HURUF[i], **it} for i, it in enumerate(s["isi"])],
               "kotak": {n[p]: it for p, it in s["kotak"].items()}, "tawaran": {n[p]: x for p, x in s["tawaran"].items()}}
        s["riwayat"].append(rec)
        ev.append({"jenis": "tr_buka", **rec})
        if s["ronde"] < s["cfg"]["ronde"]:
            self._ronde_baru(s)
        elif s["cfg"]["super_deal"]:
            s["fase"] = "super"
            s["super"] = {"isi": None, "pilihan": None}
        else:
            s["selesai"] = True

    def _buka_super(self, s, actions, ev):
        n = s["names"]
        isi = list(KALI_SUPER)
        rng(s, "super").shuffle(isi)
        pilihan, hasil = {}, {}
        for p in sorted(actions):
            t = actions[p]["super"]
            if t is None:
                continue
            sebelum = s["skor"][p]
            s["skor"][p] = sebelum * isi[t]
            pilihan[n[p]] = t
            hasil[n[p]] = {"sebelum": sebelum, "sesudah": s["skor"][p], "kali": isi[t]}
        s["super"] = {"isi": isi, "pilihan": pilihan, "hasil": hasil}
        s["selesai"] = True
        ev.append({"jenis": "tr_super", "isi": isi, "pilihan": pilihan, "hasil": hasil})

    def reveal(self, s):
        return {"riwayat": len(s["riwayat"])}

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        def tirai_bebas():
            return [i for i in range(len(s["isi"])) if i != s["intip"]]

        def harapan_tirai():
            if s["fase"] != "tawar" or p not in s["pilihan"]:
                return 0.0
            t = s["pilihan"][p]
            sisa = [it["nilai"] for i, it in enumerate(s["isi"]) if i != s["intip"]]
            bagi = sum(1 for x in s["pilihan"].values() if x == t)
            return round(sum(sisa) / len(sisa) / bagi, 1)

        def harapan_kotak():
            peluang = {"zonk": 0.45, "kecil": 0.35, "sedang": 0.15, "besar": 0.05}
            return round(sum(pr * sum(h[2] for h in HADIAH[j]) / len(HADIAH[j]) for j, pr in peluang.items()), 1)

        def amplop():
            return s["tawaran"].get(p)

        def selisih_juara():
            return max(0, max(s["skor"]) - s["skor"][p])

        return {"tirai_bebas": tirai_bebas, "harapan_tirai": harapan_tirai, "harapan_kotak": harapan_kotak,
                "amplop": amplop, "selisih_juara": selisih_juara}

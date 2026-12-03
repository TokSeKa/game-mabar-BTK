"""Sandi Kata (ala Codenames): dua tim berebut menebak kata milik timnya di papan 5×5. Pemberi sandi tiap tim tahu warna
semua kata dan hanya boleh memberi petunjuk satu kata + angka. Jangan sampai menyentuh BOM!"""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng
from .g_tebakgambar import bersihkan_daftar, norm

KATA = """
air anak angin anggur angsa api apel arah asap awan ayam badai bahu baju bakso balon bambu ban bank banteng bantal
batu bawang bayangan bebek bel bendera benang bensin berlian besi biji bintang biola bioskop bis bola bom botol buaya
bubur buku bulan bulu bumbu bunga burung busur cabai cahaya cakar candi capung cat catur cermin cincin cokelat cumi dadu
dapur darah daun debu dinding dokter dompet domba drum duri durian ekor emas es gajah gambar gaun gelang gelas gelombang
gempa gereja gigi gitar gula gunung guru gurun halilintar handuk harimau hati helm hidung hiu hujan hutan ibu ikan istana
jagung jala jalan jam jamur jangkar jantung jaring jarum jas jembatan jendela jeruk joker jubah kabel kabut kaca kacang
kaki kalung kamar kambing kamera kampus kancing kantor kapal kapas karang kartu kasur katak kawat kayu keju kelapa kelinci
kembang kemeja kepala kepiting kereta kerupuk ketupat kipas kitab koin kolam komet kopi koran kotak kuda kuku kulit kumis
kunci kupu kursi lampu langit laut layang lebah lem lidah lilin lingkaran lumut madu mahkota mainan malam mangga marmer
masker matahari mawar meja menara meteor mie minyak monyet motor mulut naga nanas nasi nelayan obat ombak otak padi pagar
paku palu panah panci pantai papan pasar pasir paus payung pedang pelangi peluru pena penjara pensil perahu perak permen
peta petir piano pintu piring pisang pisau planet pohon polisi pot puncak pulau rambut ratu rem rendang robot roda roket
rokok roti rumah rusa sabun sakura salju sambal sandal sapi sapu sarang sate sawah sayap sekolah selimut semut senapan
sendok sepatu sepeda seruling sikat singa sisir siput sumur sungai surat susu tali tambang tanah tangan tangga tank
taring tas teh telinga telur tembok tempe tenda terompet tikus tinta topeng topi tulang ular ulat uang ubi udang unta
upacara wajan wayang warung zebra bajak baterai benteng boneka cangkir dasi embun gergaji gua jaket kalkulator kecap
kompas kurma lonceng magnet nyamuk obor pelampung radio salak tiang terowongan
""".split()


class SandiKata(Game):
    id = "sandi"
    nama = "Sandi Kata"
    ringkas = ("Tim Merah lawan Tim Biru. Pemberi sandi memberi satu kata petunjuk + angka, timnya menebak kata-kata "
               "miliknya di papan 5×5. Salah tebak membantu lawan, kena BOM langsung kalah!")
    kategori = "giliran"
    min_pemain = 4
    max_pemain = 12
    bot = False
    timer = 90
    jeda_pada, jeda_hasil = (), 0
    label_skor = "Menang"
    settings = [
        Setting("tim", "Pembagian tim", "pilihan", "kursi",
                pilihan=[["kursi", "Berselang-seling sesuai urutan kursi"], ["acak", "Diacak"]]),
        Setting("sumber", "Sumber kata", "pilihan", "bawaan",
                pilihan=[["bawaan", f"Kata bawaan ({len(KATA)} kata)"], ["host", "Diketik host (minimal 25 kata)"]]),
        Setting("kata_host", "Daftar kata (satu per baris)", "teks", "", grup="dasar", cleaner=bersihkan_daftar,
                jika={"sumber": "host"}),
        Setting("tebak_lebih", "Boleh menebak 1 kata lebih dari angka sandi", "bool", True, grup="aturan"),
    ]
    aturan = """
**Tim & peran.** Pemain dibagi Tim **Merah** dan **Biru**. Tiap tim punya satu **pemberi sandi** (dipilih acak) yang
melihat warna semua kata; anggota lain adalah **penebak**.

**Papan.** 25 kata: 9 milik tim yang mulai, 8 milik tim lain, 7 netral, 1 **BOM**.

**Giliran.**
1. Pemberi sandi mengetik **satu kata + angka**, misalnya `laut 2` (tidak boleh kata yang ada di papan atau bagian darinya).
2. Penebak memilih kata (kalau penebak lebih dari satu, pilihan terbanyak yang dipakai). Boleh menebak sampai angka + 1
   kali, atau berhenti kapan saja.
3. Kata tim sendiri: boleh lanjut. Kata netral atau milik lawan: giliran pindah. **BOM**: timmu langsung kalah.

**Menang:** tim yang lebih dulu membuka semua katanya.
"""
    format_aksi = """Pemberi sandi: `{"sandi": "kata", "jumlah": 2}`. Penebak: `{"pilih": nomor_kata}` atau `"cukup"`."""

    # ------------------------------------------------------------ setup
    def _daftar(self, cfg) -> list[str]:
        if cfg["sumber"] == "host":
            kata, lihat = [], set()
            for ln in (cfg.get("kata_host") or "").split("\n"):
                w = " ".join(ln.split())[:20]
                if w and norm(w) and norm(w) not in lihat:
                    lihat.add(norm(w))
                    kata.append(w)
            if len(kata) >= 25:
                return kata
        return KATA

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg, "langkah": 0}
        urut = list(range(n))
        if cfg["tim"] == "acak":
            rng(s, "tim").shuffle(urut)
        tim = [""] * n
        for k, p in enumerate(urut):
            tim[p] = "merah" if k % 2 == 0 else "biru"
        r = rng(s, "papan")
        kata = r.sample(self._daftar(cfg), 25)
        mulai = r.choice(["merah", "biru"])
        lain = "biru" if mulai == "merah" else "merah"
        kunci = [mulai] * 9 + [lain] * 8 + ["netral"] * 7 + ["bom"]
        r.shuffle(kunci)
        sandi = {t: r.choice([p for p in range(n) if tim[p] == t]) for t in ("merah", "biru")}
        s.update({"tim": tim, "kata": kata, "kunci": kunci, "buka": [False] * 25, "giliran": mulai, "mulai": mulai,
                  "pemberi": sandi, "fase": "sandi", "petunjuk": None, "sisa_tebak": 0, "riwayat": [], "pemenang": None,
                  "sebab": None, "lewat_beruntun": 0})
        return s

    def _penebak(self, s, t: str) -> list[int]:
        return [p for p, x in enumerate(s["tim"]) if x == t and p != s["pemberi"][t]]

    def _sisa(self, s, t: str) -> int:
        return sum(1 for k, b in zip(s["kunci"], s["buka"]) if k == t and not b)

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        if s["pemenang"]:
            return []
        t = s["giliran"]
        return [s["pemberi"][t]] if s["fase"] == "sandi" else self._penebak(s, t)

    def over(self, s):
        return s["pemenang"] is not None

    def scores(self, s):
        return [1.0 if s["pemenang"] and t == s["pemenang"] else 0.0 for t in s["tim"]]

    # ------------------------------------------------------------ tampilan
    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        semua = viewer == "semua" or s["pemenang"] is not None
        lihat_kunci = semua or (isinstance(viewer, int) and viewer in s["pemberi"].values())
        return {
            "fase": s["fase"], "langkah": s["langkah"], "giliran": s["giliran"], "mulai": s["mulai"],
            "kata": s["kata"], "buka": s["buka"],
            "warna": [k if (b or lihat_kunci) else None for k, b in zip(s["kunci"], s["buka"])],
            "tim": {n[p]: t for p, t in enumerate(s["tim"])}, "pemberi": {t: n[p] for t, p in s["pemberi"].items()},
            "petunjuk": s["petunjuk"], "sisa_tebak": s["sisa_tebak"],
            "sisa": {"merah": self._sisa(s, "merah"), "biru": self._sisa(s, "biru")},
            "riwayat": s["riwayat"][-20:], "pemenang": s["pemenang"], "sebab": s["sebab"],
        }

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "tim_saya": s["tim"][p],
                  "saya_pemberi": p in s["pemberi"].values()})
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if s["fase"] == "sandi":
            if isinstance(a, dict) and a.get("lewat"):
                return {"lewat": True}
            kata = a.get("sandi") if isinstance(a, dict) else None
            if not isinstance(kata, str) or not kata.strip():
                raise ActionError("Tulis satu kata sandi.")
            kata = kata.strip()
            if " " in kata or len(kata) > 20:
                raise ActionError("Sandi harus SATU kata (maks. 20 huruf).")
            k = norm(kata)
            if not k:
                raise ActionError("Sandi harus berupa kata.")
            for w, b in zip(s["kata"], s["buka"]):
                if b:
                    continue
                kw = norm(w)
                if k == kw or (len(k) >= 3 and k in kw) or (len(kw) >= 3 and kw in k):
                    raise ActionError(f"Sandi tidak boleh sama dengan atau memuat kata di papan ({w}).")
            j = as_int(a.get("jumlah"), "angka")
            if not 1 <= j <= 9:
                raise ActionError("Angka sandi 1–9.")
            return {"sandi": kata, "jumlah": j}
        if a == "cukup" or (isinstance(a, dict) and a.get("cukup")):
            return "cukup"
        i = as_int(a.get("pilih") if isinstance(a, dict) else a, "nomor kata")
        if not 0 <= i < 25 or s["buka"][i]:
            raise ActionError("Pilih kata yang belum dibuka.")
        return {"pilih": i}

    def default(self, s, p):
        return {"lewat": True} if s["fase"] == "sandi" else "cukup"

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        t = s["giliran"]
        if s["fase"] == "sandi":
            a = actions[s["pemberi"][t]]
            if a.get("lewat"):
                ev.append({"jenis": "sk_lewat", "tim": t})
                s["lewat_beruntun"] += 1
                if s["lewat_beruntun"] >= 4:          # dua tim sama-sama diam 2 kali: game dihentikan
                    m, b = self._sisa(s, "merah"), self._sisa(s, "biru")
                    self._menang(s, "merah" if m < b else "biru" if b < m else "seri", "macet", ev)
                else:
                    self._ganti(s)
            else:
                s["lewat_beruntun"] = 0
                s["petunjuk"] = {"kata": a["sandi"], "jumlah": a["jumlah"], "tim": t, "oleh": n[s["pemberi"][t]]}
                s["sisa_tebak"] = a["jumlah"] + (1 if s["cfg"]["tebak_lebih"] else 0)
                s["fase"] = "tebak"
                s["riwayat"].append({"tim": t, "sandi": a["sandi"], "jumlah": a["jumlah"], "tebakan": []})
                ev.append({"jenis": "sk_sandi", "tim": t, "kata": a["sandi"], "jumlah": a["jumlah"]})
        else:
            pilih = self._pilihan_tim(s, actions)
            if pilih is None:
                ev.append({"jenis": "sk_cukup", "tim": t})
                self._ganti(s)
            else:
                self._buka(s, pilih, ev)
        s["langkah"] += 1
        return ev

    def _pilihan_tim(self, s, actions) -> int | None:
        """Suara terbanyak di antara penebak; seri = pilihan penebak paling awal (urut kursi) di antara yang seri."""
        hitung: dict[Any, int] = {}
        for p in sorted(actions):
            x = actions[p]
            k = "cukup" if x == "cukup" else x["pilih"]
            hitung[k] = hitung.get(k, 0) + 1
        top = max(hitung.values())
        for p in sorted(actions):
            x = actions[p]
            k = "cukup" if x == "cukup" else x["pilih"]
            if hitung[k] == top:
                return None if k == "cukup" else k
        return None

    def _buka(self, s, i: int, ev):
        t = s["giliran"]
        lawan = "biru" if t == "merah" else "merah"
        s["buka"][i] = True
        warna = s["kunci"][i]
        s["riwayat"][-1]["tebakan"].append({"kata": s["kata"][i], "warna": warna})
        ev.append({"jenis": "sk_buka", "tim": t, "kata": s["kata"][i], "warna": warna})
        if warna == "bom":
            self._menang(s, lawan, "bom", ev)
            return
        for x in ("merah", "biru"):
            if self._sisa(s, x) == 0:
                self._menang(s, x, "habis", ev)
                return
        if warna == t:
            s["sisa_tebak"] -= 1
            if s["sisa_tebak"] > 0:
                return
        self._ganti(s)

    def _ganti(self, s):
        s["giliran"] = "biru" if s["giliran"] == "merah" else "merah"
        s["fase"], s["petunjuk"], s["sisa_tebak"] = "sandi", None, 0

    def _menang(self, s, t: str, sebab: str, ev):
        s["pemenang"], s["sebab"] = t, sebab
        ev.append({"jenis": "sk_akhir", "tim": t, "sebab": sebab})

    def reveal(self, s):
        return {"kunci": dict(zip(s["kata"], s["kunci"]))}

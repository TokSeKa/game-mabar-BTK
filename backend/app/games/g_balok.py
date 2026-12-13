"""Balok Runtuh: balok jatuh versi battle (2–12 orang, juga bisa sendirian). Hapus 2+ baris → kirim baris sampah ke lawan;
papan penuh = kalah; yang terakhir bertahan menang.

Simulasi papan (gravitasi, rotasi SRS, hapus baris) berjalan di browser (`balok_mesin.ts`) dengan benih yang sama untuk
semua pemain. Server hanya menerima laporan tiap balok mendarat, menghitung serangan, mengurangi antrean sampah pelapor, dan
meneruskan sisanya ke sasaran. Laporan bisa dipalsukan: diterima karena dimainkan bersama teman (tertulis di aturan).
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

LEBAR, TINGGI = 10, 20
HURUF = set(".GIJLOSTZ")
SERANGAN = {0: 0, 1: 0, 2: 1, 3: 2, 4: 4}
MODE_SASARAN = ("acak", "penyerang", "terlemah")
LAPORAN_MAKS = 12             # laporan balok per aksi (klien mengumpulkan laporan selama menunggu balasan server)
DIAM_MAKS = 5                 # waktu habis berturut-turut (pemain hilang) → dianggap kalah
KECEPATAN = {"santai": 1.0, "normal": 0.8, "cepat": 0.5}


def serangan(hapus: int, combo: int) -> int:
    """Baris sampah yang dikirim: hapus 2 → 1, 3 → 2, 4 → 4; combo (hapus beruntun) +1 mulai combo ke-2."""
    return SERANGAN.get(hapus, 0) + (1 if hapus > 0 and combo >= 2 else 0)


def tinggi_tumpukan(papan: str) -> int:
    for r in range(TINGGI):
        if any(c != "." for c in papan[r * LEBAR:(r + 1) * LEBAR]):
            return TINGGI - r
    return 0


class BalokRuntuh(Game):
    id = "balok"
    nama = "Balok Runtuh"
    ringkas = "Balok jatuh versi battle: hapus baris untuk mengirim baris sampah ke lawan, bertahan paling lama. 1–12 orang."
    kategori = "simultan"
    min_pemain = 1
    max_pemain = 12
    mandiri = True
    sembunyi_timer = True
    bot = False
    timer = 600
    label_skor = "Poin"
    hint_aksi = '{"kunci": {"papan": "200 karakter", "hapus": 0..4, "terima": k, "dari": i}}, {"sasaran": "acak"}, {"kalah": true}'
    settings = [
        Setting("kecepatan", "Kecepatan awal", "pilihan", "normal",
                pilihan=[["santai", "Santai (1 baris/detik)"], ["normal", "Normal (1 baris/0,8 detik)"], ["cepat", "Cepat (1 baris/0,5 detik)"]],
                ket="Makin cepat setiap 30 detik."),
    ]
    aturan = """
- Papan 10 × 20. Tujuh bentuk balok datang dengan urutan **"kantong 7"** dari benih yang **sama untuk semua pemain**. Ada
  **simpan** (sekali per balok), **bayangan**, turun pelan, **jatuh cepat**, dan rotasi SRS dengan *wall kick*.
- Kecepatan awal 1 baris per 0,8 detik (bisa santai/cepat), makin cepat setiap 30 detik.
- **Serangan**: hapus 2 baris → kirim 1 baris sampah, 3 → 2, 4 → 4. **Combo** (hapus di balok-balok berturut-turut) +1 mulai
  combo ke-2. Serangan mengurangi dulu sampah yang sedang menunggu untukmu; sisanya dikirim ke **sasaran**.
- **Baris sampah** masuk dari bawah dengan satu lubang (kolom acak) setelah balokmu berikutnya mendarat tanpa menghapus baris.
- **Sasaran**: acak (bawaan), **penyerangku** (yang terakhir menyerangmu), atau **terlemah** (tumpukan paling tinggi). Ganti kapan saja.
- Balok tidak muat lagi = **kalah**. Yang terakhir bertahan menang; peringkat = kebalikan urutan kalah. Main sendirian: skor =
  baris yang dihapus. Hilang dari room lebih dari ±10 detik = kalah.
- Kontrol desktop: ← → geser, ↓ turun pelan, ↑ atau X putar, Z putar balik, Spasi jatuh cepat, C atau Shift simpan. HP: tombol layar.
- Simulasi papan berjalan di browser masing-masing; laporan papan bisa saja dipalsukan, jadi main bareng teman yang jujur. 🙂
"""
    format_aksi = """`{"kunci": {"papan": "<200 karakter>", "hapus": 0..4, "terima": k, "dari": i}}` tiap balok mendarat (boleh daftar
sampai 12 laporan), `{"sasaran": "acak" | "penyerang" | "terlemah"}`, atau `{"kalah": true}`."""

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n}
        s.update(benih=rng(s, "balok").getrandbits(31), hidup=[True] * n, kalah_urut=[], papan=["." * (LEBAR * TINGGI)] * n,
                 baris=[0] * n, kirim=[0] * n, terima=[0] * n, combo=[0] * n, balok=[0] * n,
                 sampah=[[] for _ in range(n)], masuk=[0] * n, keluar=[0] * n, batch=[0] * n,
                 mode=["acak"] * n, penyerang=[None] * n, sasaran_akhir=[None] * n, aksi=[0] * n, diam=[0] * n,
                 serang_ke=[0] * n, selesai=False)
        return s

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else [p for p in range(s["n"]) if s["hidup"][p]]

    def _peringkat(self, s) -> list[int | None]:
        """Peringkat akhir/sementara: yang kalah duluan di bawah."""
        n = s["n"]
        out: list[int | None] = [None] * n
        for k, p in enumerate(s["kalah_urut"]):
            out[p] = n - k
        if s["selesai"]:
            for p in range(n):
                if out[p] is None:
                    out[p] = 1
        return out

    def _view(self, s):
        n = s["n"]
        return {"benih": s["benih"], "kecepatan": KECEPATAN[s["cfg"]["kecepatan"]], "hidup": list(s["hidup"]),
                "papan": list(s["papan"]), "baris": list(s["baris"]), "kirim": list(s["kirim"]), "balok": list(s["balok"]),
                "menunggu": [len(s["sampah"][p]) for p in range(n)], "mode": list(s["mode"]),
                "peringkat": self._peringkat(s), "kalah_urut": list(s["kalah_urut"]), "selesai": s["selesai"],
                "sasaran_akhir": list(s["sasaran_akhir"]), "solo": n == 1}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s)

    def observe(self, s, p):
        return {**self._view(s), "saya": p, "nama_saya": s["names"][p], "aksi_saya": s["aksi"][p],
                "antre": {"mulai": s["keluar"][p], "lubang": list(s["sampah"][p])}, "penyerang": s["penyerang"][p]}

    # ------------------------------------------------------------ aksi
    def _laporan(self, x: Any) -> dict[str, Any]:
        if not isinstance(x, dict):
            raise ActionError("Laporan balok harus objek.")
        papan = x.get("papan")
        if not isinstance(papan, str) or len(papan) != LEBAR * TINGGI or not set(papan) <= HURUF:
            raise ActionError("papan harus 200 karakter dari .GIJLOSTZ.")
        hapus = as_int(x.get("hapus", 0), "hapus")
        if not 0 <= hapus <= 4:
            raise ActionError("hapus 0–4.")
        terima = as_int(x.get("terima", 0), "terima")
        dari = as_int(x.get("dari", 0), "dari")
        if not 0 <= terima <= 40 or not 0 <= dari <= 10**7:
            raise ActionError("terima/dari tidak sah.")
        return {"papan": papan, "hapus": hapus, "terima": terima, "dari": dari}

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Kamu sudah kalah atau permainan selesai.")
        if not isinstance(a, dict):
            raise ActionError('Kirim {"kunci": {...}}, {"sasaran": ...}, atau {"kalah": true}.')
        if a.get("kalah") is True:
            return {"kalah": True}
        if a.get("diam") is True:
            return {"diam": True}
        if "sasaran" in a:
            if a["sasaran"] not in MODE_SASARAN:
                raise ActionError("sasaran: acak, penyerang, atau terlemah.")
            return {"sasaran": a["sasaran"]}
        k = a.get("kunci")
        if isinstance(k, dict):
            k = [k]
        if not isinstance(k, list) or not 1 <= len(k) <= LAPORAN_MAKS:
            raise ActionError(f"kunci harus satu laporan atau daftar 1–{LAPORAN_MAKS} laporan.")
        out = {"kunci": [self._laporan(x) for x in k]}
        if a.get("kalah_setelah") is True:
            out["kalah_setelah"] = True
        return out

    def default(self, s, p):
        return {"diam": True}

    def _sasaran(self, s, p) -> int | None:
        lain = [q for q in range(s["n"]) if q != p and s["hidup"][q]]
        if not lain:
            return None
        mode = s["mode"][p]
        if mode == "penyerang" and s["penyerang"][p] in lain:
            return s["penyerang"][p]
        if mode == "terlemah":
            return max(lain, key=lambda q: (tinggi_tumpukan(s["papan"][q]), -q))
        s["serang_ke"][p] += 1
        return rng(s, "sasaran", p, s["serang_ke"][p]).choice(lain)

    def _kirim(self, s, p, q, jumlah, ev) -> None:
        s["batch"][q] += 1
        lubang = rng(s, "lubang", q, s["batch"][q]).randrange(LEBAR)
        s["sampah"][q].extend([lubang] * jumlah)
        s["masuk"][q] += jumlah
        s["kirim"][p] += jumlah
        s["penyerang"][q] = p
        s["sasaran_akhir"][p] = q
        ev.append({"jenis": "br_serang", "dari": s["names"][p], "ke": s["names"][q], "baris": jumlah})

    def _satu(self, s, p, a, ev) -> None:
        s["aksi"][p] += 1
        if "diam" in a:
            s["diam"][p] += 1
            if s["diam"][p] >= DIAM_MAKS:
                self._kalah(s, p, ev)
            return
        s["diam"][p] = 0
        if "kalah" in a:
            self._kalah(s, p, ev)
            return
        if "sasaran" in a:
            s["mode"][p] = a["sasaran"]
            return
        for lap in a["kunci"]:
            s["balok"][p] += 1
            s["papan"][p] = lap["papan"]
            # sampah yang sudah dimasukkan klien ke papannya (dihitung dari indeks global, aman kalau tumpang-tindih)
            if lap["terima"]:
                akhir = min(lap["dari"] + lap["terima"], s["masuk"][p])
                buang = max(0, akhir - s["keluar"][p])
                del s["sampah"][p][:buang]
                s["keluar"][p] += buang
                s["terima"][p] += buang
            if lap["hapus"] > 0:
                s["combo"][p] += 1
                s["baris"][p] += lap["hapus"]
                kuat = serangan(lap["hapus"], s["combo"][p])
                tahan = min(kuat, len(s["sampah"][p]))
                if tahan:
                    del s["sampah"][p][:tahan]
                    s["keluar"][p] += tahan
                sisa = kuat - tahan
                if sisa > 0:
                    q = self._sasaran(s, p)
                    if q is not None:
                        self._kirim(s, p, q, sisa, ev)
                if lap["hapus"] >= 4:
                    ev.append({"jenis": "br_empat", "p": s["names"][p]})
            else:
                s["combo"][p] = 0
        if a.get("kalah_setelah"):
            self._kalah(s, p, ev)

    def _kalah(self, s, p, ev) -> None:
        if not s["hidup"][p]:
            return
        s["hidup"][p] = False
        s["kalah_urut"].append(p)
        s["sampah"][p] = []
        ev.append({"jenis": "br_kalah", "p": s["names"][p], "sisa": sum(s["hidup"])})
        hidup = [q for q in range(s["n"]) if s["hidup"][q]]
        if (s["n"] >= 2 and len(hidup) <= 1) or not hidup:
            s["selesai"] = True
            ev.append({"jenis": "br_akhir", "juara": s["names"][hidup[0]] if hidup else None})

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        for p in sorted(actions):
            if s["selesai"]:
                break
            if not s["hidup"][p]:
                continue
            try:
                a = self.validate(s, p, actions[p])
            except ActionError:
                a = self.default(s, p)
            self._satu(s, p, a, ev)
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        if s["n"] == 1:
            return [float(s["baris"][0])]
        pk = self._peringkat(s)
        return [float(s["n"] + 1 - (pk[p] or 1)) for p in range(s["n"])]

    def tiebreak(self, s):
        return [float(x) for x in s["baris"]]

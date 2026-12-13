# Panduan Bot: Kartu Remi Nusantara

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Tiga permainan kartu remi favorit: Capsa Banting, Remi 41, dan Cangkulan. Bisa lawan bot.**

Pemain: 2–6. Fungsi wajib: `def aksi():`.

## Aturan

Pilih permainannya di pengaturan **Permainan**. Kartu remi biasa 52 lembar.

**Capsa Banting** (2–4 pemain)
- 4 pemain 13 kartu; 3 pemain 17 kartu (sisa 1 kartu ke pemegang kartu terkecil); 2 pemain 13 kartu (sisanya tidak dipakai).
- Urutan angka **3 < 4 < … < K < A < 2**, urutan jenis **♦ < ♣ < ♥ < ♠**.
- Pemegang kartu terkecil (biasanya **3♦**) membuka, dan kombinasi pertamanya harus berisi kartu itu.
- Kombinasi: **tunggal**, **pasang**, **tris**, atau **5 kartu**: straight < flush < full house < empat+1 < straight flush.
  Straight dibandingkan dari kartu puncaknya (A boleh di A2345 atau 10JQKA, tidak boleh berputar seperti JQKA2); flush dari
  kartu tertinggi. Kombinasi harus berukuran sama dan lebih tinggi dari meja.
- **Bom** (empat+1 atau straight flush) boleh mengalahkan tunggal 2 atau pasang 2.
- **Lewat**: yang sudah lewat tidak ikut lagi sampai meja bersih. Kalau semua lewat, pemain terakhir yang mengeluarkan kartu
  memulai kombinasi bebas.
- Ronde selesai saat ada yang habis kartunya. Sisa kartu jadi **minus**: ×2 kalau ≥ 10 kartu, ×3 kalau belum mengeluarkan satu
  kartu pun. Bawaan 5 ronde; minus paling sedikit menang.

**Remi 41** (2–6 pemain, 4 kartu per pemain)
- Giliran: **ambil** 1 kartu dari tumpukan tertutup atau kartu buangan teratas pemain sebelummu, lalu **buang** 1 kartu.
- Nilai: A = 11, K/Q/J/10 = 10, kartu lain sesuai angka. **Skor tangan** = jumlah jenis terbanyak − jumlah kartu jenis lain.
- Tepat **41** (A + tiga kartu bernilai 10 sejenis) → ronde langsung selesai.
- **Ketuk**: setelah membuang boleh mengetuk → tiap pemain lain dapat satu giliran terakhir, lalu semua membuka kartu.
  Tumpukan habis → ronde selesai. Skor tangan ditambahkan ke total; bawaan 5 ronde, total tertinggi menang.

**Cangkulan** (2–6 pemain, 7 kartu per pemain)
- Satu kartu tumpukan dibuka untuk menentukan jenis trik pertama.
- Tiap pemain wajib mengikuti jenis kartu pembuka trik. Tidak punya → **mencangkul** otomatis dari tumpukan sampai dapat jenis
  itu (tumpukan habis → lewat).
- Kartu tertinggi (A tertinggi) menang trik dan membuka trik berikutnya dengan kartu bebas.
- Urutan habis kartu = peringkat; yang terakhir masih memegang kartu kalah. Poin per ronde = jumlah pemain − 1 − peringkat.
  Bawaan 3 ronde.

## Aksi yang dikembalikan

- **Capsa**: `{"keluar": ["3d", "3s"]}` atau `{"lewat": true}` (lewat hanya kalau meja tidak kosong).
- **41**: fase `ambil`: `{"ambil": "tumpukan"}` / `{"ambil": "buangan"}`; fase `buang`: `{"buang": "Kh", "ketuk": false}`.
- **Cangkulan**: `{"main": "Ah"}`. Mencangkul dijalankan server; kamu hanya dapat giliran kalau punya kartu sah.
- Semua aksi yang sah ada di `langkah_sah()` (Capsa: urut dari kombinasi terlemah).

## Isi `info()`

```
{ "mode": "capsa" | "41" | "cangkul", "ronde": 2, "ronde_maks": 5, "giliran": 1,
  "tangan": ["3d", "5c", ...],            # kartumu (urut)
  "jumlah_kartu": [13, 12, 13, 13], "total": [-4, 0, -12, -6],
  # Capsa
  "meja": {"kartu": ["9s"], "jenis": "tunggal", "oleh": 3} atau None, "lewat": [0, 2], "buka": "3d" atau None,
  # 41
  "fase": "ambil" | "buang", "tumpukan": 30, "buang": [["Kh", "2c"], [...], ...], "buangan_ambil": "2c" atau None,
  "ketuk": {"oleh": 2, "sisa": 1} atau None,
  # Cangkulan
  "kartu_buka": "7h", "jenis_trik": "h" atau None, "trik": [[0, "9h"], [1, "Jh"]], "habis": [2],
  "riwayat": [ {"ronde": 1, "poin": [0, -4, -26, -6]} ] }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `mode()` | Permainan yang dipakai: "capsa", "41", atau "cangkul". |
| `tangan()` | Daftar kartumu, urut dari terkecil. |
| `langkah_sah()` | Semua aksi yang sah sekarang. Capsa: urut dari kombinasi terlemah, `{"lewat": true}` di akhir kalau boleh lewat. |
| `nilai_kombinasi(kartu)` | Kombinasi Capsa dari daftar kartu: {"jenis": "pasang", "label": "Pasang K", "bom": False} atau None kalau bukan kombinasi. |
| `skor_tangan(kartu)` | Skor 41 untuk daftar kartu (tanpa argumen = tanganmu). |
| `nilai_kartu(k)` | Nilai kartu di 41: A = 11, 10/J/Q/K = 10, lainnya sesuai angka. |
| `jenis_terbanyak(kartu)` | Jenis ("s", "h", "d", "c") dengan jumlah nilai 41 terbesar (tanpa argumen = tanganmu). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Permainan (`mode`) | capsa |  |
| Dasar | Jumlah ronde (`ronde`) | 0 | 0 = bawaan permainan (Capsa & 41: 5, Cangkulan: 3). |

## Bahasa bot (sama untuk semua game)

- Bot ditulis dalam **subset Python** dan dijalankan interpreter khusus (bukan Python biasa).
- Boleh: variabel, `+ - * / // % **`, perbandingan, `and/or/not`, `if/elif/else`, `for`, `while`, `break`, `continue`,
  `def` (fungsi bantu), `lambda`, list, dict, tuple, comprehension, f-string, dan fungsi bawaan
  `len, range, min, max, sum, abs, round, int, float, str, bool, list, dict, tuple, sorted, reversed, enumerate, zip, any, all, print`.
- Method list: `append, extend, insert, pop, remove, index, count, copy, reverse, sort, clear`.
  Method dict: `get, keys, values, items, copy, pop, setdefault, update, clear`. Method teks: `upper, lower, strip, split, join, replace, find, count, startswith, endswith`.
- **Dilarang/tidak ada:** `import`, `random`, `class`, `try/except`, `global`, `with`, `yield`, set `{1,2}`, atribut berawalan `_`, `open/eval/exec/getattr/type`.
- **Tidak ada memori antar langkah.** Setiap kali bot dipanggil, seluruh kode dijalankan dari nol. Semua informasi diambil dari `info()`.
- **Tidak ada keacakan.** Bot yang sama dengan info yang sama selalu memberi aksi yang sama.
- Batas: 20.000 langkah per pemanggilan, list/teks maks 10.000 isi. Kalau bot error atau aksinya tidak valid, langkah itu memakai **aksi bawaan**.
  Error 3 kali berturut-turut → bot dimatikan dan selalu memakai aksi bawaan.
- `print(...)` ditulis ke log botmu (hanya kamu yang bisa melihat, muncul di layar hasil).

## Contoh bot

### Hemat

Capsa: kombinasi terkecil yang menang, bom disimpan. 41: ketuk di skor ≥ 30. Cangkulan: kartu terkecil.

```python

def capsa_hemat():
    keluar = [a for a in langkah_sah() if "keluar" in a]
    if not keluar:
        return {"lewat": True}
    biasa = [a for a in keluar if not nilai_kombinasi(a["keluar"])["bom"]]
    if info()["meja"] is None:
        for uk in [5, 3, 2, 1]:
            pil = [a for a in biasa if len(a["keluar"]) == uk]
            if pil:
                return pil[0]
        return keluar[0]
    if biasa:
        return biasa[0]
    if len(tangan()) <= 6:
        return keluar[0]
    return {"lewat": True}


def main41(batas_ketuk):
    t = tangan()
    if info()["fase"] == "ambil":
        b = info()["buangan_ambil"]
        if b is not None and b[1] == jenis_terbanyak() and nilai_kartu(b) >= 7:
            return {"ambil": "buangan"}
        if info()["tumpukan"] == 0 and b is not None:
            return {"ambil": "buangan"}
        return {"ambil": "tumpukan"}
    utama = jenis_terbanyak()
    lain = [k for k in t if k[1] != utama]
    calon = lain if lain else t
    buang = calon[0]
    for k in calon:
        if nilai_kartu(k) < nilai_kartu(buang):
            buang = k
    sisa = [k for k in t if k != buang]
    ketuk = info()["ketuk"] is None and skor_tangan(sisa) >= batas_ketuk
    return {"buang": buang, "ketuk": ketuk}


def cangkul_rendah():
    return langkah_sah()[0]

def aksi():
    if mode() == "capsa":
        return capsa_hemat()
    if mode() == "41":
        return main41(30)
    return cangkul_rendah()
```

### Banting

Capsa: keluarkan kombinasi paling banyak kartu dan paling kuat. 41: ketuk di skor ≥ 25. Cangkulan: kartu terbesar.

```python

def capsa_hemat():
    keluar = [a for a in langkah_sah() if "keluar" in a]
    if not keluar:
        return {"lewat": True}
    biasa = [a for a in keluar if not nilai_kombinasi(a["keluar"])["bom"]]
    if info()["meja"] is None:
        for uk in [5, 3, 2, 1]:
            pil = [a for a in biasa if len(a["keluar"]) == uk]
            if pil:
                return pil[0]
        return keluar[0]
    if biasa:
        return biasa[0]
    if len(tangan()) <= 6:
        return keluar[0]
    return {"lewat": True}


def main41(batas_ketuk):
    t = tangan()
    if info()["fase"] == "ambil":
        b = info()["buangan_ambil"]
        if b is not None and b[1] == jenis_terbanyak() and nilai_kartu(b) >= 7:
            return {"ambil": "buangan"}
        if info()["tumpukan"] == 0 and b is not None:
            return {"ambil": "buangan"}
        return {"ambil": "tumpukan"}
    utama = jenis_terbanyak()
    lain = [k for k in t if k[1] != utama]
    calon = lain if lain else t
    buang = calon[0]
    for k in calon:
        if nilai_kartu(k) < nilai_kartu(buang):
            buang = k
    sisa = [k for k in t if k != buang]
    ketuk = info()["ketuk"] is None and skor_tangan(sisa) >= batas_ketuk
    return {"buang": buang, "ketuk": ketuk}


def cangkul_rendah():
    return langkah_sah()[0]

def aksi():
    sah = langkah_sah()
    if mode() == "capsa":
        keluar = [a for a in sah if "keluar" in a]
        if not keluar:
            return {"lewat": True}
        terbesar = keluar[-1]
        for a in keluar:
            if len(a["keluar"]) > len(terbesar["keluar"]):
                terbesar = a
        return terbesar
    if mode() == "41":
        return main41(25)
    return sah[-1]
```

### Kumpul Jenis

41: kumpulkan satu jenis, ketuk di skor ≥ 35. Capsa & Cangkulan: hemat.

```python

def capsa_hemat():
    keluar = [a for a in langkah_sah() if "keluar" in a]
    if not keluar:
        return {"lewat": True}
    biasa = [a for a in keluar if not nilai_kombinasi(a["keluar"])["bom"]]
    if info()["meja"] is None:
        for uk in [5, 3, 2, 1]:
            pil = [a for a in biasa if len(a["keluar"]) == uk]
            if pil:
                return pil[0]
        return keluar[0]
    if biasa:
        return biasa[0]
    if len(tangan()) <= 6:
        return keluar[0]
    return {"lewat": True}


def main41(batas_ketuk):
    t = tangan()
    if info()["fase"] == "ambil":
        b = info()["buangan_ambil"]
        if b is not None and b[1] == jenis_terbanyak() and nilai_kartu(b) >= 7:
            return {"ambil": "buangan"}
        if info()["tumpukan"] == 0 and b is not None:
            return {"ambil": "buangan"}
        return {"ambil": "tumpukan"}
    utama = jenis_terbanyak()
    lain = [k for k in t if k[1] != utama]
    calon = lain if lain else t
    buang = calon[0]
    for k in calon:
        if nilai_kartu(k) < nilai_kartu(buang):
            buang = k
    sisa = [k for k in t if k != buang]
    ketuk = info()["ketuk"] is None and skor_tangan(sisa) >= batas_ketuk
    return {"buang": buang, "ketuk": ketuk}


def cangkul_rendah():
    return langkah_sah()[0]

def aksi():
    if mode() == "41":
        return main41(35)
    if mode() == "capsa":
        return capsa_hemat()
    return cangkul_rendah()
```

### Buang Tinggi

Cangkulan: buang kartu tertinggi supaya menang trik dan memilih jenis. Lainnya: hemat.

```python

def capsa_hemat():
    keluar = [a for a in langkah_sah() if "keluar" in a]
    if not keluar:
        return {"lewat": True}
    biasa = [a for a in keluar if not nilai_kombinasi(a["keluar"])["bom"]]
    if info()["meja"] is None:
        for uk in [5, 3, 2, 1]:
            pil = [a for a in biasa if len(a["keluar"]) == uk]
            if pil:
                return pil[0]
        return keluar[0]
    if biasa:
        return biasa[0]
    if len(tangan()) <= 6:
        return keluar[0]
    return {"lewat": True}


def main41(batas_ketuk):
    t = tangan()
    if info()["fase"] == "ambil":
        b = info()["buangan_ambil"]
        if b is not None and b[1] == jenis_terbanyak() and nilai_kartu(b) >= 7:
            return {"ambil": "buangan"}
        if info()["tumpukan"] == 0 and b is not None:
            return {"ambil": "buangan"}
        return {"ambil": "tumpukan"}
    utama = jenis_terbanyak()
    lain = [k for k in t if k[1] != utama]
    calon = lain if lain else t
    buang = calon[0]
    for k in calon:
        if nilai_kartu(k) < nilai_kartu(buang):
            buang = k
    sisa = [k for k in t if k != buang]
    ketuk = info()["ketuk"] is None and skor_tangan(sisa) >= batas_ketuk
    return {"buang": buang, "ketuk": ketuk}


def cangkul_rendah():
    return langkah_sah()[0]

def aksi():
    if mode() == "cangkul":
        return langkah_sah()[-1]
    if mode() == "41":
        return main41(30)
    return capsa_hemat()
```


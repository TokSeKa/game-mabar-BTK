# Panduan Bot: Saham Gorengan

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Dirikan perusahaan gorengan di papan 12×9, beli sahamnya, lalu biarkan perusahaan besar mencaplok yang kecil: pemegang saham terbesar dapat bonus. Uang terbanyak menang.**

Pemain: 2–6. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** uang terbanyak di akhir game.

**Giliranmu:** 1) pasang satu petak dari tanganmu, 2) beli sampai 3 saham perusahaan yang sudah berdiri, 3) ambil petak baru.

- Petak yang menyambung ke petak lepas **mendirikan perusahaan** baru (pilih yang mana). Pendiri dapat 1 saham gratis.
- Petak yang menyambung ke satu perusahaan **membesarkannya**. Harga saham naik mengikuti ukuran perusahaan.
- Petak yang menyambungkan dua perusahaan atau lebih memicu **pencaplokan**: yang terbesar bertahan, yang lain bubar.
  Pemegang saham terbanyak perusahaan yang bubar dapat **bonus 10× harga saham**, terbanyak kedua **5×**. Lalu tiap
  pemegang saham memilih: **jual**, **tukar 2:1** dengan saham perusahaan yang bertahan, atau **simpan**.
- Perusahaan dengan 11+ petak **aman** (tidak bisa dicaplok).
- Saat ada perusahaan 41+ petak atau semua perusahaan aman, pemain yang sedang giliran boleh **mengakhiri game**: semua
  bonus dibayar dan semua saham dijual.

Perusahaan murah: Tahu Bulat, Cireng · sedang: Bakwan, Pisang Molen, Risol · mahal: Lumpia, Martabak.

## Aksi yang dikembalikan

`{"petak": "5C", "dirikan": nomor_pt, "bertahan": nomor_pt}`, `{"jual": n, "tukar": n}`,
`{"beli": {"0": 2, "5": 1}}`, tambahkan `"akhiri": true` untuk mengakhiri game (kalau syaratnya terpenuhi).

## Isi `info()`

```
{ "fase": "pasang" | "jual" | "beli", "giliran": "Ani", "uang_saya": 5400, "saham_saya": [0, 2, 0, 0, 1, 0, 0],
  "tangan": [{"petak": "5C", "jenis": "biasa" | "dirikan" | "besar" | "gabung" | "tidak" | "mati", ...}, ...],
  "pt": [{"nama": "Tahu Bulat", "ukuran": 4, "harga": 400, "bank": 22, "aman": false, "aktif": true}, ...],
  "gabung": {"bubar": 2, "bertahan": 5, "giliran": "Ani"} atau None, "bisa_akhiri": false,
  "uang": {...}, "saham": {...} }          # uang & saham pemain lain (kalau tidak dirahasiakan)
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `pilihan_pasang()` | Petak yang bisa dipasang: [{"aksi": {...}, "jenis": "dirikan", "pt": 3, "bonus_saya": 0, "saham_saya": 0}, ...]. "bonus_saya" = perkiraan bonusmu dari pencaplokan yang dipicu petak itu. |
| `pilihan_beli()` | Perusahaan yang sahamnya bisa kamu beli: [{"pt": 1, "harga": 400, "saya": 2, "lawan_maks": 3, "ukuran": 4, "aman": False, "bank": 20}, ...]. "lawan_maks" = saham terbanyak milik satu lawan (None kalau dirahasiakan). |
| `kekayaan(kursi)` | Perkiraan kekayaan: uang + nilai jual saham (tanpa argumen = milikmu; None kalau dirahasiakan). |
| `pemimpin_lain()` | Kekayaan lawan terkaya (None kalau dirahasiakan). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Modal awal (`modal`) | 6000 |  |
| Informasi (kabut) | Saham & uang pemain lain dirahasiakan (`saham_rahasia`) | False |  |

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

### Investor

Kejar mayoritas di perusahaan yang sudah dipegang, picu pencaplokan yang memberi bonus, tukar saham saat dicaplok.

```python

def pasang(pendiri):
    terbaik, nilai = None, -9999
    for c in pilihan_pasang():
        n = c["bonus_saya"] / 100
        if c["jenis"] == "dirikan":
            n += 8 if pendiri else 4
        elif c["jenis"] == "besar":
            n += 1 + c["saham_saya"]
        elif c["jenis"] == "gabung":
            n += 2
        if n > nilai:
            terbaik, nilai = c, n
    if terbaik is None:
        return {"lewat": True}
    return terbaik["aksi"]


def beli(batas_harga, sisa_uang):
    uang = info()["uang_saya"]
    beli = {}
    total = 0
    calon = pilihan_beli()
    urut = sorted(calon, key=lambda c: (-(c["saya"] > 0 or c["ukuran"] <= 3), c["harga"]))
    for c in urut:
        if total >= 3:
            break
        if c["harga"] > batas_harga or c["aman"] and c["saya"] == 0:
            continue
        lawan = c["lawan_maks"] if c["lawan_maks"] is not None else 0
        perlu = min(3 - total, max(1, lawan + 1 - c["saya"]), c["bank"])
        while perlu > 0 and uang - c["harga"] >= sisa_uang:
            beli[str(c["pt"])] = beli.get(str(c["pt"]), 0) + 1
            uang -= c["harga"]
            total += 1
            perlu -= 1
    out = {"beli": beli}
    if info()["bisa_akhiri"]:
        pl = pemimpin_lain()
        if pl is None or kekayaan() > pl:
            out["akhiri"] = True
    return out


def jual(tukar_dulu):
    g = info()["gabung"]
    punya = info()["saham_saya"][g["bubar"]]
    if tukar_dulu:
        bank = info()["pt"][g["bertahan"]]["bank"]
        tukar = min(punya - punya % 2, bank * 2)
        return {"jual": 0, "tukar": tukar}
    return {"jual": punya, "tukar": 0}


def main(pendiri, batas_harga, sisa_uang, tukar_dulu):
    f = info()["fase"]
    if f == "pasang":
        if info()["bisa_akhiri"]:
            pl = pemimpin_lain()
            if pl is not None and kekayaan() > pl * 1.1:
                return {"akhiri": True}
        return pasang(pendiri)
    if f == "jual":
        return jual(tukar_dulu)
    return beli(batas_harga, sisa_uang)

def aksi():
    return main(False, 900, 1000, True)
```

### Pendiri

Rajin mendirikan perusahaan baru dan membeli saham perusahaan kecil yang murah.

```python

def pasang(pendiri):
    terbaik, nilai = None, -9999
    for c in pilihan_pasang():
        n = c["bonus_saya"] / 100
        if c["jenis"] == "dirikan":
            n += 8 if pendiri else 4
        elif c["jenis"] == "besar":
            n += 1 + c["saham_saya"]
        elif c["jenis"] == "gabung":
            n += 2
        if n > nilai:
            terbaik, nilai = c, n
    if terbaik is None:
        return {"lewat": True}
    return terbaik["aksi"]


def beli(batas_harga, sisa_uang):
    uang = info()["uang_saya"]
    beli = {}
    total = 0
    calon = pilihan_beli()
    urut = sorted(calon, key=lambda c: (-(c["saya"] > 0 or c["ukuran"] <= 3), c["harga"]))
    for c in urut:
        if total >= 3:
            break
        if c["harga"] > batas_harga or c["aman"] and c["saya"] == 0:
            continue
        lawan = c["lawan_maks"] if c["lawan_maks"] is not None else 0
        perlu = min(3 - total, max(1, lawan + 1 - c["saya"]), c["bank"])
        while perlu > 0 and uang - c["harga"] >= sisa_uang:
            beli[str(c["pt"])] = beli.get(str(c["pt"]), 0) + 1
            uang -= c["harga"]
            total += 1
            perlu -= 1
    out = {"beli": beli}
    if info()["bisa_akhiri"]:
        pl = pemimpin_lain()
        if pl is None or kekayaan() > pl:
            out["akhiri"] = True
    return out


def jual(tukar_dulu):
    g = info()["gabung"]
    punya = info()["saham_saya"][g["bubar"]]
    if tukar_dulu:
        bank = info()["pt"][g["bertahan"]]["bank"]
        tukar = min(punya - punya % 2, bank * 2)
        return {"jual": 0, "tukar": tukar}
    return {"jual": punya, "tukar": 0}


def main(pendiri, batas_harga, sisa_uang, tukar_dulu):
    f = info()["fase"]
    if f == "pasang":
        if info()["bisa_akhiri"]:
            pl = pemimpin_lain()
            if pl is not None and kekayaan() > pl * 1.1:
                return {"akhiri": True}
        return pasang(pendiri)
    if f == "jual":
        return jual(tukar_dulu)
    return beli(batas_harga, sisa_uang)

def aksi():
    return main(True, 700, 500, True)
```

### Hemat

Hanya membeli saham murah (≤ 500), menyimpan banyak uang, dan menjual semua saham saat dicaplok.

```python

def pasang(pendiri):
    terbaik, nilai = None, -9999
    for c in pilihan_pasang():
        n = c["bonus_saya"] / 100
        if c["jenis"] == "dirikan":
            n += 8 if pendiri else 4
        elif c["jenis"] == "besar":
            n += 1 + c["saham_saya"]
        elif c["jenis"] == "gabung":
            n += 2
        if n > nilai:
            terbaik, nilai = c, n
    if terbaik is None:
        return {"lewat": True}
    return terbaik["aksi"]


def beli(batas_harga, sisa_uang):
    uang = info()["uang_saya"]
    beli = {}
    total = 0
    calon = pilihan_beli()
    urut = sorted(calon, key=lambda c: (-(c["saya"] > 0 or c["ukuran"] <= 3), c["harga"]))
    for c in urut:
        if total >= 3:
            break
        if c["harga"] > batas_harga or c["aman"] and c["saya"] == 0:
            continue
        lawan = c["lawan_maks"] if c["lawan_maks"] is not None else 0
        perlu = min(3 - total, max(1, lawan + 1 - c["saya"]), c["bank"])
        while perlu > 0 and uang - c["harga"] >= sisa_uang:
            beli[str(c["pt"])] = beli.get(str(c["pt"]), 0) + 1
            uang -= c["harga"]
            total += 1
            perlu -= 1
    out = {"beli": beli}
    if info()["bisa_akhiri"]:
        pl = pemimpin_lain()
        if pl is None or kekayaan() > pl:
            out["akhiri"] = True
    return out


def jual(tukar_dulu):
    g = info()["gabung"]
    punya = info()["saham_saya"][g["bubar"]]
    if tukar_dulu:
        bank = info()["pt"][g["bertahan"]]["bank"]
        tukar = min(punya - punya % 2, bank * 2)
        return {"jual": 0, "tukar": tukar}
    return {"jual": punya, "tukar": 0}


def main(pendiri, batas_harga, sisa_uang, tukar_dulu):
    f = info()["fase"]
    if f == "pasang":
        if info()["bisa_akhiri"]:
            pl = pemimpin_lain()
            if pl is not None and kekayaan() > pl * 1.1:
                return {"akhiri": True}
        return pasang(pendiri)
    if f == "jual":
        return jual(tukar_dulu)
    return beli(batas_harga, sisa_uang)

def aksi():
    return main(False, 500, 2500, False)
```


# Panduan Bot: Nekat 7

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Ambil kartu atau berhenti, semua bersamaan. Angka kembar = poin ronde hangus, 7 angka berbeda = bonus. Gaya Flip 7, sampai 12 orang.**

Pemain: 2–12. Fungsi wajib: `def aksi():`.

## Aturan

- **Dek 94 kartu**: kartu angka **0–12** (jumlah salinan = nilainya, angka 0 hanya satu), pengubah **+2, +4, +6, +8, +10, ×2**,
  dan kartu aksi **Beku**, **Ambil Tiga**, **Nyawa Kedua** (masing-masing 3).
- Awal ronde: tiap pemain mendapat 1 kartu terbuka. Lalu tiap putaran **semua pemain yang masih aktif memilih bersamaan**:
  **Ambil** (dapat 1 kartu lagi) atau **Berhenti** (mengamankan poin ronde ini). Waktu habis = Berhenti.
- **Angka kembar → hangus**: poin ronde ini 0. Kalau punya **Nyawa Kedua**, nyawa dan kartu kembar itu dibuang dan kamu selamat.
- **7 angka berbeda** → bonus (bawaan +15) dan ronde langsung selesai untuk semua. Pemain lain mengamankan poinnya, kecuali yang hangus.
- **Kartu aksi**: penerimanya memilih sasaran (pemain yang masih aktif, boleh diri sendiri).
  **Beku**: sasaran langsung berhenti dan mengamankan poinnya. **Ambil Tiga**: sasaran menerima 3 kartu beruntun (berhenti lebih
  awal kalau hangus atau mencapai 7 angka); kartu aksi yang keluar di tengahnya diselesaikan setelah ketiga kartu.
  **Nyawa Kedua**: dipegang sendiri (maksimal 1); kalau sudah punya, harus diberikan ke pemain aktif lain yang belum punya.
- **Poin ronde** = jumlah angka (×2 kalau punya ×2) + pengubah tambah. Yang pertama mencapai **target** (bawaan 200) di akhir
  ronde menang. Seri: lebih banyak ronde 7 angka, lalu lebih sedikit hangus.
- Dek tidak dikocok ulang tiap ronde; kalau habis, tumpukan buang dikocok jadi dek baru (kartu di meja tidak ikut).

## Aksi yang dikembalikan

- Saat putaran: `"ambil"` atau `"berhenti"` (boleh juga `{"ambil": true}` / `{"ambil": false}`).
- Saat memegang kartu aksi (`info()["fase"] == "sasaran"` dan `info()["sasaran_dari"] == saya()`): `{"sasaran": nomor_kursi}`.
  Pilihan yang sah ada di `sasaran_sah()`. Kalau hanya ada satu sasaran sah, kartu aksi dijalankan otomatis.

## Isi `info()`

```
{ "ronde": 3, "putaran": 2, "pembagi": 1, "target": 200, "bonus7": 15,
  "fase": "putaran" | "sasaran" | "selesai",
  "sasaran_dari": 2 atau None, "jenis_aksi": "beku" | "tiga" | "nyawa" | None, "sasaran_sah": [0, 3],
  "sisa_dek": 41, "buang": 30, "sisa_angka": {"0": 1, "1": 0, ..., "12": 9},   # isi dek (bukan urutannya)
  "pemain": [ {"nama": "Budi", "angka": [3, 7, 12], "ubah": ["+4"], "nyawa": False,
               "status": "aktif" | "berhenti" | "hangus" | "tujuh", "poin_ronde": 26, "total": 88,
               "tujuh": 0, "hangus": 1, "kembar": None}, ... ],
  "peluang": [0.18, ...] atau None (kalau opsi peluang mati),
  "riwayat": [ {"ronde": 1, "poin": [12, 0, ...], "total": [...]} ] }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `fase()` | "putaran" (pilih ambil/berhenti) atau "sasaran" (pilih sasaran kartu aksi). |
| `peluang_hangus(p)` | Peluang (0–1) kartu berikutnya membuat pemain p hangus, dari isi dek yang belum terlihat. Tanpa argumen = dirimu. |
| `poin_ronde(p)` | Poin ronde ini milik pemain p (tanpa argumen = dirimu). |
| `total(p)` | Total poin pemain p (tanpa argumen = dirimu). |
| `aktif()` | Daftar nomor kursi yang masih aktif di ronde ini. |
| `sasaran_sah()` | Nomor kursi yang boleh jadi sasaran kartu aksi yang sedang kamu pegang. |
| `jenis_aksi()` | Kartu aksi yang sedang kamu pegang: "beku", "tiga", "nyawa", atau None. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Aturan | Target poin (`target`) | 200 | Game selesai di akhir ronde ketika ada pemain yang totalnya mencapai target. |
| Aturan | Bonus 7 angka berbeda (`bonus7`) | 15 |  |
| Aturan | Kartu pengubah (+2 … +10, ×2) (`pengubah`) | True |  |
| Aturan | Kartu aksi (Beku, Ambil Tiga, Nyawa Kedua) (`aksi`) | True |  |
| Informasi (kabut) | Tampilkan peluang hangus (`peluang`) | False | Tiap pemain melihat persen peluang kartu berikutnya membuatnya hangus (dihitung dari kartu yang belum terlihat). |

**Preset:** *Polos* (pengubah=False, aksi=False); *Cepat* (target=100); *Belajar* (peluang=True)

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

### Hati-hati

Berhenti begitu poin ronde ≥ 20 atau peluang hangus ≥ 20%.

```python

def pilih_sasaran():
    sah = sasaran_sah()
    lain = [i for i in sah if i != saya()]
    if not lain:
        return {"sasaran": sah[0]}
    j = jenis_aksi()
    if j == "beku":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) < poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    if j == "tiga":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) > poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    return {"sasaran": lain[0]}

def aksi():
    if fase() == "sasaran":
        return pilih_sasaran()
    if poin_ronde() >= 20 or peluang_hangus() >= 0.2:
        return "berhenti"
    return "ambil"
```

### Nekat

Terus mengambil sampai poin ronde ≥ 35 atau peluang hangus ≥ 35%.

```python

def pilih_sasaran():
    sah = sasaran_sah()
    lain = [i for i in sah if i != saya()]
    if not lain:
        return {"sasaran": sah[0]}
    j = jenis_aksi()
    if j == "beku":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) < poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    if j == "tiga":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) > poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    return {"sasaran": lain[0]}

def aksi():
    if fase() == "sasaran":
        return pilih_sasaran()
    if poin_ronde() >= 35 or peluang_hangus() >= 0.35:
        return "berhenti"
    return "ambil"
```

### Pengejar

Hati-hati saat memimpin, makin nekat kalau tertinggal ≥ 50 poin dari pemimpin.

```python

def pilih_sasaran():
    sah = sasaran_sah()
    lain = [i for i in sah if i != saya()]
    if not lain:
        return {"sasaran": sah[0]}
    j = jenis_aksi()
    if j == "beku":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) < poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    if j == "tiga":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) > poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    return {"sasaran": lain[0]}

def aksi():
    if fase() == "sasaran":
        return pilih_sasaran()
    pemimpin = 0
    for i in range(jumlah_pemain()):
        if i != saya() and total(i) > pemimpin:
            pemimpin = total(i)
    tertinggal = pemimpin - total()
    batas_poin, batas_peluang = 22, 0.22
    if tertinggal >= 50:
        batas_poin, batas_peluang = 40, 0.4
    if total() + poin_ronde() >= info()["target"]:
        return "berhenti"
    if poin_ronde() >= batas_poin or peluang_hangus() >= batas_peluang:
        return "berhenti"
    return "ambil"
```


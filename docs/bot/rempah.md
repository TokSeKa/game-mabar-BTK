# Panduan Bot: Pulau Rempah

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Bangun desa & kota di pulau heksagon, kumpulkan kayu, bata, rempah, padi, dan bijih, lalu tukar-menukar dengan pemain lain. Yang pertama mencapai 10 poin menang.**

Pemain: 2–4. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** pertama mencapai **10 poin**. Desa 1 poin, kota 2, jalan terpanjang (5+) 2, pasukan terbesar (3+ ksatria) 2,
kartu poin 1.

**Awal:** tiap pemain memasang 2 desa + 2 jalan (urutan maju lalu mundur). Desa kedua langsung memberi bahan dari heksagon
di sekitarnya. Desa tidak boleh bersebelahan dengan desa lain.

**Giliranmu:** lempar 2 dadu; tiap heksagon bernomor itu memberi bahan ke desa (1) dan kota (2) di sudutnya. Lalu boleh:
- **Bangun:** jalan 🌲🧱 · desa 🌲🧱🌿🌾 · kota 🌾🌾⛰️⛰️⛰️ · kartu 🌿🌾⛰️.
- **Tukar dengan bank** 4:1 (pelabuhan 3:1 atau 2:1 kalau desamu di pelabuhan).
- **Tawarkan tukar ke pemain lain** (negosiasi di Discord, lalu tawaran diterima/ditolak di sini).
- **Mainkan 1 kartu**: Ksatria (pindah perampok & curi), Bangun 2 jalan, Panen raya (ambil 2 bahan), Monopoli.

**Angka 7:** pemain dengan lebih dari 7 kartu otomatis membuang separuhnya (yang paling banyak); pelempar memindahkan
**perampok** (heksagonnya berhenti berproduksi) dan mencuri 1 kartu dari pemilik bangunan di sana.

## Aksi yang dikembalikan

Lihat tombol di layar. Contoh: `{"desa": 12}`, `{"jalan": 30}`, `"lempar"`, `{"bangun": "kota", "di": 12}`,
`{"bank": {"beri": "kayu", "minta": "bijih"}}`, `{"tawar": {"beri": {"kayu": 1}, "minta": {"padi": 1}}}`, `"selesai"`.

## Isi `info()`

```
{ "fase": "setup_desa" | "setup_jalan" | "awal" | "utama" | "perampok" | "tawaran", "giliran": "Ani", "dadu": [3, 4],
  "bahan": {"kayu": 2, "bata": 1, "rempah": 0, "padi": 3, "bijih": 1}, "poin_saya": 4, "target": 10,
  "sah": {"jalan": [12, 30], "desa": [7], "kota": [3]},       # tempat yang boleh dibangun (saat giliranmu)
  "kartu_saya": [{"k": "ksatria", "baru": false}, ...], "rasio": {"kayu": 4, ...},
  "heks": [{"bahan": "kayu", "angka": 8}, ...], "perampok": 9, "tawaran": {"oleh": "Budi", "beri": {...}, "minta": {...}} }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `nilai_simpul(v)` | Nilai produksi titik v: jumlah peluang angka heksagon di sekitarnya (6/8 = 5 ... 2/12 = 1) + 1 per jenis bahan berbeda. |
| `langkah_saran(gaya)` | Aksi lengkap yang disarankan untuk fase sekarang. gaya: "seimbang", "kota" (kejar kota & kartu: padi/bijih), "jelajah" (kejar desa & jalan terpanjang: kayu/bata). Termasuk tukar bank kalau satu tukaran cukup untuk membangun. |
| `kurang(bangunan)` | Bahan yang masih kurang untuk "jalan", "desa", "kota", atau "kartu": dict {bahan: jumlah}. |
| `desa_terbaik()` | Titik desa sah dengan nilai produksi tertinggi, atau None. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Poin untuk menang (`target`) | 10 |  |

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

### Pembangun

Kota, desa di titik paling subur, jalan seperlunya, lalu kartu pembangunan. Tukar ke bank kalau sekali tukar cukup.

```python
GAYA = "seimbang"

def aksi():
    if info()["fase"] == "tawaran":
        t = info()["tawaran"]
        for b, j in t["minta"].items():
            if info()["bahan"][b] < j:
                return "tolak"
        return langkah_saran(GAYA)
    return langkah_saran(GAYA)
```

### Kota Dulu

Mengincar padi & bijih: kota dan kartu pembangunan (ksatria) diutamakan.

```python
GAYA = "kota"

def aksi():
    if info()["fase"] == "tawaran":
        t = info()["tawaran"]
        for b, j in t["minta"].items():
            if info()["bahan"][b] < j:
                return "tolak"
        return langkah_saran(GAYA)
    return langkah_saran(GAYA)
```

### Penjelajah

Mengincar kayu & bata: desa dan jalan panjang diutamakan.

```python
GAYA = "jelajah"

def aksi():
    if info()["fase"] == "tawaran":
        t = info()["tawaran"]
        for b, j in t["minta"].items():
            if info()["bahan"][b] < j:
                return "tolak"
        return langkah_saran(GAYA)
    return langkah_saran(GAYA)
```


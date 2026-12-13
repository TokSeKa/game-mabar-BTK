# Panduan Bot: Ubin Keraton

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Susun ubin motif batik di dinding istana: ambil dari pabrik, isi baris pola, hindari lantai. Gaya Azul, 2–4 orang.**

Pemain: 2–4. Fungsi wajib: `def aksi():`.

## Aturan

- 100 ubin dengan 5 motif batik (**Kawung, Parang, Truntum, Mega Mendung, Sidomukti**), 20 tiap motif. Tiap ronde pabrik
  (2 pemain 5, 3 pemain 7, 4 pemain 9) diisi 4 ubin acak dari kantong.
- Giliranmu: ambil **semua ubin satu motif** dari satu pabrik (sisanya pindah ke **tengah**) atau dari tengah. Yang pertama
  mengambil dari tengah juga mendapat **token pembuka** (−1 di lantai, tapi membuka ronde berikutnya).
- Taruh ubin itu di salah satu dari 5 **baris pola** (baris ke-*n* muat *n* ubin). Satu baris hanya boleh satu motif, dan motif
  itu belum boleh ada di baris dinding yang sama. Kelebihan ubin jatuh ke **lantai**. Boleh juga langsung ke lantai.
- **Akhir ronde** (pabrik & tengah kosong): tiap baris pola yang penuh memasang 1 ubin ke dinding (posisinya tetap: motif
  bergeser satu kolom tiap baris). Poin = panjang sambungan mendatar + menurun (1 kalau berdiri sendiri). Lantai: −1, −1, −2,
  −2, −2, −3, −3 (skor tidak bisa di bawah 0).
- Game berakhir setelah ronde di mana ada yang **melengkapi satu baris dinding**. Bonus: baris lengkap +2, kolom lengkap +7,
  satu motif lengkap (5 ubin) +10. Seri: lebih banyak baris dinding lengkap.

## Aksi yang dikembalikan

`{"dari": 0..jumlah_pabrik-1 atau "tengah", "warna": 0..4, "ke": 0..4 atau "lantai"}`.
Semua langkah sah ada di `langkah_sah()` (dengan perkiraan poin dan ubin yang jatuh ke lantai).

## Isi `info()`

```
{ "ronde": 2, "giliran": 0, "pabrik": [[0, 0, 3, 4], [], ...], "tengah": [1, 1, 2], "token_di_tengah": true,
  "kantong": 52, "kotak": 8,
  "papan": [ {"pola": [[warna atau None, jumlah] ×5], "dinding": [[bool ×5] ×5], "lantai": [2, "token"], "skor": 14}, ... ],
  "motif": ["kawung", "parang", "truntum", "mega", "sidomukti"] }
```
Warna dinding di baris r, kolom c = (c − r) mod 5.

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `langkah_sah()` | Semua langkah sah: [{"aksi": {...}, "ambil": 3, "ke_lantai": 1, "penuh": True, "poin": 2, "kolom": 4}, ...]. "poin" = perkiraan poin pasang kalau baris itu penuh di akhir ronde. |
| `papan(p)` | Papan pemain p (tanpa argumen = papanmu): pola, dinding, lantai, skor. |
| `isi_kolom(c)` | Jumlah ubin di kolom c dinding milikmu. |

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

### Rapi

Sesedikit mungkin ubin jatuh ke lantai, utamakan baris yang jadi penuh dan poin besar.

```python

def aksi():
    terbaik = None
    for l in langkah_sah():
        kunci = (l["ke_lantai"], 0 if l["penuh"] else 1, -l["poin"], -l["ambil"])
        if terbaik is None or kunci < terbaik[0]:
            terbaik = (kunci, l)
    return terbaik[1]["aksi"]
```

### Rakus

Ambil ubin sebanyak mungkin, baru pikirkan lantai.

```python

def aksi():
    terbaik = None
    for l in langkah_sah():
        kunci = (-l["ambil"] + l["ke_lantai"], l["ke_lantai"])
        if terbaik is None or kunci < terbaik[0]:
            terbaik = (kunci, l)
    return terbaik[1]["aksi"]
```

### Kolom

Kejar bonus kolom: pilih baris yang mengisi kolom dinding yang sudah paling ramai.

```python

def aksi():
    terbaik = None
    for l in langkah_sah():
        ramai = isi_kolom(l["kolom"]) if l["kolom"] is not None else -1
        kunci = (l["ke_lantai"] > 1, -ramai, l["ke_lantai"], -l["ambil"])
        if terbaik is None or kunci < terbaik[0]:
            terbaik = (kunci, l)
    return terbaik[1]["aksi"]
```


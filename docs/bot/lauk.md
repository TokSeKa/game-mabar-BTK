# Panduan Bot: Rebutan Lauk

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Draft kartu makanan: ambil satu, oper sisanya. Kumpulkan set sate & tempe, sambal buat lauk ×3, rebut mayoritas kerupuk, dan ambil kartu yang dibutuhkan lawan!**

Pemain: 2–8. Fungsi wajib: `def aksi():`.

## Aturan

**Tiap giliran** semua pemain diam-diam mengambil **1 kartu** dari tangannya, lalu tangan dioper ke tetangga (ronde
ganjil ke kanan, genap ke kiri). Ronde selesai saat tangan habis; game 3 ronde.

**Nilai kartu**
- 🍗 Ayam 3 · 🐟 Ikan 2 · 🍳 Telur 1. 🌶️ **Sambal**: lauk berikutnya yang kamu ambil bernilai ×3.
- 🟫 **Tempe**: tiap 2 = 5 poin. 🍢 **Sate**: tiap 3 = 10 poin. 🥟 **Bakwan**: 1/2/3/4/5+ kartu = 1/3/6/10/15.
- 🍘 **Kerupuk** (×1–×3): tiap ronde, jumlah ikon terbanyak +6, terbanyak kedua +3 (seri dibagi).
- 🍧 **Es campur** disimpan sampai akhir game: terbanyak +6, paling sedikit −6 (seri dibagi; tanpa minus kalau 2 pemain).

## Aksi yang dikembalikan

`{"ambil": nomor_kartu_di_tangan}`

## Isi `info()`

```
{ "ronde": 1, "ronde_total": 3, "arah": 1,
  "tangan_saya": ["sate", "tempe", "kerupuk2", ...],          # kartumu sekarang (nomor = urutan di daftar ini)
  "meja": {"Ani": ["sate", "sambal"], "Budi": [...]},         # kartu yang sudah diambil ronde ini
  "es": {"Ani": 1, ...}, "skor": {"Ani": 12, ...},
  "tangan_datang": {"dari": "Budi", "kartu": [...]}           # hanya kalau pengaturan "lihat tangan" menyala }
```
Jenis kartu: ayam, ikan, telur, sambal, tempe, sate, bakwan, kerupuk1, kerupuk2, kerupuk3, es.

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `tambah_langsung(i)` | Kenaikan poin mejamu ronde ini kalau kamu mengambil kartu nomor i (set yang langsung jadi, lauk ×3, bakwan). Kerupuk & es = 0. |
| `potensi(i)` | Perkiraan nilai kartu nomor i: set yang hampir jadi, sambal yang masih bisa dipakai, ikon kerupuk, es campur. |
| `jumlah_di_meja(jenis)` | Banyaknya kartu jenis itu di mejamu ronde ini. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Jumlah ronde (`ronde`) | 3 |  |
| Informasi (kabut) | Lihat isi tangan yang akan datang (`lihat_tangan`) | False | Kartu di tangan pemain sebelahmu (yang akan dioper kepadamu) ikut terlihat. |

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

### Serakah

Ambil kartu yang langsung menambah poin paling banyak; kalau seri, yang potensinya terbesar.

```python

def aksi():
    tangan = info()["tangan_saya"]
    terbaik, nilai = 0, -1
    for i in range(len(tangan)):
        n = tambah_langsung(i) * 10 + potensi(i)
        if n > nilai:
            terbaik, nilai = i, n
    return {"ambil": terbaik}
```

### Perencana

Ambil kartu dengan potensi terbesar (set yang hampir jadi, sambal di awal ronde, kerupuk).

```python

def aksi():
    tangan = info()["tangan_saya"]
    terbaik, nilai = 0, -1
    for i in range(len(tangan)):
        n = potensi(i)
        if n > nilai:
            terbaik, nilai = i, n
    return {"ambil": terbaik}
```

### Kolektor Set

Utamakan sate, tempe, dan bakwan; selain itu ikut potensi.

```python

def aksi():
    tangan = info()["tangan_saya"]
    terbaik, nilai = 0, -1
    for i in range(len(tangan)):
        n = potensi(i) + (3 if tangan[i] in ["sate", "tempe", "bakwan"] else 0)
        if n > nilai:
            terbaik, nilai = i, n
    return {"ambil": terbaik}
```


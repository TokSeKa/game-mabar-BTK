# Panduan Bot: Blok Wilayah

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Pasang 21 keping poliomino di papan. Keping barumu harus menyentuh kepingmu sendiri hanya di sudut. Rebut ruang dan tutup jalan lawan!**

Pemain: 2–4. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** pasang kotak sebanyak-banyaknya.

- Tiap pemain punya **21 keping** (1–5 kotak, total 89 kotak). Giliran bergantian memasang satu keping (boleh diputar & dibalik).
- Keping pertama harus menutupi **titik awal**-mu (sudut papan; 2 pemain: titik bertanda di papan 14×14).
- Keping berikutnya harus menyentuh kepingmu sendiri **di sudut**, dan **tidak boleh bersisian** dengan kepingmu sendiri.
  Bersisian dengan keping lawan boleh.
- Tidak bisa memasang lagi? Tekan **Selesai**: kamu berhenti sampai game usai.
- **Skor:** jumlah kotak terpasang. Bonus +15 kalau semua keping terpasang, +5 lagi kalau keping terakhirmu yang 1 kotak.

## Aksi yang dikembalikan

`{"keping": "L5", "sel": [[baris, kolom], ...]}` (posisi kotak keping di papan) atau `"selesai"`.

## Isi `info()`

```
{ "N": 20, "papan": [[None, 0, ...], ...],      # nomor kursi pemilik tiap kotak, None = kosong
  "giliran": "Ani", "sisa": {"Ani": ["I1", "I2", "L5", ...], ...}, "awal": [[0, 0], [0, 19], ...],
  "skor": {"Ani": 12, ...}, "berhenti": {"Ani": false, ...}, "keping": {"L5": [[0, 0], [1, 0], ...], ...} }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `calon_langkah()` | Sampai 80 langkah sah pilihan: [{"aksi": {...}, "ukuran": 5, "sudut_baru": 3, "tutup_lawan": 1, "jarak_tengah": 6.5}, ...]. "sudut_baru" = kotak sudut baru yang bisa kamu pakai nanti, "tutup_lawan" = kotak sudut lawan yang tertutup. Kosong = tidak bisa main lagi. |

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

### Besar Dulu

Pasang keping terbesar dulu; kalau sama, yang membuka sudut baru paling banyak.

```python

def aksi():
    terbaik, nilai = None, -999
    for c in calon_langkah():
        n = c["ukuran"] * 10 + c["sudut_baru"]
        if n > nilai:
            terbaik, nilai = c, n
    return terbaik["aksi"] if terbaik else "selesai"
```

### Penghadang

Utamakan menutup sudut lawan, tetap memilih keping besar.

```python

def aksi():
    terbaik, nilai = None, -999
    for c in calon_langkah():
        n = c["tutup_lawan"] * 4 + c["ukuran"] * 2 + c["sudut_baru"]
        if n > nilai:
            terbaik, nilai = c, n
    return terbaik["aksi"] if terbaik else "selesai"
```

### Ekspansi

Kejar sudut baru sebanyak mungkin dan bergerak ke tengah papan.

```python

def aksi():
    terbaik, nilai = None, -999
    for c in calon_langkah():
        n = c["sudut_baru"] * 3 + c["ukuran"] * 2 - c["jarak_tengah"]
        if n > nilai:
            terbaik, nilai = c, n
    return terbaik["aksi"] if terbaik else "selesai"
```


# Panduan Bot: Adu Pagar

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Balapan ke sisi seberang papan 9×9. Tiap giliran: melangkah, atau pasang pagar untuk memutar jalan lawan. Pagar tidak boleh menutup jalan siapa pun sepenuhnya.**

Pemain: 2–4. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** jadi yang pertama membawa bidak ke sisi seberang papan.

Tiap giliran pilih satu:
- **Melangkah** 1 kotak (atas/bawah/kiri/kanan) asal tidak terhalang pagar. Kalau bidak lawan menghalangi, **lompati**;
  kalau di belakangnya ada pagar atau tepi papan, boleh melangkah serong ke samping bidak itu.
- **Memasang pagar** sepanjang 2 kotak (mendatar atau tegak). Pagar tidak boleh bertumpuk atau bersilangan, dan **setiap
  pemain harus tetap punya jalan** ke tujuannya.

## Aksi yang dikembalikan

`{"jalan": [baris, kolom]}` atau `{"pagar": [baris, kolom, "h" | "v"]}` (titik kiri-atas pagar, 0–7).

## Isi `info()`

```
{ "N": 9, "giliran": "Ani", "pos": {"Ani": [8, 4], "Budi": [0, 4]}, "tujuan": {"Ani": "atas", "Budi": "bawah"},
  "sisa": {"Ani": 10, "Budi": 9},                 # pagar yang masih bisa dipasang
  "pagar": [[3, 4, "h"], ...], "jarak": {"Ani": 8, "Budi": 7},   # langkah terpendek ke tujuan
  "langkah_sah": [[7, 4], [8, 3], [8, 5]] }        # hanya saat giliranmu
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `langkah_terbaik()` | Aksi melangkah yang paling memperpendek jalanmu: {"jalan": [b, k]}. |
| `pagar_terbaik()` | Pagar yang paling memperlambat lawan terdekat ke tujuan: {"aksi": {"pagar": [...]}, "tambah_lawan": 3, "tambah_saya": 0}, atau None kalau pagarmu habis / tidak ada yang berguna. |
| `jarak_saya()` | Langkah terpendekmu ke tujuan. |
| `jarak_lawan()` | Langkah terpendek lawan yang paling dekat ke tujuannya. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Pagar tiap pemain (`tembok`) | 0 | 0 = otomatis: 10 (2 pemain), 7 (3 pemain), 5 (4 pemain). |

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

### Pelari

Tidak pernah memasang pagar: selalu melangkah lewat jalan terpendek.

```python

def aksi():
    return langkah_terbaik()
```

### Penghadang

Kalau lawan lebih dekat ke tujuan, pasang pagar yang paling memutar jalannya.

```python

def aksi():
    pg = pagar_terbaik()
    if pg is not None and jarak_lawan() <= jarak_saya() and pg["tambah_lawan"] >= 1:
        return pg["aksi"]
    return langkah_terbaik()
```

### Seimbang

Pasang pagar hanya kalau untungnya jelas (lawan +2 langkah lebih banyak dari kita) atau lawan hampir sampai.

```python

def aksi():
    pg = pagar_terbaik()
    if pg is not None:
        untung = pg["tambah_lawan"] - pg["tambah_saya"]
        if untung >= 2 or (jarak_lawan() <= 2 and untung >= 1):
            return pg["aksi"]
    return langkah_terbaik()
```


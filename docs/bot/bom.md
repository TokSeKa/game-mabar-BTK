# Panduan Bot: Jinakkan Bom

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Kerja sama memotong kabel tanpa melihat rak teman. Salah tebak = detonator maju, kabel merah = meledak. Gaya Bomb Busters, 2–5 orang.**

Pemain: 2–5. Fungsi wajib: `def aksi():`.

## Aturan

- **Kerja sama**: semua pemain menang atau kalah bersama. Hasilnya tidak masuk liga.
- **Kabel**: biru bernilai **1–12** (masing-masing 4), ditambah kabel **kuning** (nilai x,1) dan **merah** (nilai x,5) sesuai tingkat.
  Semua kabel dibagi rata; rak tiap pemain **urut naik** dan hanya terlihat oleh pemiliknya.
- **Awal**: tiap pemain memasang **1 token info** di salah satu kabel birunya sendiri (nilainya terlihat semua orang).
- **Giliranmu** (urut kursi), pilih satu:
  - **Potong Berdua**: tunjuk kabel teman dan sebut nilai yang **kamu punya**. Kabel kuning disebut "kuning".
  - **Potong Sendiri**: kalau semua sisa kabel bernilai itu ada di rakmu.
  - **Buka Merah**: hanya kalau sisa kabelmu tinggal kabel merah.
- **Benar** → kabel teman dan kabelmu terpotong, nilainya terbuka. **Salah** → **detonator +1** dan nilai asli kabel teman itu
  terbuka sebagai token info. Menunjuk **kabel merah** → bom **langsung meledak**.
- **Menang**: semua kabel biru dan kuning terpotong. **Kalah**: detonator penuh atau kabel merah terpotong.
- Aturan kehormatan: **jangan menyebut nilai kabelmu sendiri** di Discord. Petunjuk hanya dari token info dan tebakan.

## Aksi yang dikembalikan

- Awal (`fase == "info"`, semua serentak): `{"info": idx}` = token info di kabel birumu nomor idx.
- Giliranmu: `{"potong": [kursi_teman, idx], "nilai": 7}` (atau `"nilai": "kuning"`), `{"sendiri": 7}`, atau `{"merah": true}`.

## Isi `info()`

```
{ "fase": "info" | "main" | "selesai", "giliran": 1, "detonator": 2, "batas": 6,
  "rak": [[{"i": 0, "warna": "biru", "nilai": 3 (hanya rakmu / kabel putus), "putus": false, "info": null | 5}, ...], ...],
  "punya": [3, 5, 7, "kuning"],          # nilai kabelmu yang belum putus
  "bisa_sendiri": [7], "hanya_merah": false, "sisa": {"1": 4, ..., "kuning": 2} }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `saran()` | Aksi yang disarankan (sama dengan aksi otomatis saat waktu habis). |
| `batas_kabel(kursi, i)` | [bawah, atas]: kisaran nilai kabel teman nomor i, dari kabel putus / token info terdekat di kiri dan kanannya. |
| `calon_potong()` | Semua tebakan yang masuk akal: [{"aksi": {...}, "nilai": 5, "bawah": 3.0, "atas": 8.0, "lebar": 5.0, "perkiraan": 4.7, "info_cocok": False}, ...] (nilaimu di dalam kisaran kabel teman; "perkiraan" = tebakan nilai dari letak kabel di antara kabel yang sudah diketahui). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Tingkat (`tingkat`) | normal |  |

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

### Perkiraan

Perkirakan nilai tiap kabel teman dari letaknya di antara kabel yang sudah diketahui, lalu sebut nilaimu yang paling dekat.

```python

def aksi():
    if info()["fase"] == "info" or info()["bisa_sendiri"] or info()["hanya_merah"]:
        return saran()
    terbaik, nilai = None, None
    for c in calon_potong():
        if c["info_cocok"]:
            return c["aksi"]
        kunci = (abs(c["nilai"] - c["perkiraan"]), c["lebar"])
        if nilai is None or kunci < nilai:
            terbaik, nilai = c, kunci
    return terbaik["aksi"] if terbaik else saran()
```

### Ikut Saran

Selalu memakai aksi yang disarankan: potong sendiri, buka merah, token info, lalu kisaran tersempit.

```python

def aksi():
    return saran()
```

### Dari Pinggir

Utamakan kabel paling kiri/kanan rak teman (nilainya cenderung kecil/besar), pakai nilai terkecil/terbesar milikmu.

```python

def aksi():
    if info()["fase"] == "info" or info()["bisa_sendiri"] or info()["hanya_merah"]:
        return saran()
    calon = calon_potong()
    for c in calon:
        if c["info_cocok"]:
            return c["aksi"]
    terbaik, nilai = None, None
    for c in calon:
        kunci = (min(c["nilai"] - c["bawah"], c["atas"] - c["nilai"]), c["lebar"])
        if nilai is None or kunci < nilai:
            terbaik, nilai = c, kunci
    return terbaik["aksi"] if terbaik else saran()
```


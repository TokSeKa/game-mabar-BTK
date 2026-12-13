# Panduan Bot: Diplomasi Nusantara

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Kerajaan-kerajaan Nusantara berebut pusat logistik. Semua menulis perintah serentak, tanpa dadu: menang hanya lewat dukungan, aliansi, dan pengkhianatan.**

Pemain: 2–7. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** kuasai **mayoritas pusat logistik** (⭐ 12 dari 23), atau terbanyak saat batas tahun.

**Unit:** pasukan (**P**) di darat & pantai, kapal/armada (**K**) di laut & pantai. Pasukan menyeberang antarpulau lewat
**selat** (garis titik-titik di peta); tidak ada konvoi.

**Tiap musim semua menulis perintah sekaligus** (tidak ada giliran):
- **Tahan** di tempat, **Gerak** ke wilayah tetangga, atau **Dukung** unit lain (yang bergerak atau bertahan).
- Kekuatan = 1 + dukungan yang sah. Yang terkuat masuk; kekuatan sama = semua terpental. Unit yang terusir **bubar**.
- Dukungan **putus** kalau unit pendukung diserang dari wilayah lain.
- Unit sendiri tidak bisa mengusir unit sendiri.

**Akhir Musim Timur:** pusat logistik jadi milik yang menempatinya. Jumlah unit disesuaikan dengan jumlah pusat: bangun unit
baru di pusat asal yang kosong, atau bubarkan unit.

*Negosiasi lewat Discord. Tidak ada janji yang mengikat!*

## Aksi yang dikembalikan

`{"perintah": [{"u": "SBY", "o": "gerak", "ke": "LJW"}, {"u": "TRW", "o": "dukung", "a": "DMK", "ke": "MTR"}]}`,
penyesuaian: `{"bangun": [["SBY", "F"]]}` atau `{"bubar": ["TRW"]}` (di API: A = pasukan, F = kapal).

## Isi `info()`

```
{ "fase": "perintah" | "bangun", "tahun": 2, "musim": "Musim Barat",
  "unit": {"SBY": {"p": "Ani", "t": "F", "kerajaan": "Majapahit"}, ...},   # A = pasukan, F = kapal
  "milik": {"SBY": "Ani", "BAL": None, ...},                               # pemilik pusat logistik
  "unit_saya": ["SBY", "TRW"], "bangun_di": ["SBY"], "sesuai": {"Ani": 1},  # +n boleh bangun, −n harus bubar
  "prov": {"SBY": {"nama": "Surabaya", "jenis": "pantai", "pusat": true}, ...} }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `tujuan(prov)` | Wilayah yang bisa dicapai unit di `prov` dalam satu gerak. |
| `jarak_pusat(prov, sasaran)` | Langkah terdekat unit di `prov` ke pusat logistik: sasaran "netral", "lawan", atau "bukan_milik" (netral + lawan). |
| `perintah_saran(gaya)` | Daftar perintah lengkap untuk semua unitmu. gaya: "ekspansi" (rebut pusat terdekat), "bertahan" (jaga pusat sendiri, rebut yang netral), "serang" (kejar pusat pemain terkuat). Unit yang bergerak ke sasaran yang sama saling mendukung. |
| `bangun_saran()` | Aksi penyesuaian yang disarankan: {"bangun": [...]} atau {"bubar": [...]}. |
| `ancaman(prov)` | Banyaknya unit lawan yang bisa masuk ke `prov` musim ini. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Batas tahun (`tahun`) | 8 | Kalau belum ada yang menguasai mayoritas pusat logistik, pusat terbanyak menang. |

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

### Ekspansi

Kirim tiap unit ke pusat logistik terdekat yang belum dimiliki (netral atau lawan).

```python

def aksi():
    if info()["fase"] == "bangun":
        return bangun_saran()
    return {"perintah": perintah_saran("ekspansi")}
```

### Bertahan

Jaga pusat sendiri yang terancam, rebut pusat netral, tidak menyerang lawan duluan.

```python

def aksi():
    if info()["fase"] == "bangun":
        return bangun_saran()
    return {"perintah": perintah_saran("bertahan")}
```

### Penyerang

Kejar pusat logistik milik pemain terkuat (selain dirinya), dengan dukungan antarunit.

```python

def aksi():
    if info()["fase"] == "bangun":
        return bangun_saran()
    if info()["tahun"] == 1 and info()["musim"] == "Musim Barat":
        return {"perintah": perintah_saran("ekspansi")}
    return {"perintah": perintah_saran("serang")}
```


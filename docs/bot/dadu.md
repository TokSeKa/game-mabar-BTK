# Panduan Bot: Dadu Bohong

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Semua menyembunyikan dadu. Tawar berani ("ada tujuh dadu angka 5 di meja!") atau tuduh lawan bohong. Kalah tuduhan = kehilangan dadu. Yang terakhir masih punya dadu menang.**

Pemain: 2–8. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** jadi pemain terakhir yang masih punya dadu.

1. Tiap ronde semua dadu dikocok. Kamu hanya melihat dadumu sendiri.
2. Bergiliran menawar: **"ada minimal N dadu angka F di meja"** (semua dadu semua pemain). Tawaran berikutnya harus lebih
   tinggi: jumlah lebih banyak, atau jumlah sama dengan angka lebih besar.
3. Daripada menaikkan, kamu boleh menuduh **BOHONG!** Semua dadu dibuka: kalau jumlahnya kurang dari tawaran, penawar
   kehilangan 1 dadu; kalau cukup, penuduh yang kehilangan 1 dadu.
4. **Joker** (bawaan): angka 1 ikut dihitung sebagai angka apa pun.
5. **TEPAT** (bawaan): tebak jumlahnya pas. Benar = dadumu bertambah 1, salah = berkurang 1.
6. Yang kalah memulai ronde berikutnya. Dadu habis = keluar.

## Aksi yang dikembalikan

`{"tawar": [jumlah, angka]}`, `"bohong"`, atau `"tepat"`.

## Isi `info()`

```
{ "ronde": 2, "giliran": "Ani", "total": 18,                 # total dadu di meja
  "dadu_saya": [1, 3, 3, 5, 6], "jumlah_saya": 5,
  "tawaran": [{"pemain": "Budi", "jumlah": 4, "angka": 3}, ...],   # terakhir = tawaran yang berlaku
  "joker": true, "tepat": true, "jumlah": {"Ani": 5, "Budi": 4, ...}, "hidup": ["Ani", "Budi", ...] }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `peluang(jumlah, angka)` | Peluang (0–1) minimal `jumlah` dadu angka `angka` ada di meja, dihitung dari dadumu + dadu tersembunyi (joker ikut). |
| `peluang_tepat(jumlah, angka)` | Peluang jumlahnya pas `jumlah`. |
| `harapan(angka)` | Perkiraan banyaknya dadu angka itu di meja (dadumu + rata-rata dadu tersembunyi). |
| `punya(angka)` | Banyaknya dadumu yang terhitung untuk angka itu (joker ikut). |
| `naik_minimal(angka)` | Jumlah terkecil yang sah untuk menawar angka itu sekarang, atau None kalau tidak mungkin. |
| `tawaran_terakhir()` | [jumlah, angka] tawaran yang berlaku, atau None. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Dadu tiap pemain (`dadu`) | 5 |  |
| Aturan | Angka 1 = joker (`joker`) | True | Dadu angka 1 ikut dihitung sebagai angka apa pun yang ditawar. Menawar angka 1 cukup setengah jumlahnya (dibulatkan ke atas); kembali dari angka 1 harus 2× + 1. Tawaran pembuka tidak boleh angka 1. |
| Aturan | Boleh menebak TEPAT (`tepat`) | True | Selain menuduh bohong, boleh bilang tawaran terakhir TEPAT. Benar: dadumu bertambah 1 (maks. jumlah awal). Salah: dadumu berkurang 1. |
| Informasi (kabut) | Tampilkan jumlah dadu tiap pemain (`lihat_jumlah`) | True |  |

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

### Hitung Peluang

Tuduh bohong kalau tawaran terakhir peluangnya < 40%; kalau tidak, naikkan dengan tawaran paling mungkin benar.

```python

def tawaran_terbaik(ambang):
    terbaik, nilai = None, -1
    for f in [2, 3, 4, 5, 6, 1]:
        q = naik_minimal(f)
        if q is None:
            continue
        pel = peluang(q, f)
        if pel >= ambang and pel > nilai:
            terbaik, nilai = [q, f], pel
    return terbaik

def aksi():
    t = tawaran_terakhir()
    if t is not None:
        if info()["tepat"] and peluang_tepat(t[0], t[1]) > 0.45:
            return "tepat"
        if peluang(t[0], t[1]) < 0.4:
            return "bohong"
    pilih = tawaran_terbaik(0.5)
    if pilih is None:
        return "bohong" if t is not None else {"tawar": [1, 2]}
    return {"tawar": pilih}
```

### Jujur

Menawar angka yang paling banyak ia pegang, sebanyak perkiraan wajar. Menuduh kalau tawaran melebihi perkiraan.

```python

def aksi():
    t = tawaran_terakhir()
    if t is not None and t[0] > harapan(t[1]) + 0.5:
        return "bohong"
    terbaik = 2
    for f in [3, 4, 5, 6]:
        if punya(f) > punya(terbaik):
            terbaik = f
    q = naik_minimal(terbaik)
    if q is None or q > harapan(terbaik) + 1:
        return "bohong" if t is not None else {"tawar": [1, terbaik]}
    return {"tawar": [q, terbaik]}
```

### Penggertak

Berani menaikkan tawaran walau peluangnya tipis; hanya menuduh kalau peluang tawaran < 25%.

```python

def tawaran_terbaik(ambang):
    terbaik, nilai = None, -1
    for f in [2, 3, 4, 5, 6, 1]:
        q = naik_minimal(f)
        if q is None:
            continue
        pel = peluang(q, f)
        if pel >= ambang and pel > nilai:
            terbaik, nilai = [q, f], pel
    return terbaik

def aksi():
    t = tawaran_terakhir()
    if t is not None and peluang(t[0], t[1]) < 0.25:
        return "bohong"
    pilih = tawaran_terbaik(0.3)
    if pilih is None:
        return "bohong" if t is not None else {"tawar": [1, 2]}
    return {"tawar": pilih}
```


# Panduan Bot: Congklak

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Permainan biji tradisional: sebar biji, main terus, tembak lubang lawan, kumpulkan biji terbanyak di lumbung. 2 orang.**

Pemain: 2–2. Fungsi wajib: `def aksi():`.

## Aturan

- Papan: **7 lubang kecil** untukmu (baris bawah layarmu) dan 7 untuk lawan, plus **lumbung** masing-masing di ujung. Tiap lubang
  kecil berisi **7 biji** (98 biji).
- Giliranmu: ambil semua biji dari satu lubang kecilmu yang berisi, lalu sebar satu per satu ke arah lumbungmu (berlawanan arah
  jarum jam di layar): lubangmu → **lumbungmu** → lubang lawan (baris atas, dari kanan ke kiri) → kembali ke lubangmu.
  **Lumbung lawan dilewati.**
- Biji terakhir jatuh di:
  - **lumbungmu** → giliran lagi;
  - **lubang berisi** (punya siapa pun) → ambil semua biji di situ dan lanjut menyebar (**main terus**);
  - **lubang kosong milikmu** → **tembak**: biji itu dan semua biji di lubang seberang masuk lumbungmu (kalau lubang seberang
    kosong, giliran selesai dan bijinya tetap di situ);
  - **lubang kosong milik lawan** → giliran selesai.
- Ronde selesai kalau pemain yang mendapat giliran tidak punya biji di sisinya; sisa biji lawan masuk lumbung lawan. Bawaan
  1 ronde (bisa 2–3, pemain pertama bergantian). Biji terbanyak menang; seri = peringkat sama.

## Aksi yang dikembalikan

`{"lubang": 0..6}`: nomor lubang kecil milikmu dari kiri ke kanan (urutan sebar). Pilihan sah ada di `langkah_sah()`.

## Isi `info()`

```
{ "papan": [7, 7, 7, 7, 7, 7, 7, 0, 7, 7, 7, 7, 7, 7, 7, 0],   # 0..6 P0, 7 lumbung P0, 8..14 P1, 15 lumbung P1
  "giliran": 0, "lumbung": [0, 0], "ronde": 1, "ronde_maks": 1, "total": [0, 0], "terakhir": {...} }
```
Lubang P1 nomor k ada di indeks 8 + k; seberang indeks i adalah 14 − i.

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `langkah_sah()` | Nomor lubang kecil milikmu (0–6) yang berisi. |
| `simulasi(k)` | Hasil kalau kamu main dari lubang k, tanpa menjalankannya: {"papan": [...16...], "giliran_lagi": bool, "dapat": biji_masuk_lumbungmu}. |
| `simulasi_papan(papan, kursi, k)` | Seperti simulasi, tapi dari papan mana pun dan untuk kursi mana pun (dipakai untuk minimax). |
| `langkah_dari(papan, kursi)` | Lubang yang bisa dimainkan kursi itu di papan tersebut. |
| `isi(k, p)` | Isi lubang kecil k milik pemain p (tanpa p = milikmu). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Jumlah ronde (`ronde`) | 1 | Pemain pertama bergantian tiap ronde; biji semua ronde dijumlah. |
| Aturan | Biji per lubang (`biji`) | 7 |  |
| Aturan | Main terus (berantai) (`berantai`) | True | Biji terakhir jatuh di lubang berisi → ambil semua dan lanjut menyebar (aturan congklak). Mati = gaya mancala. |
| Aturan | Tembak (`tembak`) | True | Biji terakhir di lubang kosong milikmu mengambil isi lubang seberang (kalau berisi). |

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

### Mudah

Rakus: pilih lubang yang langsung memberi biji terbanyak (giliran lagi dihitung bonus).

```python

def aksi():
    terbaik, nilai = None, -999
    for k in langkah_sah():
        h = simulasi(k)
        n = h["dapat"] + (3 if h["giliran_lagi"] else 0)
        if n > nilai:
            terbaik, nilai = k, n
    return {"lubang": terbaik}
```

### Sedang

Minimax kedalaman 2: memperhitungkan balasan terbaik lawan.

```python

def nilai(papan):
    saya_l = 7 if saya() == 0 else 15
    lawan_l = 15 if saya() == 0 else 7
    return papan[saya_l] - papan[lawan_l]


def cari(papan, kursi, dalam, alfa, beta):
    gerak = langkah_dari(papan, kursi)
    if dalam == 0 or not gerak:
        return nilai(papan)
    if kursi == saya():
        terbaik = -9999
        for k in gerak:
            h = simulasi_papan(papan, kursi, k)
            lanjut = kursi if h["giliran_lagi"] else 1 - kursi
            n = cari(h["papan"], lanjut, dalam - 1, alfa, beta)
            terbaik = max(terbaik, n)
            alfa = max(alfa, n)
            if alfa >= beta:
                break
        return terbaik
    terburuk = 9999
    for k in gerak:
        h = simulasi_papan(papan, kursi, k)
        lanjut = kursi if h["giliran_lagi"] else 1 - kursi
        n = cari(h["papan"], lanjut, dalam - 1, alfa, beta)
        terburuk = min(terburuk, n)
        beta = min(beta, n)
        if alfa >= beta:
            break
    return terburuk


def pilih(dalam):
    terbaik, nilai_terbaik = None, -99999
    papan = info()["papan"]
    for k in langkah_sah():
        h = simulasi(k)
        lanjut = saya() if h["giliran_lagi"] else 1 - saya()
        n = cari(h["papan"], lanjut, dalam - 1, -99999, 99999)
        if n > nilai_terbaik:
            terbaik, nilai_terbaik = k, n
    return {"lubang": terbaik}

def aksi():
    return pilih(2)
```

### Sulit

Minimax kedalaman 4 dengan pemangkasan alfa-beta.

```python

def nilai(papan):
    saya_l = 7 if saya() == 0 else 15
    lawan_l = 15 if saya() == 0 else 7
    return papan[saya_l] - papan[lawan_l]


def cari(papan, kursi, dalam, alfa, beta):
    gerak = langkah_dari(papan, kursi)
    if dalam == 0 or not gerak:
        return nilai(papan)
    if kursi == saya():
        terbaik = -9999
        for k in gerak:
            h = simulasi_papan(papan, kursi, k)
            lanjut = kursi if h["giliran_lagi"] else 1 - kursi
            n = cari(h["papan"], lanjut, dalam - 1, alfa, beta)
            terbaik = max(terbaik, n)
            alfa = max(alfa, n)
            if alfa >= beta:
                break
        return terbaik
    terburuk = 9999
    for k in gerak:
        h = simulasi_papan(papan, kursi, k)
        lanjut = kursi if h["giliran_lagi"] else 1 - kursi
        n = cari(h["papan"], lanjut, dalam - 1, alfa, beta)
        terburuk = min(terburuk, n)
        beta = min(beta, n)
        if alfa >= beta:
            break
    return terburuk


def pilih(dalam):
    terbaik, nilai_terbaik = None, -99999
    papan = info()["papan"]
    for k in langkah_sah():
        h = simulasi(k)
        lanjut = saya() if h["giliran_lagi"] else 1 - saya()
        n = cari(h["papan"], lanjut, dalam - 1, -99999, 99999)
        if n > nilai_terbaik:
            terbaik, nilai_terbaik = k, n
    return {"lubang": terbaik}

def aksi():
    return pilih(4)
```


# Panduan Bot: Catur

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Catur klasik dengan aturan lengkap, jam catur, tawaran remis, dan varian Catur960. Lawan teman atau bot.**

Pemain: 2–2. Fungsi wajib: `def aksi():`.

## Aturan

- Aturan catur standar (FIDE). Putih jalan duluan; **warna dibagi acak** (bisa diatur). Pion maju satu (dua dari baris awal),
  makan serong; **en passant** berlaku.
- **Rokade** pendek/panjang kalau raja dan benteng belum pernah bergerak, kotak di antaranya kosong, dan raja tidak sedang,
  melewati, atau berakhir di kotak yang diserang. Pion yang sampai baris terakhir **promosi** (ratu, benteng, gajah, atau kuda;
  waktu habis saat memilih = ratu).
- **Skakmat** = menang (1 poin). **Remis** (½ poin) kalau pat, 50 langkah tanpa makan/gerak pion, posisi sama muncul 3 kali,
  materi tidak cukup untuk skakmat, atau kedua pemain **sepakat remis** (tawarkan saat giliranmu; lawan menerima, menolak,
  atau menolak dengan langsung melangkah; maksimal 3 tawaran per pemain). Boleh **menyerah**. Pengaman: 300 langkah = remis.
- **Jam catur** (bawaan 10 menit): jam pemain berjalan saat gilirannya; pilihan 3+2, 5+3, 15+10 menambah detik setiap selesai
  melangkah. **Waktu habis = kalah**, kecuali lawan tinggal raja (atau raja + satu kuda/gajah) → remis. Tanpa jam: waktu per
  langkah mengikuti room; waktu habis = langkah otomatis.
- **Catur960** (opsional): bidak belakang diacak dengan gajah di warna kotak berbeda dan raja di antara kedua benteng. Rokade
  tetap berakhir dengan raja di g/c dan benteng di f/d; untuk rokade ketuk raja lalu benteng sendiri.

## Aksi yang dikembalikan

`{"langkah": "e2e4"}` gaya UCI (kotak asal + kotak tujuan, promosi tambah huruf: `"e7e8q"`). Rokade = gerak raja
dua kotak (`"e1g1"`); di Catur960 raja ke kotak bentengnya (`"b1a1"`). Semua langkah sah ada di `langkah_legal()`.
Remis: `{"remis": "tawar"}` (boleh digabung dengan langkah: `{"langkah": "e2e4", "remis": "tawar"}`), lalu lawan menjawab
`{"remis": "terima"}` atau `{"remis": "tolak"}` (melangkah biasa juga berarti menolak). `{"menyerah": true}` untuk menyerah.

## Isi `info()`

```
{ "papan": "RNBQKBNRPPPPPPPP................................pppppppprnbqkbnr",   # a1..h1, a2..h2, ..., a8..h8
  "jalan": "w" | "b", "putih": 0, "giliran": 0, "skak": false, "riwayat": ["e4", "e5", "Nf3"],
  "terakhir": "g1f3", "jam": [600.0, 594.5] | null, "tawaran": null | 0 | 1, "c960": false, "nomor960": null,
  "hasil": null | {"jenis": "skakmat" | "pat" | "waktu" | ..., "pemenang": 0 | 1 | null} }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `langkah_legal()` | Semua langkah sah sekarang, misalnya ["e2e4", "g1f3", ...]. Sama dengan langkah_sah(). |
| `evaluasi()` | Nilai posisi sekarang dari sisimu dalam centipawn (100 = satu pion): materi + bonus posisi sederhana. |
| `coba(m)` | Akibat langkah m tanpa menjalankannya: {"evaluasi": nilai posisi sesudahnya dari sisimu, "materi": selisih materi, "skak": bool, "skakmat": bool, "remis": bool, "dimakan": nilai bidak yang dimakan, "balasan_terburuk": materi setelah balasan terbaik lawan}. |
| `terbaik(kedalaman)` | Pencarian minimax alfa-beta sedalam 1–3 ply: {"langkah": "e2e4", "nilai": centipawn dari sisimu}. Saat unggul, langkah yang mengulang posisi dihindari. |
| `tawaran()` | True kalau lawan sedang menawarkan remis (jawab dengan {"remis": "terima"} atau melangkah). |
| `warna_saya()` | "w" (putih) atau "b" (hitam). |
| `bidak_di(k)` | Isi kotak k ("e4"): huruf bidak (besar = putih) atau ".". |
| `langkah_sah()` | Sama dengan langkah_legal(). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Jam catur (`jam`) | 10+0 | Bank waktu tiap pemain + tambahan detik setiap selesai melangkah. Waktu habis = kalah. |
| Aturan | Yang memegang putih (`putih`) | acak |  |
| Aturan | Catur960 (Fischer Random) (`c960`) | False | Bidak belakang diacak (salah satu dari 960 susunan, sama untuk kedua sisi). Rokade: raja ke kotak bentengnya. |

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

Minimax 2 ply: melihat langkahnya dan balasan terbaik lawan. Menerima remis kalau tertinggal.

```python

def aksi():
    if tawaran() and evaluasi() < -300:
        return {"remis": "terima"}
    return {"langkah": terbaik(2)["langkah"]}
```

### Sedang

Minimax 3 ply dengan pemangkasan alfa-beta. Menerima remis kalau tertinggal.

```python

def aksi():
    if tawaran() and evaluasi() < -200:
        return {"remis": "terima"}
    return {"langkah": terbaik(3)["langkah"]}
```

### Rakus

Contoh memakai coba(): skakmat kalau bisa; kalau tidak, makan bidak paling berharga.

```python

def aksi():
    terbaik_m, nilai = None, -99999
    for m in langkah_legal():
        c = coba(m)
        n = 100000 if c["skakmat"] else c["dimakan"] * 1000 + c["evaluasi"]
        if n > nilai:
            terbaik_m, nilai = m, n
    return {"langkah": terbaik_m}
```


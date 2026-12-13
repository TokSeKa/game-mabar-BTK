# Panduan Bot: Panjat Pinang

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Lempar 4 dadu, panjat tiang 2–12, dan berani berhenti sebelum jatuh! Kuasai 3 tiang. Gaya Can't Stop, 2–4 orang.**

Pemain: 2–4. Fungsi wajib: `def aksi():`.

## Aturan

- 11 tiang pinang bernomor **2–12** (tinggi 3, 5, 7, 9, 11, **13**, 11, 9, 7, 5, 3). Di puncak tiap tiang ada hadiah 17-an.
- Giliranmu: **lempar 4 dadu**, lalu pasangkan menjadi dua jumlah (misalnya 1-4-3-6 bisa 5+9, 4+10, atau 7+7). Pilih satu
  pasangan: tiap jumlah memajukan penanda **sementara** (bendera putih) satu langkah di tiang itu.
- Maksimal **3 penanda sementara** per giliran. Kalau dua jumlah bisa dipakai, keduanya wajib dipakai; kalau penanda tinggal satu
  dan dua tiang butuh penanda baru, pilih salah satu.
- Setelah memilih: **Lanjut** (lempar lagi) atau **Berhenti** (penanda sementara jadi posisi tetapmu).
- Kalau lemparan tidak bisa dipakai sama sekali, kamu **jatuh**: semua kemajuan giliran itu hilang.
- Berhenti dengan penanda di **puncak** = tiang itu **dikuasai**: tertutup untuk semua, bidak pemain lain di tiang itu turun.
- Yang pertama menguasai **3 tiang** menang. Pengaturan *Tiang pendek* menurunkan tinggi tiap tiang 2 (minimal 1).

## Aksi yang dikembalikan

- Fase `lempar` (awal giliran): `{"lempar": true}`.
- Fase `pilih`: salah satu dari `pilihan_sah()`, misalnya `{"pilih": [5, 9]}`, `{"pilih": [7, 7]}`, atau `{"pilih": [6]}`.
- Fase `lanjut`: `{"lanjut": true}` (lempar lagi) atau `{"berhenti": true}`.

## Isi `info()`

```
{ "fase": "lempar" | "pilih" | "lanjut", "giliran": 0, "dadu": [1, 4, 3, 6] atau None,
  "tinggi": {"2": 3, ..., "12": 3}, "milik": {"7": 1, ...},           # tiang yang sudah dikuasai
  "posisi": [{"2": 0, ..., "12": 0}, ...],                              # posisi tetap tiap pemain
  "sementara": {"5": 4, "9": 2},                                         # penanda sementara pemain giliran
  "pilihan": [[5, 9], [7, 7]], "n_lempar": 2, "dikuasai": [0, 1] }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `pilihan_sah()` | Pilihan jumlah yang sah untuk lemparan sekarang, misalnya [[5, 9], [7, 7], [6]]. |
| `penanda()` | Penanda sementaramu: dict {tiang: tinggi}. Paling banyak 3. |
| `langkah_giliran()` | Jumlah langkah yang sudah kamu naiki giliran ini per tiang: dict {tiang: langkah}. |
| `posisi(t, p)` | Posisi tetap pemain p di tiang t (tanpa p = dirimu). |
| `tinggi(t)` | Tinggi tiang t. |
| `milik(t)` | Nomor kursi yang menguasai tiang t, atau None. |
| `peluang_jatuh()` | Peluang (0–1) lemparan berikutnya tidak bisa dipakai sama sekali, dengan penanda sekarang. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Tiang pendek (game cepat) (`pendek`) | False | Tinggi tiap tiang −2 (minimal 1). |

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

### Aturan 28

Heuristik Rule of 28: hitung nilai langkah giliran ini (tiang pinggir lebih berharga), berhenti di ≥ 28.

```python

def bobot(t):
    return [0, 0, 6, 5, 4, 3, 2, 1, 2, 3, 4, 5, 6][t]


def pilih_terbaik():
    terbaik, nilai_terbaik = None, -999
    pen = penanda()
    for pil in pilihan_sah():
        unik = []
        for t in pil:
            if t not in unik:
                unik.append(t)
        baru = len([t for t in unik if t not in pen])
        maju = len(pil)
        tengah = sum([7 - abs(7 - t) for t in pil])
        nilai = maju * 10 - baru * 6 + tengah
        if nilai > nilai_terbaik:
            terbaik, nilai_terbaik = pil, nilai
    return {"pilih": terbaik}

def aksi():
    f = info()["fase"]
    if f == "lempar":
        return {"lempar": True}
    if f == "pilih":
        return pilih_terbaik()
    skor = 0
    for t, n in langkah_giliran().items():
        skor += n * bobot(t) + 2 * bobot(t)
    for t, h in penanda().items():
        if h >= tinggi(t):
            return {"berhenti": True}
    if skor >= 28:
        return {"berhenti": True}
    return {"lanjut": True}
```

### Hati-hati

Berhenti setelah 2 lemparan sukses.

```python

def bobot(t):
    return [0, 0, 6, 5, 4, 3, 2, 1, 2, 3, 4, 5, 6][t]


def pilih_terbaik():
    terbaik, nilai_terbaik = None, -999
    pen = penanda()
    for pil in pilihan_sah():
        unik = []
        for t in pil:
            if t not in unik:
                unik.append(t)
        baru = len([t for t in unik if t not in pen])
        maju = len(pil)
        tengah = sum([7 - abs(7 - t) for t in pil])
        nilai = maju * 10 - baru * 6 + tengah
        if nilai > nilai_terbaik:
            terbaik, nilai_terbaik = pil, nilai
    return {"pilih": terbaik}

def aksi():
    f = info()["fase"]
    if f == "lempar":
        return {"lempar": True}
    if f == "pilih":
        return pilih_terbaik()
    if info()["n_lempar"] >= 2:
        return {"berhenti": True}
    return {"lanjut": True}
```

### Nekat

Terus melempar; berhenti hanya kalau penanda habis dan peluang jatuh > 40% (atau sampai puncak).

```python

def bobot(t):
    return [0, 0, 6, 5, 4, 3, 2, 1, 2, 3, 4, 5, 6][t]


def pilih_terbaik():
    terbaik, nilai_terbaik = None, -999
    pen = penanda()
    for pil in pilihan_sah():
        unik = []
        for t in pil:
            if t not in unik:
                unik.append(t)
        baru = len([t for t in unik if t not in pen])
        maju = len(pil)
        tengah = sum([7 - abs(7 - t) for t in pil])
        nilai = maju * 10 - baru * 6 + tengah
        if nilai > nilai_terbaik:
            terbaik, nilai_terbaik = pil, nilai
    return {"pilih": terbaik}

def aksi():
    f = info()["fase"]
    if f == "lempar":
        return {"lempar": True}
    if f == "pilih":
        return pilih_terbaik()
    for t, h in penanda().items():
        if h >= tinggi(t):
            return {"berhenti": True}
    if len(penanda()) == 3 and peluang_jatuh() > 0.4:
        return {"berhenti": True}
    return {"lanjut": True}
```


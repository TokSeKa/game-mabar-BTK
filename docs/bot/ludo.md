# Panduan Bot: Ludo & Ular Tangga

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Ludo klasik (papan silang 4 atau heksagon 6 lengan, aturan Ludo King) dan Ular Tangga dengan papan acak. 2–6 pemain, boleh bot.**

Pemain: 2–6. Fungsi wajib: `def aksi():`.

## Aturan

**Ludo** (papan silang untuk 2–4 pemain, papan heksagon 6 lengan untuk 5–6 pemain):
- Tiap pemain punya 4 bidak di kandang. Di giliranmu tekan **Lempar**, lalu pilih bidak yang dijalankan sebanyak angka dadu.
  Kalau langkah sahnya cuma satu, bidak bergerak sendiri; kalau tidak ada langkah sah, giliran lewat.
- Bidak **keluar kandang hanya dengan 6** (ke petak start). **Dapat 6 → lempar lagi**, tapi **tiga kali 6 berturut-turut** membuat
  giliranmu hangus.
- Mendarat di petak berisi bidak lawan → **semua bidak lawan di petak itu pulang ke kandang**, dan kamu lempar lagi. Kecuali di
  **petak aman**: petak start dan petak bintang ⭐ (8 petak setelah start). Bidak sendiri boleh menumpuk.
- Setelah satu putaran, bidak masuk **lajur rumah** (warna sendiri) lalu ke **rumah** di tengah. Masuk rumah **harus pas**.
  Bidak masuk rumah → lempar lagi.
- Menang: semua bidak sampai rumah. Bawaannya game selesai begitu ada juara 1; sisanya diurutkan dari kemajuan bidak.

**Ular Tangga** (papan 10×10, ular & tangga acak tiap game):
- Lempar dadu, bidak maju otomatis. Berhenti di kaki **tangga** → naik; berhenti di kepala **ular** → turun.
- Yang pertama sampai **petak 100** menang (bawaan: harus pas; kalau lebih, bidak tidak bergerak).

## Aksi yang dikembalikan

- `"lempar"` saat `info()["fase"] == "lempar"` (mode Ular Tangga selalu cukup `"lempar"`).
- `{"gerak": 2}` saat `info()["fase"] == "gerak"`: jalankan bidak nomor 2 (mulai dari 0). Pilihan yang sah ada di `langkah_sah()`.

## Isi `info()`

```
{ "mode": "ludo", "giliran": 1, "fase": "lempar" | "gerak", "dadu": 6 atau None, "enam_beruntun": 1,
  "peta": {"n": 4, "L": 52, "lengan": [0, 2], "start": [8, 34], "bintang": [16, 42], "aman": [8, 16, 34, 42]},
  "bidak": [[-1, 5, 51, 56], ...],     # posisi relatif tiap bidak: -1 kandang, 0..L-2 lintasan, L-1..L+3 lajur rumah, L+4 rumah
  "global": [[None, 13, None, None], ...],   # nomor petak lintasan global (None = kandang/lajur/rumah)
  "selesai": ["Budi"], "riwayat": [...] }
Mode Ular Tangga: "posisi": [0, 37, ...], "ular": [[kepala, ekor], ...], "tangga": [[bawah, atas], ...]
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `fase()` | "lempar" atau "gerak". |
| `dadu()` | Angka dadu yang baru dilempar (None sebelum melempar). |
| `langkah_sah()` | Langkah yang sah: [{'bidak': b, 'dari': r, 'ke': r_baru, 'makan': jumlah_bidak_lawan, 'aman': bool, 'keluar': bool, 'rumah': bool}, ...]. |
| `bidak(p)` | Posisi relatif bidak pemain p (tanpa argumen = bidakmu). |
| `ancaman(r)` | Banyaknya bidak lawan yang berada 1–6 petak di belakang posisi relatif r milikmu (bisa memakanmu). 0 di petak aman. |
| `panjang()` | L = panjang lintasan (52 atau 78). Rumah di L+4. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Mode (`mode`) | ludo |  |
| Dasar | Papan Ludo (`papan`) | otomatis |  |
| Dasar | Bidak per pemain (`bidak`) | 4 |  |
| Aturan | Dapat 6 → lempar lagi (`enam_lagi`) | True |  |
| Aturan | Tiga kali 6 berturut-turut → giliran hangus (`tiga_enam`) | True |  |
| Aturan | Petak aman (start + bintang) (`aman`) | True |  |
| Aturan | Masuk rumah harus pas (`pas`) | True |  |
| Aturan | Makan bidak lawan → lempar lagi (`makan_lagi`) | True |  |
| Aturan | Bidak masuk rumah → lempar lagi (`rumah_lagi`) | True |  |
| Aturan | Lanjut sampai semua pemain selesai (`sampai_habis`) | False | Bawaan: game selesai begitu ada juara 1, sisanya diurutkan dari kemajuan bidak. |
| Aturan | Dadu dilempar otomatis (`lempar_otomatis`) | False | Tanpa tombol Lempar: dadu langsung dilempar di awal giliran. |
| Dasar | Papan Ular Tangga (`papan_ular`) | acak |  |
| Aturan | Petak 100 harus pas (`pas100`) | True | Kalau lemparan melewati 100, bidak tidak bergerak. |
| Aturan | Dapat 6 → lempar lagi (`enam_lagi_ular`) | False |  |

**Preset:** *Santai* (pas=False, tiga_enam=False); *Kilat* (lempar_otomatis=True)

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

### Pemburu

Makan bidak lawan > keluar kandang > masuk petak aman > majukan bidak terdepan.

```python
def aksi():
    if fase() == "lempar":
        return "lempar"
    sah = langkah_sah()
    terbaik = sah[0]
    def nilai(l):
        return (l["makan"] * 1000) + (500 if l["keluar"] else 0) + (200 if l["aman"] else 0) + l["dari"]
    for l in sah:
        if nilai(l) > nilai(terbaik):
            terbaik = l
    return {"gerak": terbaik["bidak"]}
```

### Aman

Utamakan petak aman dan menjauh dari bidak lawan di belakang.

```python
def aksi():
    if fase() == "lempar":
        return "lempar"
    sah = langkah_sah()
    terbaik = sah[0]
    def nilai(l):
        v = 0
        if l["rumah"]:
            v += 900
        if l["aman"]:
            v += 400
        v -= ancaman(l["ke"]) * 300
        v += ancaman(l["dari"]) * 200 if l["dari"] >= 0 else 0
        v += l["makan"] * 250
        if l["keluar"]:
            v += 150
        return v + l["ke"]
    for l in sah:
        if nilai(l) > nilai(terbaik):
            terbaik = l
    return {"gerak": terbaik["bidak"]}
```

### Pelari

Selalu majukan bidak terdepan (keluar kandang kalau belum ada yang jalan).

```python
def aksi():
    if fase() == "lempar":
        return "lempar"
    sah = langkah_sah()
    terbaik = sah[0]
    for l in sah:
        if l["dari"] > terbaik["dari"]:
            terbaik = l
    return {"gerak": terbaik["bidak"]}
```


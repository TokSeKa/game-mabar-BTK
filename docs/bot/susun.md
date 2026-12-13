# Panduan Bot: Susun (Angka & Kata)

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Susun keping di papan seperti teka-teki silang. Mode Angka mengikuti A-Math (setiap deret harus persamaan yang benar); mode Kata berbahasa Indonesia.**

Pemain: 2–4. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** kumpulkan poin dengan menyusun keping di papan seperti teka-teki silang.

- Tiap giliran pasang 1 keping atau lebih dalam **satu baris atau satu kolom** tanpa celah, menempel keping yang sudah
  ada. Langkah pertama harus menutupi bintang di tengah.
- **Mode Angka (A-Math):** setiap deret mendatar/menurun yang terbentuk harus persamaan benar, misalnya `3×4=12`,
  `20=5×4=10+10`, `−6=4−10`. Angka 0–9 yang berdempetan jadi satu bilangan (maks. 3 angka, tidak boleh diawali 0);
  keping 10–20 tidak bisa digabung. Kali/bagi dulu. Pecahan boleh (bisa dimatikan). Keping +/− dan ×/÷ dipilih salah
  satu saat dipasang; keping kosong bisa jadi angka/operator/= apa saja (nilai 0). Isi rak 8; memakai kedelapannya
  sekaligus +40.
- **Mahir+** (pilihan, tidak resmi): ada keping `^` (pangkat, dihitung dari kanan), `√` (akar kuadrat, hasil harus tepat)
  dan kurung, misalnya `2^3=8`, `√16=4`, `(2+3)×4=20`. Tidak ada kali tersembunyi: `2(3)` tidak sah.
- **Mode Kata:** setiap deret harus kata di kamus. Isi rak 7; memakai ketujuhnya sekaligus +50.
- **Skor:** jumlah nilai keping di tiap deret yang terbentuk. Petak oranye/biru muda melipatgandakan keping baru di
  atasnya; petak kuning/merah melipatgandakan seluruh deret. Bonus petak hanya berlaku saat keping pertama dipasang.
- **Tukar** keping memakan giliran (isi kantong minimal 5 untuk Angka / 7 untuk Kata). **Lewat** juga boleh.
- **Selesai** saat kantong kosong dan ada pemain yang menghabiskan kepingnya (Angka: ia dapat 2× nilai keping sisa
  lawan; Kata: ia dapat nilai sisa lawan dan lawan dikurangi nilai sisanya sendiri), atau saat semua pemain lewat/tukar
  3 kali berturut-turut (semua dikurangi nilai keping sisanya).
- **Jam catur** (pilihan): tiap pemain punya bank waktu untuk seluruh game. Kalau habis, giliran berikutnya hanya 30 detik
  dan tiap menit lewat waktu −10 poin di akhir.

## Aksi yang dikembalikan

`{"pasang": [[baris, kolom, id, simbol], ...]}` (simbol hanya untuk keping kosong dan keping pilihan),
`{"tukar": [id, ...]}`, `"lewat"`, `{"tantang": true}` (mode tantang), `"terima"`.

## Isi `info()`

```
{ "mode": "angka" | "kata", "papan": [[None | {"f": "7", "s": "7", "p": 2}, ...], ...],   # 15 × 15
  "rak": [{"id": 12, "f": "+/-", "p": 1}, ...], "kantong": 40, "tukar_min": 5,
  "skor": {"Ani": 32, ...}, "giliran": "Ani", "tunggu_tantang": false, "bisa_tantang": false, "misi": {...} | None }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `langkah_calon()` | Sampai 30 langkah pasang yang pasti sah, skor tertinggi dulu: [{"aksi": {"pasang": [...]}, "skor": 24, "keping": 4, "teks": "7+5=12", "kosong": 0}, ...]. Pencariannya terbatas (kata/persamaan dari rak, atau menyilang satu keping papan). |
| `tukar_saran()` | Aksi tukar keping yang disarankan ({"tukar": [id, ...]}), atau "lewat" kalau isi kantong kurang untuk menukar. |
| `terakhir_salah()` | Mode tantang: True kalau langkah terakhir lawan memuat kata yang tidak ada di kamus. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Mode (`mode`) | angka |  |
| Dasar | Set keping (`set_angka`) | 100 |  |
| Dasar | Kamus (`kamus`) | longgar |  |
| Aturan | Hasil pecahan boleh (resmi) (`pecahan`) | True | Matikan untuk mode bilangan bulat: setiap pembagian harus habis (12÷4 boleh, 3÷2 tidak). |
| Aturan | Mode Mahir+ (pangkat, akar, kurung) (`mahir`) | False | Tidak resmi. Kantong ditambah keping ^ (pangkat), √ (akar kuadrat) serta kurung ( dan ). Contoh: 2^3=8, √16=4, (2+3)×4=20. Akar harus hasil tepat; tidak ada kali tersembunyi seperti 2(3). |
| Aturan | Mode tantang (seperti turnamen) (`tantang`) | False | Kata tidak dicek saat dipasang. Pemain berikutnya boleh menantang: kata salah = langkah dibatalkan; semua kata benar = penantang kehilangan giliran. |
| Aturan | Main tim (2 lawan 2) (`tim`) | False | Hanya untuk 4 pemain: kursi 1 & 3 melawan kursi 2 & 4. Poin tim dijumlah. |
| Kejutan | Papan acak (`papan_acak`) | False | Posisi petak bonus diacak tiap game (tetap simetris, jumlah tiap jenis sama). |
| Kejutan | Misi giliran (`misi`) | False | Tiap giliran ada misi acak, misalnya "pakai ÷: +10". Penuhi misinya untuk bonus. |
| Aturan | Jam catur (menit per pemain) (`jam_catur`) | 0 | 0 = mati (batas waktu per giliran biasa). Kalau diisi, tiap pemain punya bank waktu untuk seluruh game (turnamen A-Math: 22 menit). Bank habis: giliran berikutnya hanya 30 detik, dan tiap menit lewat waktu −10 poin di akhir game. |

**Preset:** *Bilangan bulat* (pecahan=False); *Turnamen kata* (tantang=True, papan_acak=False, misi=False, jam_catur=22); *Turnamen A-Math* (pecahan=True, papan_acak=False, misi=False, jam_catur=22); *Pesta* (papan_acak=True, misi=True)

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

### Skor Tertinggi

Pasang langkah dengan skor tertinggi; kalau tidak ada, tukar keping.

```python

def tanggap():
    if info()["bisa_tantang"] and terakhir_salah():
        return {"tantang": True}
    if info()["tunggu_tantang"]:
        return "terima"
    return None

def aksi():
    t = tanggap()
    if t is not None:
        return t
    calon = langkah_calon()
    if calon:
        return calon[0]["aksi"]
    return tukar_saran()
```

### Banyak Keping

Utamakan langkah yang memakai keping paling banyak (mengejar bonus pakai semua keping).

```python

def tanggap():
    if info()["bisa_tantang"] and terakhir_salah():
        return {"tantang": True}
    if info()["tunggu_tantang"]:
        return "terima"
    return None

def aksi():
    t = tanggap()
    if t is not None:
        return t
    terbaik = None
    for c in langkah_calon():
        if terbaik is None or (c["keping"], c["skor"]) > (terbaik["keping"], terbaik["skor"]):
            terbaik = c
    return terbaik["aksi"] if terbaik else tukar_saran()
```

### Hemat Kosong

Simpan keping kosong (?) untuk langkah besar; tukar kalau langkah terbaik di bawah 6 poin.

```python

def tanggap():
    if info()["bisa_tantang"] and terakhir_salah():
        return {"tantang": True}
    if info()["tunggu_tantang"]:
        return "terima"
    return None

def aksi():
    t = tanggap()
    if t is not None:
        return t
    calon = [c for c in langkah_calon() if c["kosong"] == 0 or c["skor"] >= 20]
    if calon and calon[0]["skor"] >= 6:
        return calon[0]["aksi"]
    saran = tukar_saran()
    if saran == "lewat" and calon:
        return calon[0]["aksi"]
    return saran
```


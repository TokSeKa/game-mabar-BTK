# Panduan Bot: Kudeta

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Dua kartu peran rahasia, satu meja penuh pembohong. Akui peran apa saja, tantang yang mencurigakan, blok serangan, dan jadilah yang terakhir bertahan.**

Pemain: 2–6. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** jadi pemain terakhir yang masih punya kartu.

Tiap pemain mulai dengan **2 kartu peran rahasia** dan 2 koin. Kehilangan kartu = kartunya dibuka; dua-duanya terbuka = keluar.

**Aksi di giliranmu** (boleh mengaku peran yang tidak kamu punya!):
- Pendapatan +1 · Bantuan asing +2 (bisa diblok Bendahara) · **Kudeta** bayar 7: lawan kehilangan 1 kartu (wajib kalau
  koinmu 10+).
- Bendahara: **Pajak** +3, dan memblok bantuan asing.
- Pembunuh: **Bunuh** bayar 3: lawan kehilangan 1 kartu (bisa diblok Permaisuri).
- Panglima: **Rampas** 2 koin dari lawan (bisa diblok Panglima atau Duta).
- Duta: **Tukar**: ambil 2 kartu dari tumpukan, simpan yang kamu mau, kembalikan sisanya.

**Tantang:** siapa pun boleh menantang pengakuan peran (aksi maupun blok). Kalau yang ditantang memang punya kartunya,
penantang kehilangan 1 kartu dan kartu yang ditunjukkan ditukar baru. Kalau bohong, ia kehilangan 1 kartu dan aksinya
batal (koin bunuh dikembalikan).

## Aksi yang dikembalikan

Giliranmu: `{"aksi": "pajak"}` / `{"aksi": "bunuh", "target": kursi}` ... Saat menanggapi: `"lewat"`,
`"tantang"`, `{"blok": "Permaisuri"}`. Kehilangan kartu: `{"buang": nomor_kartu}`. Tukar: `{"simpan": [nomor, ...]}`.

## Isi `info()`

```
{ "fase": "aksi" | "respon" | "respon_blok" | "buang" | "tukar", "giliran": "Ani",
  "pemain": [{"nama": "Ani", "koin": 3, "hidup": true, "kartu": [null, "Duta"], "buka": [false, true]}, ...],
  "kartu_saya": [{"r": "Bendahara", "buka": false}, {"r": "Duta", "buka": true}],
  "aksi": {"pemain": "Budi", "jenis": "bunuh", "klaim": "Pembunuh", "target": "Ani"} atau None,
  "blok": {"pemain": "Ani", "klaim": "Permaisuri"} atau None,
  "pilihan_tukar": ["Duta", "Pembunuh", "Panglima"], "simpan_berapa": 1 }     # hanya saat kamu menukar
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `punya(peran)` | True kalau kamu memegang peran itu (kartu tertutup). |
| `peluang_punya(kursi, peran)` | Perkiraan peluang (0–1) pemain itu memegang peran tersebut, dihitung dari kartu yang belum kamu lihat. |
| `aksi_sekarang()` | Aksi yang sedang berjalan dengan nomor kursi: {"jenis", "pelaku", "target", "klaim", "blok_oleh", "blok_klaim"} atau None. |
| `lawan_hidup()` | Nomor kursi lawan yang masih bermain. |
| `koin(kursi)` | Koin pemain itu (tanpa argumen = koinmu). |
| `kartu_hidup(kursi)` | Banyaknya kartu tertutup pemain itu (tanpa argumen = milikmu). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Koin awal (`koin_awal`) | 2 |  |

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

### Jujur

Hanya memakai peran yang benar-benar dipegang; menantang kalau peluang lawan jujur < 25%.

```python

NILAI = {"Pembunuh": 5, "Bendahara": 4, "Permaisuri": 3, "Panglima": 2, "Duta": 1}


def target_terkuat():
    terbaik, nilai = None, -1
    for q in lawan_hidup():
        n = kartu_hidup(q) * 10 + koin(q)
        if n > nilai:
            terbaik, nilai = q, n
    return terbaik


def buang_termurah():
    kartu = info()["kartu_saya"]
    pilih, nilai = None, 99
    for i in range(len(kartu)):
        if not kartu[i]["buka"] and NILAI[kartu[i]["r"]] < nilai:
            pilih, nilai = i, NILAI[kartu[i]["r"]]
    return {"buang": pilih}


def simpan_terbaik():
    pil = info()["pilihan_tukar"]
    urut = sorted(range(len(pil)), key=lambda i: -NILAI[pil[i]])
    return {"simpan": urut[:info()["simpan_berapa"]]}


def aksi_giliran(bohong):
    t = target_terkuat()
    if koin() >= 7:
        return {"aksi": "kudeta", "target": t}
    if (punya("Pembunuh") or bohong) and koin() >= 3 and t is not None:
        return {"aksi": "bunuh", "target": t}
    if punya("Bendahara") or bohong:
        return {"aksi": "pajak"}
    kaya = None
    for q in lawan_hidup():
        if koin(q) >= 2 and (kaya is None or koin(q) > koin(kaya)):
            kaya = q
    if punya("Panglima") and kaya is not None:
        return {"aksi": "rampas", "target": kaya}
    if punya("Duta"):
        return {"aksi": "tukar"}
    return {"aksi": "pendapatan"}


def tanggap(ambang_tantang, bohong_blok):
    a = aksi_sekarang()
    f = info()["fase"]
    if f == "respon_blok":
        if a["pelaku"] == saya() and peluang_punya(a["blok_oleh"], a["blok_klaim"]) < ambang_tantang:
            return "tantang"
        return "lewat"
    sasaran_saya = a["target"] == saya()
    if a["jenis"] == "bunuh" and sasaran_saya:
        if punya("Permaisuri") or (bohong_blok and kartu_hidup() == 1):
            return {"blok": "Permaisuri"}
    if a["jenis"] == "rampas" and sasaran_saya:
        if punya("Panglima"):
            return {"blok": "Panglima"}
        if punya("Duta"):
            return {"blok": "Duta"}
    if a["jenis"] == "bantuan" and punya("Bendahara"):
        return {"blok": "Bendahara"}
    if a["klaim"] is not None and (sasaran_saya or a["jenis"] == "pajak"):
        if peluang_punya(a["pelaku"], a["klaim"]) < ambang_tantang:
            return "tantang"
    return "lewat"


def main(bohong, ambang_tantang, bohong_blok):
    f = info()["fase"]
    if f == "aksi":
        return aksi_giliran(bohong)
    if f == "buang":
        return buang_termurah()
    if f == "tukar":
        return simpan_terbaik()
    return tanggap(ambang_tantang, bohong_blok)

def aksi():
    return main(False, 0.25, False)
```

### Pembohong

Mengaku Bendahara/Pembunuh walau tidak punya, dan memblok bunuh dengan Permaisuri palsu saat tinggal satu kartu.

```python

NILAI = {"Pembunuh": 5, "Bendahara": 4, "Permaisuri": 3, "Panglima": 2, "Duta": 1}


def target_terkuat():
    terbaik, nilai = None, -1
    for q in lawan_hidup():
        n = kartu_hidup(q) * 10 + koin(q)
        if n > nilai:
            terbaik, nilai = q, n
    return terbaik


def buang_termurah():
    kartu = info()["kartu_saya"]
    pilih, nilai = None, 99
    for i in range(len(kartu)):
        if not kartu[i]["buka"] and NILAI[kartu[i]["r"]] < nilai:
            pilih, nilai = i, NILAI[kartu[i]["r"]]
    return {"buang": pilih}


def simpan_terbaik():
    pil = info()["pilihan_tukar"]
    urut = sorted(range(len(pil)), key=lambda i: -NILAI[pil[i]])
    return {"simpan": urut[:info()["simpan_berapa"]]}


def aksi_giliran(bohong):
    t = target_terkuat()
    if koin() >= 7:
        return {"aksi": "kudeta", "target": t}
    if (punya("Pembunuh") or bohong) and koin() >= 3 and t is not None:
        return {"aksi": "bunuh", "target": t}
    if punya("Bendahara") or bohong:
        return {"aksi": "pajak"}
    kaya = None
    for q in lawan_hidup():
        if koin(q) >= 2 and (kaya is None or koin(q) > koin(kaya)):
            kaya = q
    if punya("Panglima") and kaya is not None:
        return {"aksi": "rampas", "target": kaya}
    if punya("Duta"):
        return {"aksi": "tukar"}
    return {"aksi": "pendapatan"}


def tanggap(ambang_tantang, bohong_blok):
    a = aksi_sekarang()
    f = info()["fase"]
    if f == "respon_blok":
        if a["pelaku"] == saya() and peluang_punya(a["blok_oleh"], a["blok_klaim"]) < ambang_tantang:
            return "tantang"
        return "lewat"
    sasaran_saya = a["target"] == saya()
    if a["jenis"] == "bunuh" and sasaran_saya:
        if punya("Permaisuri") or (bohong_blok and kartu_hidup() == 1):
            return {"blok": "Permaisuri"}
    if a["jenis"] == "rampas" and sasaran_saya:
        if punya("Panglima"):
            return {"blok": "Panglima"}
        if punya("Duta"):
            return {"blok": "Duta"}
    if a["jenis"] == "bantuan" and punya("Bendahara"):
        return {"blok": "Bendahara"}
    if a["klaim"] is not None and (sasaran_saya or a["jenis"] == "pajak"):
        if peluang_punya(a["pelaku"], a["klaim"]) < ambang_tantang:
            return "tantang"
    return "lewat"


def main(bohong, ambang_tantang, bohong_blok):
    f = info()["fase"]
    if f == "aksi":
        return aksi_giliran(bohong)
    if f == "buang":
        return buang_termurah()
    if f == "tukar":
        return simpan_terbaik()
    return tanggap(ambang_tantang, bohong_blok)

def aksi():
    return main(True, 0.12, True)
```

### Penantang

Jujur saat beraksi, tapi rajin menantang (peluang lawan jujur < 50%).

```python

NILAI = {"Pembunuh": 5, "Bendahara": 4, "Permaisuri": 3, "Panglima": 2, "Duta": 1}


def target_terkuat():
    terbaik, nilai = None, -1
    for q in lawan_hidup():
        n = kartu_hidup(q) * 10 + koin(q)
        if n > nilai:
            terbaik, nilai = q, n
    return terbaik


def buang_termurah():
    kartu = info()["kartu_saya"]
    pilih, nilai = None, 99
    for i in range(len(kartu)):
        if not kartu[i]["buka"] and NILAI[kartu[i]["r"]] < nilai:
            pilih, nilai = i, NILAI[kartu[i]["r"]]
    return {"buang": pilih}


def simpan_terbaik():
    pil = info()["pilihan_tukar"]
    urut = sorted(range(len(pil)), key=lambda i: -NILAI[pil[i]])
    return {"simpan": urut[:info()["simpan_berapa"]]}


def aksi_giliran(bohong):
    t = target_terkuat()
    if koin() >= 7:
        return {"aksi": "kudeta", "target": t}
    if (punya("Pembunuh") or bohong) and koin() >= 3 and t is not None:
        return {"aksi": "bunuh", "target": t}
    if punya("Bendahara") or bohong:
        return {"aksi": "pajak"}
    kaya = None
    for q in lawan_hidup():
        if koin(q) >= 2 and (kaya is None or koin(q) > koin(kaya)):
            kaya = q
    if punya("Panglima") and kaya is not None:
        return {"aksi": "rampas", "target": kaya}
    if punya("Duta"):
        return {"aksi": "tukar"}
    return {"aksi": "pendapatan"}


def tanggap(ambang_tantang, bohong_blok):
    a = aksi_sekarang()
    f = info()["fase"]
    if f == "respon_blok":
        if a["pelaku"] == saya() and peluang_punya(a["blok_oleh"], a["blok_klaim"]) < ambang_tantang:
            return "tantang"
        return "lewat"
    sasaran_saya = a["target"] == saya()
    if a["jenis"] == "bunuh" and sasaran_saya:
        if punya("Permaisuri") or (bohong_blok and kartu_hidup() == 1):
            return {"blok": "Permaisuri"}
    if a["jenis"] == "rampas" and sasaran_saya:
        if punya("Panglima"):
            return {"blok": "Panglima"}
        if punya("Duta"):
            return {"blok": "Duta"}
    if a["jenis"] == "bantuan" and punya("Bendahara"):
        return {"blok": "Bendahara"}
    if a["klaim"] is not None and (sasaran_saya or a["jenis"] == "pajak"):
        if peluang_punya(a["pelaku"], a["klaim"]) < ambang_tantang:
            return "tantang"
    return "lewat"


def main(bohong, ambang_tantang, bohong_blok):
    f = info()["fase"]
    if f == "aksi":
        return aksi_giliran(bohong)
    if f == "buang":
        return buang_termurah()
    if f == "tukar":
        return simpan_terbaik()
    return tanggap(ambang_tantang, bohong_blok)

def aksi():
    return main(False, 0.5, False)
```


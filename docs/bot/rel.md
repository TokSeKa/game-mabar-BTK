# Panduan Bot: Rel Nusantara

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Kumpulkan kartu gerbong, klaim jalur kereta di Sumatra–Jawa–Bali, dan sambungkan kota tujuan rahasiamu. 2–5 orang, boleh bot.**

Pemain: 2–5. Fungsi wajib: `def aksi():`.

## Aturan

- Peta **Sumatra, Jawa, dan Bali**: 31 kota, 50 jalur (13 di antaranya ganda). Jalur feri Bakauheni–Merak dan Ketapang–Gilimanuk
  berupa jalur abu-abu biasa. Kartu gerbong 8 warna × 12 + 14 **lokomotif** (joker) = 110 kartu.
- **Awal**: tiap pemain mendapat 4 kartu dan 3 tiket tujuan rahasia, simpan minimal 2. Ada 5 kartu terbuka; kalau 3 lokomotif
  terbuka sekaligus, kelima kartu diganti.
- **Giliran**, pilih satu:
  - **ambil 2 kartu** (terbuka atau dari tumpukan). Lokomotif terbuka dihitung 2 kartu (giliran langsung selesai) dan tidak
    boleh diambil sebagai kartu kedua;
  - **klaim satu jalur**: bayar kartu sewarna sebanyak panjang jalur (lokomotif boleh menggantikan; jalur abu-abu boleh warna
    apa saja asal seragam), lalu taruh gerbong;
  - **ambil 3 tiket**, simpan minimal 1.
- Jalur ganda: jalur keduanya hanya dibuka kalau ada **4–5 pemain**, dan tidak boleh diklaim pemain yang sama.
- **Poin** jalur menurut panjang 1–6: 1, 2, 4, 7, 10, 15. Akhir game: tiket tersambung **+nilai**, tidak tersambung **−nilai**;
  rute bersambung terpanjang **+10** (seri: semua dapat).
- Begitu ada pemain dengan sisa gerbong ≤ 2, semua pemain (termasuk dia) mendapat **satu giliran terakhir**.
- Waktu habis: ambil kartu dari tumpukan; saat memilih tiket, simpan tiket bernilai terkecil sebanyak minimal.

## Aksi yang dikembalikan

- `{"ambil": i}` (kartu terbuka 0–4) atau `{"ambil": "tumpukan"}`; giliran berlanjut ke kartu kedua (fase `ambil_kedua`).
- `{"klaim": id_jalur, "bayar": {"merah": 3, "loko": 1}}` (kunci warna + `loko`; jumlahnya harus sama dengan panjang jalur).
- `{"tiket": true}`, lalu `{"simpan": [indeks tawaran, ...]}` (minimal `simpan_min`). Di fase `awal` langsung `{"simpan": [...]}`.
- `{"lewat": true}` hanya kalau tidak ada aksi lain yang mungkin.

## Isi `info()`

```
{ "fase": "awal" | "main" | "ambil_kedua" | "pilih_tiket" | "selesai", "giliran": 0, "terbuka": ["merah", "loko", ...],
  "dek": 80, "buang": 3, "tiket_dek": 21, "milik": {"12": 0, ...},            # id jalur → kursi pemilik
  "pemain": [{"kartu": 6, "tiket": 2, "gerbong": 30, "skor": 4}, ...], "sisa_terakhir": null,
  "kartu": {"merah": 2, "loko": 1, ...}, "tiket": [{"id": 3, "a": "medan", "b": "padang", "nilai": 9, "selesai": false}],
  "tawaran": [{"id": ..., "a": ..., "b": ..., "nilai": ...}] | null, "simpan_min": 1 }
```
Data peta (kota, jalur: id, a, b, panjang, warna, ganda) lewat `peta()`.

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `jalur_sah()` | Jalur yang bisa kamu klaim sekarang, masing-masing dengan saran bayar: [{"id", "a", "b", "panjang", "warna", "bayar": {...}}]. |
| `jalur_terpendek(a, b)` | Daftar id jalur pada rute termurah dari kota a ke b (jalurmu bernilai 0, jalur milik orang lain tidak dipakai). [] kalau tidak ada. |
| `tiket()` | Tiketmu: [{"id", "a", "b", "nilai", "selesai"}]. |
| `kartu()` | Kartu tanganmu: {"merah": 2, "loko": 1, ...}. |
| `peta()` | Data peta: {"kota": [...], "jalur": [{"id", "a", "b", "panjang", "warna", "ganda"}]}. |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Gerbong per pemain (`gerbong`) | 0 | 0 = otomatis: 30 untuk 2–3 pemain, 25 untuk 4–5 pemain (peta ini lebih kecil dari aslinya). |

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

### Rute Pendek

Kerjakan tiket terdekat: klaim jalur di rute terpendeknya; kalau belum bisa, ambil kartu warna yang dibutuhkan.

```python

def aksi():
    i = info()
    if i["tawaran"]:
        tw = i["tawaran"]
        urut = sorted(range(len(tw)), key=lambda k: tw[k]["nilai"])
        return {"simpan": urut[:i["simpan_min"]]}
    jalur = peta()["jalur"]
    target = []
    for t in sorted(tiket(), key=lambda t: t["nilai"]):
        if not t["selesai"]:
            rute = jalur_terpendek(t["a"], t["b"])
            if rute:
                target = rute
                break
    sah = jalur_sah()
    if i["fase"] == "main":
        for j in sah:
            if j["id"] in target:
                return {"klaim": j["id"], "bayar": j["bayar"]}
        if not target and sah:
            j = max(sah, key=lambda j: j["panjang"])
            if j["panjang"] >= 3 or i["dek"] + i["buang"] < 4:
                return {"klaim": j["id"], "bayar": j["bayar"]}
        if not target and i["tiket_dek"] > 0 and i["pemain"][saya()]["gerbong"] > 12:
            return {"tiket": True}
    butuh = []
    for jid in target:
        if jalur[jid]["warna"] != "abu":
            butuh.append(jalur[jid]["warna"])
    for k in range(len(i["terbuka"])):
        if i["terbuka"][k] in butuh:
            return {"ambil": k}
    if i["dek"] + i["buang"] > 0:
        return {"ambil": "tumpukan"}
    for k in range(len(i["terbuka"])):
        if i["terbuka"][k] != "loko" or i["fase"] == "main":
            return {"ambil": k}
    if sah and i["fase"] == "main":
        return {"klaim": sah[0]["id"], "bayar": sah[0]["bayar"]}
    return {"lewat": True}
```

### Jalur Panjang

Kumpulkan kartu lalu klaim jalur terpanjang yang bisa dibayar (poin jalur besar), tiket tetap dikerjakan.

```python

def aksi():
    i = info()
    if i["tawaran"]:
        tw = i["tawaran"]
        urut = sorted(range(len(tw)), key=lambda k: -tw[k]["nilai"])
        return {"simpan": urut[:i["simpan_min"]]}
    sah = jalur_sah()
    if i["fase"] == "main" and sah:
        j = max(sah, key=lambda j: j["panjang"])
        if j["panjang"] >= 4 or i["pemain"][saya()]["gerbong"] <= 6 or i["dek"] + i["buang"] < 4:
            return {"klaim": j["id"], "bayar": j["bayar"]}
    if i["dek"] + i["buang"] > 0:
        return {"ambil": "tumpukan"}
    for k in range(len(i["terbuka"])):
        if i["terbuka"][k] != "loko" or i["fase"] == "main":
            return {"ambil": k}
    if sah and i["fase"] == "main":
        return {"klaim": sah[0]["id"], "bayar": sah[0]["bayar"]}
    return {"lewat": True}
```


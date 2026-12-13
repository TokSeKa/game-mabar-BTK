# Panduan Bot: Buka Tirai

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Pesta kuis ala Super Deal: pilih tirai, terima amplop atau kotak misteri, awas ZONK! Nilai hadiah terbanyak menang.**

Pemain: 2–10. Fungsi wajib: `def aksi():`.

## Aturan

**Tujuan:** kumpulkan hadiah dengan nilai (rupiah) terbanyak.

1. **Pilih tirai.** Semua pemain diam-diam memilih satu tirai. Tirai yang dipilih beberapa orang isinya **dibagi rata**.
   Isinya bisa hadiah besar (motor, umrah, bahkan mobil), hadiah biasa, atau **ZONK** (pisang, sandal jepit, ...).
2. **Host mengintip:** satu tirai yang tidak dipilih siapa pun dibuka dulu.
3. **Tawaran:** tiap pemain ditawari **amplop** (uang pasti) atau **kotak misteri**. Tetap di tirai, ambil amplop, atau
   tukar ke kotak? Kalau teman setirai mengambil amplop, isi tirai jadi milikmu sendiri.
4. **Buka tirai!** Semua isi dibuka dan nilainya ditambahkan.
5. **Super Deal** (akhir game): boleh pertaruhkan semua hadiah di 1 dari 3 tirai: ×2, tetap, atau hangus.

## Aksi yang dikembalikan

`{"tirai": nomor}` (0 = A, 1 = B, ...), lalu `{"pilih": "tetap" | "amplop" | "kotak"}`,
di Super Deal `{"super": 0 | 1 | 2}` atau `{"super": null}` (simpan).

## Isi `info()`

```
{ "fase": "pilih" | "tawar" | "super", "ronde": 2, "ronde_total": 5, "jumlah": 4,
  "tirai": [{"huruf": "A", "isi": null atau {...}, "pemilih": [...], "intip": false}, ...],
  "daftar": [{"nama": "Motor matik", "nilai": 20000, "jenis": "besar"}, ...],   # isi ronde ini tanpa letaknya
  "tirai_saya": 1, "tawaran": {"Ani": 2500, ...}, "skor": {"Ani": 1200, ...} }
```
Nilai dalam ribu rupiah.

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `tirai_bebas()` | Nomor tirai yang boleh dipilih sekarang. |
| `harapan_tirai()` | Fase tawar: perkiraan nilai tirai pilihanmu (rata-rata isi yang belum terbuka, dibagi jumlah pemilih tirai itu). |
| `harapan_kotak()` | Perkiraan nilai rata-rata kotak misteri. |
| `amplop()` | Nilai amplop yang ditawarkan kepadamu (fase tawar), atau None. |
| `selisih_juara()` | Skor pemimpin dikurangi skormu (0 kalau kamu memimpin). |

## Pengaturan room (diatur host)

Pengaturan **Informasi** menyembunyikan sebagian `info()` (nilainya jadi `None` atau tidak ada) supaya bot dan manusia sama-sama bermain dengan kabut. Tulis bot yang tetap jalan kalau suatu nilai `None`.

| Grup | Pengaturan | Default | Keterangan |
|---|---|---|---|
| Dasar | Jumlah ronde (`ronde`) | 5 |  |
| Dasar | Jumlah tirai (`jumlah_tirai`) | 0 | 0 = otomatis: jumlah pemain + 1 (3 sampai 6 tirai). |
| Aturan | Tawaran amplop (`tawaran`) | True | Setelah semua memilih, tiap pemain ditawari amplop berisi uang pasti sebagai ganti tirainya. |
| Aturan | Kotak misteri (`kotak`) | True | Pilihan ketiga saat tawaran: tukar tirai dengan kotak misteri (bisa zonk, bisa hadiah besar). |
| Informasi (kabut) | Host membuka satu tirai yang tidak dipilih (`intip`) | True |  |
| Informasi (kabut) | Tampilkan daftar hadiah ronde ini (`daftar_hadiah`) | True | Isi semua tirai ditampilkan (tanpa letaknya), jadi kamu tahu ada hadiah apa saja. |
| Kejutan | Babak Super Deal di akhir (`super_deal`) | True | Boleh pertaruhkan semua hadiahmu di 1 dari 3 tirai: dobel, tetap, atau hangus. |

**Preset:** *Nekat* (tawaran=False, intip=False, daftar_hadiah=False)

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

### Main Aman

Ambil amplop kalau nilainya ≥ 80% perkiraan tirai; tidak ikut Super Deal.

```python

def aksi():
    f = info()["fase"]
    if f == "pilih":
        bebas = tirai_bebas()
        return {"tirai": bebas[(saya() + info()["ronde"]) % len(bebas)]}
    if f == "tawar":
        a = amplop()
        if a is not None and a >= 0.8 * harapan_tirai():
            return {"pilih": "amplop"}
        return {"pilih": "tetap"}
    return {"super": None}
```

### Hitung Nilai

Pilih yang perkiraannya paling besar: tirai, amplop, atau kotak. Ikut Super Deal kalau tertinggal jauh.

```python

def aksi():
    f = info()["fase"]
    if f == "pilih":
        bebas = tirai_bebas()
        return {"tirai": bebas[(saya() * 2 + info()["ronde"]) % len(bebas)]}
    if f == "tawar":
        pilihan = [("tetap", harapan_tirai())]
        if amplop() is not None:
            pilihan.append(("amplop", amplop()))
        if info()["kotak_aktif"]:
            pilihan.append(("kotak", harapan_kotak()))
        terbaik = pilihan[0]
        for x in pilihan:
            if x[1] > terbaik[1]:
                terbaik = x
        return {"pilih": terbaik[0]}
    skor = info()["skor"][nama_saya()]
    if selisih_juara() > skor * 0.3:
        return {"super": (saya() + 1) % 3}
    return {"super": None}
```

### Nekat

Selalu bertahan di tirai dan selalu ikut Super Deal kalau tidak memimpin.

```python

def aksi():
    f = info()["fase"]
    if f == "pilih":
        bebas = tirai_bebas()
        return {"tirai": bebas[(saya() * 3 + info()["ronde"] * 2) % len(bebas)]}
    if f == "tawar":
        return {"pilih": "tetap"}
    return {"super": saya() % 3} if selisih_juara() > 0 else {"super": None}
```


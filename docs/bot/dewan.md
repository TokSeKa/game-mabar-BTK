# Panduan Bot: Dewan Rahasia

> **Untuk AI yang membaca dokumen ini:** bantu pemain menulis bot untuk game ini. Tulis **satu blok kode Python lengkap** yang berisi `def aksi():` dan hanya memakai fitur di bawah. Jangan memakai `import`, `random`, `class`, `try`, `global`, atau variabel yang diharapkan tersimpan antar langkah. Setelah kode, jelaskan strateginya singkat dalam bahasa Indonesia.

**Warga Jujur melawan Sindikat yang menyusup, dipimpin Bos yang menyamar. Pilih ketua & wakil, sahkan kebijakan, saling curiga. Diadaptasi dari Secret Hitler (CC BY-NC-SA 4.0).**

Pemain: 5–10. Fungsi wajib: `def aksi():`.

## Aturan

**Peran rahasia.** Kebanyakan pemain **Warga Jujur**. Sisanya **Sindikat**, termasuk satu **Bos Sindikat**. Anggota Sindikat
saling kenal dan tahu siapa Bosnya. Bos hanya kenal anak buahnya di game 5–6 pemain.

**Tiap ronde**
1. **Ketua** (bergiliran) mencalonkan seorang **Wakil**. Ketua dan wakil terpilih terakhir tidak boleh jadi wakil.
2. Semua memilih **Ya/Tidak**. Gagal 3 kali berturut-turut: kebijakan teratas langsung disahkan.
3. Kalau terpilih: ketua mengambil 3 kartu kebijakan, membuang 1, menyerahkan 2 ke wakil; wakil membuang 1 dan
   mengesahkan sisanya. Isinya rahasia, jadi boleh berbohong soal kartu yang didapat!
4. Kebijakan **Korup** memberi ketua **kuasa** (intip kartu, selidiki kesetiaan, tunjuk ketua berikutnya, penjarakan pemain).
   Setelah 5 kebijakan korup, wakil boleh mengusulkan **veto** (ketua harus setuju).

**Menang.** Warga Jujur: 5 kebijakan **Bersih**, atau Bos dipenjara. Sindikat: 6 kebijakan **Korup**, atau Bos terpilih jadi
wakil setelah 3 kebijakan korup.

*Diadaptasi dari Secret Hitler karya Goat, Wolf & Cabbage (CC BY-NC-SA 4.0). Tidak untuk komersial.*

## Aksi yang dikembalikan

`{"wakil": kursi}`, `"ya"`/`"tidak"`, `{"buang": nomor_kartu}`, `{"veto": true}`, `"setuju"`/`"tolak"`,
`{"sasaran": kursi}` untuk kuasa ketua, `"ok"` setelah mengintip.

## Isi `info()`

```
{ "fase": "calon" | "pilih" | "ketua_buang" | "wakil_buang" | "veto" | "kuasa", "ketua": "Ani", "wakil": "Budi",
  "bersih": 1, "korup": 2, "gagal": 0, "kuasa": "selidik" | "tunjuk" | "penjara" | "intip" | None,
  "peran_saya": "Warga Jujur", "kenal": {"Citra": "Bos Sindikat"}, "tangan": ["korup", "bersih", "korup"],
  "veto_bisa": false, "riwayat": ["Ketua Ani mencalonkan Budi sebagai wakil", ...] }
```

## Fungsi yang tersedia

| Fungsi | Keterangan |
|---|---|
| `info()` | Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game. |
| `saya()` | Nomor kursimu (0, 1, 2, ...). |
| `nama_saya()` | Nama botmu. |
| `pemain()` | Daftar nama semua pemain, urut nomor kursi. |
| `jumlah_pemain()` | Banyaknya pemain di match ini. |
| `pihak_saya()` | "jujur", "sindikat", atau "bos". |
| `ketua()` | Nomor kursi ketua sekarang. |
| `wakil()` | Nomor kursi calon/wakil sekarang, atau None. |
| `boleh_wakil()` | Kursi yang boleh dicalonkan jadi wakil. |
| `hidup()` | Kursi pemain yang belum dipenjara. |
| `kawan()` | Kursi yang kamu tahu sepihak denganmu (Sindikat: sesama Sindikat & Bos; Jujur: yang terbukti Jujur dari penyelidikanmu). |
| `lawan_pasti()` | Kursi yang kamu tahu pasti pihak lawan. |
| `bos()` | Kursi Bos Sindikat kalau kamu tahu, atau None. |
| `curiga(kursi)` | Skor curiga dari riwayat pemerintahan: +2 tiap kebijakan korup saat ia ketua/wakil, −1 tiap kebijakan bersih. Pihak yang kamu ketahui pasti: −100 (kawan) / +100 (lawan). |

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

### Setia

Main sesuai pihaknya: Jujur membuang kartu korup dan mencurigai pemerintahan yang mengesahkan korup; Sindikat sebaliknya.

```python

def sepihak(q):
    return q == saya() or q in kawan()


def jujur():
    return pihak_saya() == "jujur"


def paling(daftar, terbesar):
    pilih = None
    for q in daftar:
        if pilih is None or (curiga(q) > curiga(pilih) if terbesar else curiga(q) < curiga(pilih)):
            pilih = q
    return pilih


def main(ambang, licik):
    f = info()["fase"]
    if f == "calon":
        calon = boleh_wakil()
        if not jujur():
            b = bos()
            if b is not None and b in calon and info()["korup"] >= 3:
                return {"wakil": b}
            kw = [q for q in calon if q in kawan()]
            if kw and not (licik and info()["korup"] < 2):
                return {"wakil": kw[0]}
        return {"wakil": paling(calon, False)}
    if f == "pilih":
        k, w = ketua(), wakil()
        if not jujur():
            if pihak_saya() == "sindikat" and w == bos() and info()["korup"] >= 3:
                return "ya"
            if sepihak(k) or sepihak(w):
                return "ya"
            return "ya" if info()["gagal"] >= 2 else "tidak" if (curiga(k) + curiga(w)) < 0 else "ya"
        if sepihak(k) and sepihak(w):
            return "ya"
        if info()["gagal"] >= 2:
            return "ya" if max(curiga(k), curiga(w)) < 100 else "tidak"
        return "ya" if curiga(k) <= ambang and curiga(w) <= ambang else "tidak"
    if f in ["ketua_buang", "wakil_buang"]:
        tangan = info()["tangan"]
        buang = "korup" if jujur() else "bersih"
        if licik and not jujur() and info()["korup"] < 2:
            buang = "korup"
        if f == "wakil_buang" and info()["veto_bisa"] and jujur() and tangan.count("korup") == len(tangan):
            return {"veto": True}
        for i in range(len(tangan)):
            if tangan[i] == buang:
                return {"buang": i}
        return {"buang": 0}
    if f == "veto":
        return "setuju" if jujur() and curiga(wakil()) <= ambang else "tolak"
    kuasa = info()["kuasa"]
    if kuasa == "intip":
        return "ok"
    calon = [q for q in hidup() if q != saya()]
    if kuasa == "selidik":
        calon = [q for q in calon if q not in kawan() and q not in lawan_pasti() and nama_q(q) not in info()["terselidik"]]
        if not calon:
            calon = [q for q in hidup() if q != saya() and nama_q(q) not in info()["terselidik"]]
    if jujur():
        if kuasa == "tunjuk":
            return {"sasaran": paling(calon, False)}
        return {"sasaran": paling(calon, True)}
    if kuasa == "tunjuk":
        kw = [q for q in calon if q in kawan()]
        return {"sasaran": kw[0] if kw else paling(calon, False)}
    musuh = [q for q in calon if q not in kawan()]
    return {"sasaran": paling(musuh if musuh else calon, False)}


def nama_q(q):
    return pemain()[q]

def aksi():
    return main(1, False)
```

### Waspada

Seperti Setia, tapi Jujur hanya memilih pasangan yang sama sekali belum mencurigakan.

```python

def sepihak(q):
    return q == saya() or q in kawan()


def jujur():
    return pihak_saya() == "jujur"


def paling(daftar, terbesar):
    pilih = None
    for q in daftar:
        if pilih is None or (curiga(q) > curiga(pilih) if terbesar else curiga(q) < curiga(pilih)):
            pilih = q
    return pilih


def main(ambang, licik):
    f = info()["fase"]
    if f == "calon":
        calon = boleh_wakil()
        if not jujur():
            b = bos()
            if b is not None and b in calon and info()["korup"] >= 3:
                return {"wakil": b}
            kw = [q for q in calon if q in kawan()]
            if kw and not (licik and info()["korup"] < 2):
                return {"wakil": kw[0]}
        return {"wakil": paling(calon, False)}
    if f == "pilih":
        k, w = ketua(), wakil()
        if not jujur():
            if pihak_saya() == "sindikat" and w == bos() and info()["korup"] >= 3:
                return "ya"
            if sepihak(k) or sepihak(w):
                return "ya"
            return "ya" if info()["gagal"] >= 2 else "tidak" if (curiga(k) + curiga(w)) < 0 else "ya"
        if sepihak(k) and sepihak(w):
            return "ya"
        if info()["gagal"] >= 2:
            return "ya" if max(curiga(k), curiga(w)) < 100 else "tidak"
        return "ya" if curiga(k) <= ambang and curiga(w) <= ambang else "tidak"
    if f in ["ketua_buang", "wakil_buang"]:
        tangan = info()["tangan"]
        buang = "korup" if jujur() else "bersih"
        if licik and not jujur() and info()["korup"] < 2:
            buang = "korup"
        if f == "wakil_buang" and info()["veto_bisa"] and jujur() and tangan.count("korup") == len(tangan):
            return {"veto": True}
        for i in range(len(tangan)):
            if tangan[i] == buang:
                return {"buang": i}
        return {"buang": 0}
    if f == "veto":
        return "setuju" if jujur() and curiga(wakil()) <= ambang else "tolak"
    kuasa = info()["kuasa"]
    if kuasa == "intip":
        return "ok"
    calon = [q for q in hidup() if q != saya()]
    if kuasa == "selidik":
        calon = [q for q in calon if q not in kawan() and q not in lawan_pasti() and nama_q(q) not in info()["terselidik"]]
        if not calon:
            calon = [q for q in hidup() if q != saya() and nama_q(q) not in info()["terselidik"]]
    if jujur():
        if kuasa == "tunjuk":
            return {"sasaran": paling(calon, False)}
        return {"sasaran": paling(calon, True)}
    if kuasa == "tunjuk":
        kw = [q for q in calon if q in kawan()]
        return {"sasaran": kw[0] if kw else paling(calon, False)}
    musuh = [q for q in calon if q not in kawan()]
    return {"sasaran": paling(musuh if musuh else calon, False)}


def nama_q(q):
    return pemain()[q]

def aksi():
    return main(0, False)
```

### Licik

Kalau jadi Sindikat, pura-pura jujur di awal (mengesahkan kebijakan bersih) supaya dipercaya.

```python

def sepihak(q):
    return q == saya() or q in kawan()


def jujur():
    return pihak_saya() == "jujur"


def paling(daftar, terbesar):
    pilih = None
    for q in daftar:
        if pilih is None or (curiga(q) > curiga(pilih) if terbesar else curiga(q) < curiga(pilih)):
            pilih = q
    return pilih


def main(ambang, licik):
    f = info()["fase"]
    if f == "calon":
        calon = boleh_wakil()
        if not jujur():
            b = bos()
            if b is not None and b in calon and info()["korup"] >= 3:
                return {"wakil": b}
            kw = [q for q in calon if q in kawan()]
            if kw and not (licik and info()["korup"] < 2):
                return {"wakil": kw[0]}
        return {"wakil": paling(calon, False)}
    if f == "pilih":
        k, w = ketua(), wakil()
        if not jujur():
            if pihak_saya() == "sindikat" and w == bos() and info()["korup"] >= 3:
                return "ya"
            if sepihak(k) or sepihak(w):
                return "ya"
            return "ya" if info()["gagal"] >= 2 else "tidak" if (curiga(k) + curiga(w)) < 0 else "ya"
        if sepihak(k) and sepihak(w):
            return "ya"
        if info()["gagal"] >= 2:
            return "ya" if max(curiga(k), curiga(w)) < 100 else "tidak"
        return "ya" if curiga(k) <= ambang and curiga(w) <= ambang else "tidak"
    if f in ["ketua_buang", "wakil_buang"]:
        tangan = info()["tangan"]
        buang = "korup" if jujur() else "bersih"
        if licik and not jujur() and info()["korup"] < 2:
            buang = "korup"
        if f == "wakil_buang" and info()["veto_bisa"] and jujur() and tangan.count("korup") == len(tangan):
            return {"veto": True}
        for i in range(len(tangan)):
            if tangan[i] == buang:
                return {"buang": i}
        return {"buang": 0}
    if f == "veto":
        return "setuju" if jujur() and curiga(wakil()) <= ambang else "tolak"
    kuasa = info()["kuasa"]
    if kuasa == "intip":
        return "ok"
    calon = [q for q in hidup() if q != saya()]
    if kuasa == "selidik":
        calon = [q for q in calon if q not in kawan() and q not in lawan_pasti() and nama_q(q) not in info()["terselidik"]]
        if not calon:
            calon = [q for q in hidup() if q != saya() and nama_q(q) not in info()["terselidik"]]
    if jujur():
        if kuasa == "tunjuk":
            return {"sasaran": paling(calon, False)}
        return {"sasaran": paling(calon, True)}
    if kuasa == "tunjuk":
        kw = [q for q in calon if q in kawan()]
        return {"sasaran": kw[0] if kw else paling(calon, False)}
    musuh = [q for q in calon if q not in kawan()]
    return {"sasaran": paling(musuh if musuh else calon, False)}


def nama_q(q):
    return pemain()[q]

def aksi():
    return main(1, True)
```


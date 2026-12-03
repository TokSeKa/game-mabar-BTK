# Rencana game: Susun (Kata & Angka)

Status: **sudah dibuat** (aturan lengkap yang berlaku ada di `docs/GAMES.md` bagian 23; catatan keputusan di bagian akhir dokumen ini).
Khusus manusia (tanpa bot). Satu game dengan dua mode yang berbagi papan, kantong keping,
petak bonus, giliran, dan tampilan HP; yang berbeda hanya isi keping dan cara mengecek langkah.

## Mode Angka (mengikuti A-Math resmi)

A-Math adalah game susun persamaan bergaya teka-teki silang yang dipertandingkan resmi di Thailand (Thailand Crossword A-math and
Kumkom Association). Aturan set dewasa yang akan diikuti:

### Keping (100)

| Keping | Jumlah | Nilai | Keping | Jumlah | Nilai |
|---|---|---|---|---|---|
| 0 | 5 | 1 | 11 | 1 | 4 |
| 1 | 6 | 1 | 12 | 2 | 3 |
| 2 | 6 | 1 | 13 | 1 | 6 |
| 3 | 5 | 1 | 14 | 1 | 4 |
| 4 | 5 | 2 | 15 | 1 | 4 |
| 5 | 4 | 2 | 16 | 1 | 4 |
| 6 | 4 | 2 | 17 | 1 | 6 |
| 7 | 4 | 2 | 18 | 1 | 4 |
| 8 | 4 | 2 | 19 | 1 | 7 |
| 9 | 4 | 2 | 20 | 1 | 5 |
| 10 | 2 | 3 | | | |
| + | 4 | 2 | − | 4 | 2 |
| +/− | 5 | 1 | × | 4 | 2 |
| ÷ | 4 | 2 | ×/÷ | 4 | 1 |
| = | 11 | 1 | kosong (blank) | 4 | 0 |

### Aturan

- Papan 15×15. Petak bonus: merah = persamaan ×3, kuning = persamaan ×2, biru = keping ×3 (petak bintang tengah biru),
  oranye = keping ×2. Bonus hanya berlaku saat keping pertama kali diletakkan. *(Tata letak petak persis perlu dicocokkan
  dengan papan A-Math resmi sebelum dibuat.)*
- 8 keping di tangan. Memakai kedelapannya dalam satu giliran = bonus **+40**.
- Langkah pertama menutupi bintang tengah; langkah berikutnya harus menyambung. Satu giliran hanya satu arah (mendatar atau menurun).
- Digit 0–9 yang berdempetan menjadi satu bilangan, maksimal 3 digit (1·8·5 = 185). Keping 10–20 tidak bisa digabung.
- Bilangan tidak boleh diawali 0 (07, 012 tidak sah).
- Minus boleh di depan bilangan (−6 = 4−10), tapi dua operator tidak boleh berdampingan (7 × −6 tidak sah). Plus tidak boleh di depan
  bilangan, dan tanda tidak boleh di depan 0.
- Boleh beberapa tanda = dalam satu deret (47−19−13=15=78÷13+9); semua bagian harus bernilai sama.
- Kali/bagi dulu, lalu tambah/kurang, dari kiri ke kanan. Pembagi tidak boleh 0. Pecahan boleh (2÷4 = 4÷8).
- Persamaan yang sudah ada boleh diperpanjang selama semua deret tetap benar (3+4=7 → 9−3+4=7+3).
- Keping kosong bisa jadi 0–20 atau + − × ÷ =; keping +/− dan ×/÷ dipilih salah satu. Pilihan itu tetap selama game.
- Tukar keping (1–8) memakan giliran dan tidak boleh kalau isi kantong kurang dari 5.
- Game selesai saat ada pemain yang menghabiskan kepingnya setelah kantong kosong: nilai keping lawan **×2** ditambahkan ke pemain
  itu. Atau saat 6 giliran berturut-turut tanpa skor (lewat/tukar): tiap pemain dikurangi nilai keping di tangannya.
- Waktu: santai ±3 menit per giliran; turnamen 22 menit per pemain, lewat waktu −10 poin per menit (dibulatkan ke atas).

### Usulan mode / pengaturan

1. **Resmi** – persis aturan di atas (bawaan).
2. **Pemula** – set junior resmi (70 keping, keping kosong hanya 0–16 dan 20). Jumlah keping per jenis perlu dicari dulu.
3. **Bilangan bulat** – pecahan dilarang (hasil bagi harus bulat). Lebih ramah untuk santai.
4. **Jam catur** – waktu total per pemain (22 menit, −10/menit) atau waktu per giliran.
5. **Papan acak** – posisi petak bonus diacak tiap game.
6. **Tim 2 lawan 2** – skor tim digabung, giliran berselang-seling antar tim.
7. **Misi giliran** (kejutan) – tiap ronde ada bonus kecil, misalnya "pakai ÷ +10", "hasil bilangan prima +5".
8. **Mahir+** (tidak resmi) – tambah pangkat, akar, dan kurung.

### Tampilan

- Ketuk keping lalu ketuk petak (bukan seret), papan bisa di-zoom, tombol acak urutan & tarik kembali.
- Sebelum dikirim, tiap deret yang terbentuk ditampilkan beserta hasil hitungnya: `3+4=7 ✓`, `12÷5=2 ✗ (hasilnya 2,4)`.
- Skor langkah terlihat sebelum dikirim; langkah terakhir lawan disorot; panel sisa keping (bisa dihitung seperti blackjack).
- Pemilih nilai untuk keping kosong, +/− dan ×/÷ muncul saat keping itu diletakkan.

## Mode Kata (bahasa Indonesia)

- Sebaran huruf Indonesia (100 keping, tanpa Q dan X): A×19, N×9, E×8, I×8, T×5, U×5, R×4, O×3, S×3 (nilai 1); K×3, M×3 (2);
  D×4, G×3 (3); L×3, H×2, P×2 (4); B×4, Y×2, F×1, V×1 (5); C×3, W×1 (8); J×1, Z×1 (10); kosong×2 (0). Dicek ulang dengan
  menghitung frekuensi huruf dari kamus.
- 7 keping di tangan, bonus +50 kalau ketujuhnya terpakai.
- Kamus: daftar kata KBBI (kata dasar + kata turunan seperti *berlari*, *makanan*). Tidak sah: kata ulang bertanda hubung, nama diri,
  singkatan. Opsi kamus **ketat** (KBBI saja) / **longgar** (ditambah daftar kata umum).
  Sumber kandidat: github.com/damzaky/kumpulan-kata-bahasa-indonesia-KBBI, raf555/kbbi-api (data aplikasi KBBI v6.1.0, khusus
  non-komersial), za/id-wordlist (public domain, cadangan).
- Usulan mode: **Klasik** (kata dicek otomatis), **Tantang** (seperti turnamen: kata salah boleh dipasang, lawan boleh menantang;
  tantangan gagal = kehilangan giliran), **Kilat**, **Papan acak**, **Tim 2 lawan 2**.

## Urutan kerja

1. Mesin bersama: papan, kantong, giliran, skor, petak bonus, tukar/lewat, akhir game, tes.
2. Mode Angka: pengurai persamaan (tanpa `eval`), aturan digit/minus/nol, keping kosong & keping pilihan, tes aturan resmi.
3. Tampilan desktop + HP.
4. Mode Kata: siapkan kamus, cek sebaran huruf, mode tantang.
5. Dokumen, E2E desktop & HP, salin ke laptop.

Referensi: aturan A-Math dari a-mathismylife.blogspot.com/p/math_25.html dan th.wikipedia.org/wiki/เอแม็ท; Equate (Wikipedia);
sebaran huruf Indonesia dari en.wikipedia.org/wiki/Scrabble_letter_distributions; contoh implementasi web: github.com/mideind/Netskrafl.

## Catatan setelah dibuat

- **Tata letak petak bonus**: mengikuti posisi papan Scrabble (persamaan ×3 di 8 titik tepi & sudut, persamaan ×2 di diagonal,
  keping ×3 dan ×2 di posisi huruf ×3/×2 Scrabble). Bintang tengah: mode Angka keping ×3 (biru, sesuai papan A-Math Thailand),
  mode Kata kata ×2 (seperti Scrabble).
- **Set pemula 70 keping**: dibuat dari angka 0–16 dan 20, + −, keping pilihan +/− dan ×/÷, 8 tanda =, 4 keping kosong.
- **Akhir game karena macet**: semua pemain lewat/tukar 3 kali berturut-turut (pada 2 pemain = 6 giliran, sama dengan aturan resmi).
- **Jam catur** (waktu total per pemain, −10 poin per menit lewat) dan **mode Mahir+** (pangkat, akar, kurung) sudah dibuat
  menyusul (Desember 2026). Pesan salah dan hitungan pratinjau di layar diuji sama persis dengan server (±150.000 deret acak).


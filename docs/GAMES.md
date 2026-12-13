# Daftar Game & Cara Main

Satu server, tiga pintu masuk di halaman depan:

| Pintu | Isi | Alamat |
|---|---|---|
| **Arena Mabar** | 55 game main bareng. Setiap kursi boleh manusia atau bot (kecuali game khusus manusia), boleh dicampur. | `#main` |
| **Suit Bot Arena** | Adu bot batu-gunting-kertas dengan editor blok/Python, replay animasi, turnamen, liga. | `#suit` |
| **Kilas Pasar** | Simulasi trading dengan candle asli kripto & saham. | `#pasar` |

Isi dokumen:

- [Arena Mabar: cara kerja room, kursi, dan bot](#arena-mabar-cara-kerja)
- Game Arena Mabar:
  [Suit Live](#1-suit-live) ·
  [Poker Hold'em](#2-poker-holdem) ·
  [Tenggelamkan Kapal](#3-tenggelamkan-kapal) ·
  [Arena Robot Grid](#4-arena-robot-grid) ·
  [Petualangan Kartu Nusantara](#5-petualangan-kartu-nusantara) ·
  [Pasar Malam Tycoon](#6-pasar-malam-tycoon) ·
  [Lelang Rahasia](#7-lelang-rahasia) ·
  [Rebutan Lahan](#8-rebutan-lahan) ·
  [Dilema Kas Desa](#9-dilema-kas-desa) ·
  [Angka Dua Pertiga](#10-angka-dua-pertiga) ·
  [Pasar Malam Sepi](#11-pasar-malam-sepi) ·
  [Wordle Mabar](#12-wordle-mabar) ·
  [Labirin Mabar](#13-labirin-mabar) ·
  [Satu! (gaya UNO)](#14-satu-gaya-uno) ·
  [Evolusi Hex](#15-evolusi-hex) ·
  [Juragan Nusantara (gaya Monopoli)](#16-juragan-nusantara-gaya-monopoli) ·
  [Domino](#17-domino-gaple--draw) ·
  [Ular Mabar](#18-ular-mabar) ·
  [Tembak Jitu](#19-tembak-jitu) ·
  [Hitung Uang](#20-hitung-uang) ·
  [Tebak Gambar](#21-tebak-gambar) ·
  [Robot Tarung](#22-robot-tarung) ·
  [Susun (Angka & Kata)](#23-susun-angka--kata) ·
  [Undercover](#24-undercover) ·
  [Buka Tirai](#25-buka-tirai) ·
  [Dadu Bohong](#26-dadu-bohong) ·
  [Kudeta](#27-kudeta) ·
  [Sandi Kata](#28-sandi-kata) ·
  [Rebutan Lauk](#29-rebutan-lauk) ·
  [Adu Pagar](#30-adu-pagar) ·
  [Dewan Rahasia](#31-dewan-rahasia) ·
  [Blok Wilayah](#32-blok-wilayah) ·
  [Saham Gorengan](#33-saham-gorengan) ·
  [Pulau Rempah](#34-pulau-rempah) ·
  [Diplomasi Nusantara](#35-diplomasi-nusantara) ·
  [Rasa Waktu](#36-rasa-waktu) ·
  [Nekat 7](#37-nekat-7) ·
  [Ludo & Ular Tangga](#38-ludo--ular-tangga) ·
  [Coret Berantai](#39-coret-berantai) ·
  [Tebak Coretan](#40-tebak-coretan) ·
  [Jinakkan Bom](#41-jinakkan-bom) ·
  [Ikut Arus](#42-ikut-arus) ·
  [Serigala Semalam](#43-serigala-semalam) ·
  [Kartu Remi Nusantara](#44-kartu-remi-nusantara) ·
  [Sehati](#45-sehati) ·
  [Panjat Pinang](#46-panjat-pinang) ·
  [Satu Frekuensi](#47-satu-frekuensi) ·
  [Kuis Kilat](#48-kuis-kilat) ·
  [Ubin Keraton](#49-ubin-keraton) ·
  [Adu Ketik](#50-adu-ketik) ·
  [Congklak](#51-congklak) ·
  [Catur](#52-catur) ·
  [Tebak Titik Nusantara](#53-tebak-titik-nusantara) ·
  [Balok Runtuh](#54-balok-runtuh) ·
  [Rel Nusantara](#55-rel-nusantara)
- [Suit Bot Arena](#suit-bot-arena)
- [Kilas Pasar](#kilas-pasar)

Panduan bot lengkap per game (untuk ditempel ke AI) ada di [docs/bot/](bot/README.md), dan juga bisa disalin dari tombol
**📋 Salin panduan untuk AI** di dalam game.

---

## Arena Mabar: cara kerja

### Membuat dan bergabung ke room

1. Buka **Arena Mabar**, pilih game, isi nama, atur aturan (atau biarkan default), lalu **Buat room**.
2. Bagikan **kode 5 huruf** atau tombol **Salin link undangan**. Teman membuka link itu, atau mengetik kode di halaman Arena Mabar
   lalu menekan **Gabung**. **Tonton saja** masuk sebagai penonton.
3. Host menekan **▶ Mulai** setelah kursinya cukup.
4. Host bisa menekan **🗑️ Hapus room** kapan saja (match yang berjalan ikut dihentikan, semua orang dikeluarkan).
5. Room yang **tidak punya satu pun orang online** selama 2 menit (atur dengan `ROOM_IDLE_SECONDS`) dihapus otomatis dari memori,
   termasuk match yang sedang berjalan. Waktu 2 menit itu cukup untuk refresh atau layar HP mati sebentar. Kalau orang terakhir
   menekan **Keluar** di lobby, room langsung dihapus. Hal yang sama berlaku untuk room Suit Bot Arena dan balapan Kilas Pasar.

### Ganti game di room yang sama

Satu link cukup untuk semalaman. Setelah match selesai (atau selama masih di lobby), host menekan **🔄 Ganti game** dan memilih
game lain. Room kembali ke lobby dengan aturan & waktu **bawaan game baru**; kode/link room, anggota, penonton, pengaturan room
(jeda bot, penonton melihat semua), dan **klasemen sesi** tetap.

- **Pemain lain** menekan **💡 Usul game**. Host melihat daftar usulan ("Budi → Nekat 7") dengan tombol **Pakai**. Satu usulan
  per orang (usul baru menggantikan yang lama), bisa dibatalkan, dan semua usulan hilang setelah game diganti.
- **Kursi bot dihapus** (kode bot dibuat khusus satu game); kursi pemain yang dijadikan bot kembali dimainkan manusia. Host
  bisa menambah bot lagi.
- Kalau kursi melebihi batas pemain game baru, kursi **yang terakhir duduk** dilepas dan pemiliknya jadi penonton. Pemilih
  game menandai game yang tidak muat, dan host dikonfirmasi dulu sebelum ada kursi yang dilepas atau bot yang dihapus.
- Klasemen sesi menjumlahkan semua match lintas game (poin = jumlah pemain yang kamu kalahkan di tiap match).

### Game kerja sama

Game bertanda **🤝 Kerja sama** (misalnya Jinakkan Bom) dimainkan satu tim melawan permainan: semua pemain **menang atau kalah
bersama**. Layar hasil menampilkan "Tim menang! 🎉" atau "Gagal… 💥". Hasilnya **tidak masuk liga/ELO**; di klasemen sesi, kalau
menang semua pemain mendapat poin setara juara (jumlah pemain − 1) dan +1 juara, kalau kalah 0 poin.

### Kursi: manusia, bot, atau campur

- Setiap orang yang bergabung otomatis mendapat **kursi manusia**: kamu sendiri yang memutuskan setiap langkah lewat tombol di layar.
- **🤖 Pakai bot** mengganti kursimu menjadi bot. Kamu menulis kodenya di editor (atau memilih template), lalu tinggal menonton.
  **🙂 Main sendiri** mengembalikannya.
- **Tambah bot** mengisi kursi kosong dengan bot tambahan, dari template atau dari kodemu. Satu orang boleh menambah sampai 7 bot.
- Jadi semua kombinasi boleh: semua manusia, semua bot, atau campur. Contoh: 2 teman main poker langsung melawan 3 bot buatan teman lain.
- Kalau semua kursi bot dan **jeda langkah bot = 0**, server langsung menghitung match sampai selesai lalu memutar replay.

### Waktu dan aksi bawaan

- Manusia punya waktu per langkah (default per game, bisa diatur host). Hitung mundurnya disamakan dengan jam server, jadi tetap tepat
  walaupun jam HP-mu tidak pas.
- **Submit otomatis:** kalau waktu habis sebelum kamu menekan tombol kirim, pilihan yang sedang terlihat di layar (angka di pemilih,
  alokasi pasukan, tawaran, dagangan, susunan kapal) dikirim otomatis, **termasuk angka awal yang belum kamu ubah** (misalnya tawaran 0 di
  Lelang, sepertiga batas di Dua Pertiga). Kalau layar belum berisi pilihan, **aksi bawaan** yang dipakai, misalnya check/fold di poker,
  tutup lapak di tycoon, diam di robot, bagi rata di Rebutan Lahan yang masih 0 semua.
- **Jawaban ditandai nomor langkah.** Klik yang terlambat (dikirim tepat setelah ronde ditutup) ditolak dengan pesan *Terlambat* dan
  tidak terbawa ke ronde berikutnya. Dulu klik telat seperti itu bisa membuat ronde berikutnya macet: tombol tidak bisa dipilih dan
  refresh/login ulang tidak menolong. Sekarang tinggal pilih lagi untuk ronde yang sedang berjalan.
- **Ubah jawaban:** setelah mengirim, muncul **✅ Jawabanmu: …** dan tombol **✏️ Ubah**. Selama ronde belum ditutup, kamu boleh
  mengganti jawaban; yang dipakai adalah jawaban terakhir.
- **⏸ Jeda match** (host): waktu semua pemain berhenti sampai host menekan **▶ Lanjutkan match**.
- **🔔 Notifikasi giliran** (tombol di kepala room): HP bergetar, bunyi "bip", dan judul tab berkedip saat giliranmu. Tekan 🔕 untuk mematikan.
- **Masuk lagi dengan nama yang sama** (dari link undangan atau kode room) mengembalikanmu ke kursimu sendiri, juga dari HP/tab lain.
  Kalau kursi itu masih tersambung di tempat lain, kamu ditanya dulu apakah mau mengambil alih (koneksi lama diputus). Nama yang dipakai
  akun lain tidak bisa diambil.
- **Koneksi putus** (layar HP mati, pindah aplikasi, sinyal hilang): browser memeriksa koneksi tiap 5 detik dan langsung menyambung ulang
  saat tab dibuka lagi. Selama putus, tombol aksi disembunyikan dan muncul tulisan "menyambung ulang", jadi tidak ada klik yang hilang
  diam-diam. Server menunggu pemain yang baru putus sampai 10 detik per langkah sebelum memakai pilihan terakhirnya/aksi bawaan;
  yang keluar dengan sengaja atau putus lebih dari 30 detik tidak ditunggu.
- **Jeda lihat hasil** (game ronde: Suit, Poker, Tycoon, Lelang, Rebutan Lahan, Kas Desa, Dua Pertiga, Pasar Malam Sepi): setelah setiap
  ronde semua pemain melihat hasilnya dulu (default 3–8 detik, bisa diatur host 0–30). Waktu ronde berikutnya baru mulai setelah jeda,
  jadi semua orang punya waktu berpikir yang sama. Tekan **Lanjut ▶** kalau sudah selesai melihat; kalau semua pemain manusia sudah
  menekan, ronde berikutnya langsung mulai.
- Game yang dimainkan bersamaan (lelang, suit, tycoon, dst.) menunggu semua manusia, lalu semua aksi dibuka sekaligus.
  Game bergiliran (poker, kapal) hanya menunggu pemain yang gilirannya.
- **Petualangan Kartu** berjalan **sendiri-sendiri**: setiap pemain jalan di petualangannya sendiri tanpa menunggu orang lain.

### Aturan kustom, kabut, dan preset

Setiap game punya banyak pengaturan selain jumlah ronde/pemain. Di lobby, host melihatnya dalam beberapa kelompok:

| Kelompok | Isi |
|---|---|
| **Dasar** | jumlah ronde, modal, ukuran papan, dan sejenisnya |
| **🌫️ Informasi** | *kabut perang*: apa saja yang disembunyikan (tawaran lawan, HP lawan, jadwal barang, jumlah pengunjung, …) |
| **⚖️ Aturan** | variasi cara menang/menghitung (median, harga kedua, benteng, sanksi, …) |
| **🎲 Kejutan** | kejadian acak dari seed (malam spesial, medan misteri, barang minus, power-up, …) |

- **Preset** satu klik: *Standar*, lalu preset tiap game seperti *Klasik*, *Kabut*, dan *Kacau*. **💾 Simpan preset** menyimpan
  pengaturanmu sendiri di browser ini untuk dipakai lagi.
- Semua pemain melihat **Aturan aktif**: daftar chip pengaturan yang berbeda dari bawaan, di lobby dan selama match, jadi tidak ada aturan
  tersembunyi. Yang dirahasiakan hanya *isinya* (misalnya tawaran lawan), bukan aturannya.
- Game kata/obrolan (Ikut Arus, Coret Berantai, Tebak Coretan, Tebak Gambar, Satu Frekuensi, Sandi Kata, Undercover, Serigala
  Semalam), game ketangkasan & rasa waktu (Rasa Waktu, Tembak Jitu, Hitung Uang, Adu Ketik, Sehati, Balok Runtuh), Kuis Kilat, dan
  Tebak Titik Nusantara sengaja
  **tanpa bot**: bot di sana hanya bisa ngawur, sempurna, atau curang melihat kunci jawaban.
- Bot mendapat informasi yang sama dengan manusia di kursi itu: yang dirahasiakan berisi `None` di `info()`, dan fungsi bantu yang
  membutuhkan info rahasia juga mengembalikan `None`. Keacakan opsi kejutan tetap milik game (dari seed), bukan bot.
- Setelah match semua rahasia dibuka. Di replay ada pilihan **Sudut pandang**: *Semua rahasia terbuka*, *Penonton (berkabut)*, atau
  *Seperti dilihat <nama>* untuk memutar ulang match persis seperti yang dilihat satu pemain.

### Penonton dan reaksi

- Penonton melihat tampilan umum: kartu tertutup lawan, kapal, dan rahasia lain tetap tersembunyi. Host bisa mengaktifkan
  **Penonton melihat semua rahasia** (enak untuk siaran/nobar, tapi jangan dipakai kalau ada pemain yang ikut menonton dari HP lain).
- Semua orang di room bisa mengirim reaksi emoji (👏 😂 😮 🔥 😭 🤝 💀 🎉) yang melayang di layar semua orang.
- Di HP, bagian atas room dibuat ringkas: reaksi ada di tombol 😀 dan *Hapus room / Keluar* di tombol ⋯. Bar waktu (dan tombol jeda
  host) menempel di atas layar saat di-scroll.

### Setelah match

- Peringkat, skor, dan perubahan **rating liga** (kalau masuk akun).
- **Klasemen sesi** di lobby: kalau main beberapa match berturut-turut di room yang sama, setiap match memberi poin (juara = jumlah
  pemain − 1, terakhir = 0), plus jumlah juara dan jumlah main. Host bisa menekan **Ulang** untuk mulai dari nol.
- **Replay** langkah demi langkah dengan tombol putar, maju/mundur, dan kecepatan. Setiap frame menampilkan keadaan pada saat itu
  (termasuk riwayat sampai ronde itu saja).
- Rahasia yang dibuka di akhir: seed dek poker (bisa dicek di browser), susunan armada kapal, dek akhir kartu.
- **Log bot** milikmu: error per langkah, isi `print()`, dan jumlah langkah. Hanya pemilik bot yang melihatnya.

### Menulis bot

- Bot ditulis dengan **Python sederhana**. Setiap langkah, server memanggil fungsi `def aksi():` (Suit Live memakai `def pilih():`)
  dan memakai nilai yang dikembalikannya sebagai aksi.
- Semua yang boleh diketahui bot ada di `info()`. Setiap game juga punya **fungsi bantu**, misalnya `ekuitas()` di poker atau
  `langkah_ke(baris, kolom)` di robot. Daftarnya ada di tombol **Daftar fungsi** di editor.
- **Tanpa keacakan dan tanpa memori.** Tidak ada `random`, dan setiap langkah kode dijalankan dari nol. Bot yang sama dengan info yang sama
  selalu memilih aksi yang sama. Keacakan yang ada (kocokan kartu, peta, cuaca) milik **game**, diturunkan dari seed match.
- Bot error atau aksinya tidak valid → langkah itu memakai aksi bawaan. Error 3 kali berturut-turut → bot dimatikan sampai match selesai.
- **Latihan bot** (tab di halaman game) menjalankan botmu melawan template pilihanmu dan menampilkan replay serta log, tanpa perlu room.
- **Panduan bot** (tab di halaman game) berisi dokumen lengkap untuk ditempel ke AI: aturan, isi `info()`, fungsi, contoh bot.

### Akun dan liga

Masuk akun lewat menu **Kilas Pasar → Akun** (satu akun untuk semua game). Setiap match di room memperbarui **rating ELO** (mulai 1200)
per game untuk pemain yang masuk akun, termasuk kursi yang dimainkan bot milikmu. Papan peringkat ada di tab **Liga** tiap game.

---

## 1. Suit Live

**2–8 pemain · bersamaan · `def pilih():`**

Batu-gunting-kertas sirkular rame-rame, sama seperti Suit Bot Arena, tetapi bisa dimainkan langsung oleh manusia.

- Setiap ronde semua memilih **BATU**, **GUNTING**, atau **KERTAS** bersamaan (tekan salah satu dari tiga tombol besar).
- Setiap pemain yang senjatanya dikalahkan kehilangan HP (default 100). HP itu dibagi rata ke golongan yang mengalahkannya;
  sisa pembagian +1 ke pemenang ber-HP terendah. Kalau ketiga senjata keluar, setiap golongan sekaligus menang dan kalah.
- HP 0 = gugur. Yang terakhir hidup menang, atau HP terbanyak saat batas ronde (default 40).
- **Mode event** (diatur host): Taruhan Ganda, Pikun, Kilat, Darah Tipis, Kabut, Kejutan (lihat [Suit Bot Arena](#mode-event)).
- Bot Suit Bot Arena bisa dipakai apa adanya: library-nya sama (`pengalah`, `jumlah_terakhir`, `senjata_terbaik`, dst.).

Tips: di room kecil, golongan senjata yang sedikit mendapat bagian HP paling besar. Lihat jumlah tiap senjata di ronde lalu.

Opsi kustom: **HP lawan samar** (dibulatkan ke kelipatan 10% HP awal), **batas ronde rahasia** (±25%), **pemimpin jadi buruan**
(HP tertinggi yang kalah kehilangan HP ekstra), **kejutan ronde** (ronde ganda, ronde terbalik: siapa mengalahkan siapa dibalik, atau senjata
terlarang: yang memakainya kehilangan HP).

## 2. Poker Hold'em

**2–8 pemain · bergiliran · `def aksi():`**

Texas Hold'em no-limit. Default: 1000 chip, blind 10/20 naik ×1,5 setiap 10 tangan, maksimal 40 tangan.

- Dua kartu tertutup per pemain, lalu flop (3 kartu), turn, river. Tangan terbaik dari 5 kartu menang.
- Di giliranmu: **Fold**, **Check**/**Call**, **All-in**, atau geser **Raise ke** lalu tekan tombol raise.
  Tombol cepat: Min, ½ pot, Pot.
- Side pot dihitung otomatis untuk pemain yang all-in. Pemain yang chipnya habis tersingkir. Peringkat akhir menurut chip.
- **Keadilan dek:** sebelum tangan pertama, hash dari seed diumumkan (`hash dek` di pojok meja). Di layar hasil, seed dibuka dan tombol
  **Cek sendiri di browser** menghitung ulang hash-nya, jadi urutan kartu terbukti tidak diatur di tengah permainan. Semua kartu tertutup
  setiap tangan juga dibuka di akhir.
- Waktu habis: check kalau bisa, kalau tidak fold.

Fungsi bot andalan: `kekuatan_awal()` (0..1 sebelum flop), `nilai_tangan()`, `ekuitas(sampel)` (peluang menang lewat simulasi tetap),
`peluang_pot()` (harga call dibanding pot), `naik(ke)`.

Opsi kustom: **short deck** (kartu 2–5 dibuang; flush mengalahkan full house, A-6-7-8-9 straight), **ante** (% big blind dari semua
pemain tiap tangan), **bounty** (setiap pemain yang tersingkir menambah skor pemenang pot terbesar di tangan itu; skor = chip + bounty),
**chip lawan samar** (dibulatkan ke kelipatan 5× big blind; taruhan dan pot tetap pasti).

## 3. Tenggelamkan Kapal

**2 pemain · bergiliran · `def aksi():`**

- **Fase susun:** pilih kapal di daftar, atur arah (mendatar/menurun), lalu klik papanmu. **Acak** menyusun otomatis, **Siap!** mengirim.
  Kapal tidak boleh bertumpuk atau keluar papan.
- **Fase tembak:** bergantian klik petak di papan lawan. Hasilnya meleset (titik biru), kena (oranye), atau tenggelam (merah).
  Ukuran kapal yang tenggelam diumumkan.
- Yang pertama menenggelamkan seluruh armada lawan menang. Pengaturan: ukuran papan 6–12, armada kecil/standar/besar, dan opsi
  "kena = tembak lagi".
- Waktu habis: armada disusun acak / tembakan ke petak acak yang belum ditembak.

Tips bot: tembak pola papan catur dulu, lalu buru petak di sekitar tembakan yang kena (`tetangga(baris, kolom)`).

Opsi kustom: **kabar tenggelam** (ukuran diumumkan / hanya "tenggelam" / tidak diumumkan), **salvo** (tembakan per giliran = jumlah
kapalmu yang masih hidup), **sonar** (sekian kali per pemain; memakai satu tembakan untuk menghitung petak kapal lawan yang belum kena di area 3×3),
**ranjau** (menembak ranjau lawan = sisa tembakanmu hangus dan giliranmu berikutnya dilewati).

## 4. Arena Robot Grid

**2–8 pemain · real-time (semua bergerak bersamaan) · `def aksi():`**

- Peta petak dengan tembok, simetris supaya adil. Default 120 giliran, nyawa 3, 8 kristal.
- Kontrol: **panah/WASD** jalan, **Shift+panah** atau **IJKL** tembak, **spasi** diam. Ada juga tombol di layar.
- **Urutan tiap giliran: semua robot bergerak dulu, baru tembakan dihitung.** Tembakan lurus mengenai robot pertama di garis itu
  **setelah** lawan bergerak: kena +1 poin, menghancurkan +3. Senjata perlu 3 giliran untuk siap lagi. Jadi lawan yang sudah segaris
  masih bisa kabur, dan penembak yang jeli menembak ke **petak tujuan** lawan (memprediksi gerakannya).
- Kristal ◆ = +2 poin, lalu muncul kristal baru (posisinya dari seed, sama untuk semua).
- Robot hancur bangkit lagi di posisi awal setelah 8 giliran (bisa diatur; 0 = hancur permanen).
- Dua robot menuju petak yang sama atau bertukar tempat: keduanya batal bergerak.
- Waktu manusia default 8 detik per giliran. Waktu habis = diam.

Fungsi bot: `langkah_ke(baris, kolom)` (jalur terpendek), `kristal_terdekat()`, `musuh_terdekat()`, `bisa_kena()`, `terancam()`,
dan untuk memprediksi: `tebak_langkah(nama)` (petak tujuan lawan kalau ia menuju kristal terdekatnya), `petak_mungkin(nama)`,
`arah_tembak_ke(baris, kolom)`. Template **Penembak Jitu** memakai ketiganya.

Opsi kustom: **kabut perang** (robot, kristal, dan power-up hanya terlihat dalam jarak pandang tertentu; tembok dan skor tetap terlihat),
**power-up** (⚡ senjata langsung siap, 🛡️ perisai menahan satu tembakan, ❤️ nyawa +1), **zona badai** (setelah sekian persen giliran,
zona aman menyempit bertahap; robot di luar zona kehilangan 1 nyawa tiap giliran).

## 5. Petualangan Kartu Nusantara

**1–8 pemain · sendiri-sendiri · `def aksi():`**

Deck-builder roguelike. Semua pemain menempuh 10 lantai dengan **seed yang sama**: musuh dan pilihan hadiah sama untuk semua orang.

- Tiap giliran: 3 energi dan 5 kartu. Klik kartu untuk memainkannya (kalau musuh lebih dari satu, klik kartu lalu klik musuhnya),
  lalu **Akhiri giliran**. Musuh bertindak sesuai **niat** yang terlihat di atas kartunya.
- Blok menahan serangan sampai giliranmu berikutnya. Racun mengurangi HP tiap giliran lalu berkurang 1. Lemah = serangan 25% lebih kecil.
  Kuat = setiap serangan bertambah.
- Menang pertarungan → pilih 1 dari 3 kartu hadiah (atau lewati). Lantai 4 dan 7 tempat istirahat: pulihkan 35% HP atau buang satu kartu.
  Lantai 6 dan 9 dijaga elit (HP maksimal +6 kalau menang). Lantai 10: bos Raksasa Batu.
- Skor = lantai selesai × 100 + sisa HP + 500 kalau bos kalah. Papan **Balapan** menampilkan kemajuan semua pemain.

Tips: racun sangat kuat melawan bos ber-HP besar; jangan lupa blok saat `perkiraan_serangan()` besar.

Opsi kustom: **niat musuh** (terlihat / hanya jenisnya / rahasia; `perkiraan_serangan()` lalu memakai serangan terburuk),
**tingkat kesulitan** (+15% HP & serangan musuh per tingkat), **berkah awal** (satu berkah acak yang sama untuk semua: Keris Pusaka,
Jimat Penjaga, Kantong Ajaib, Ilmu Kebal, Rezeki Nomplok), **kartu kutukan** di dek awal (tidak bisa dimainkan, bisa dibuang di tempat istirahat).

## 6. Pasar Malam Tycoon

**2–8 pemain · bersamaan · `def aksi():`**

Semua pedagang berjualan di pasar malam yang sama selama 15 hari, modal Rp200.000.

- Tiap hari pilih dagangan (Sate, Es Teh, Bakso, Mainan), lalu geser **Harga**, **Iklan**, dan **Jumlah** barang. Biaya modal dibayar di muka.
  Tekan **Buka lapak** atau **Tutup hari ini**.
- Pembeli tiap produk dibagi ke penjual yang paling menarik: makin murah dan makin banyak iklan, makin banyak pembeli. Harga 2× wajar = tidak laku.
- Barang yang tidak laku basi. Kalau daganganmu habis, separuh pembeli yang kecewa pindah ke penjual lain.
- Permintaan dipengaruhi cuaca (diumumkan pagi hari), akhir pekan, acara khusus, dan gejolak acak ±15%. Ramalan cuaca besok benar ±75%.
- Layar menampilkan **perkiraan pembeli** (dengan asumsi pesaing seperti kemarin) dan perkiraan untung sebelum kamu buka lapak.
- Dagangan, harga, dan iklan terakhirmu diingat untuk hari berikutnya.
- **Riwayat lengkap** di bawah grafik uang: rekap per pedagang (total untung, hari buka, laku/beli, basi, dagangan andalan, hari terbaik)
  dan rincian **setiap hari** (dagangan, harga, iklan, beli, laku, basi, untung, uang akhir, gejolak permintaan malam itu). Rincian yang
  sama muncul di replay (sampai hari yang sedang diputar) dan di layar hasil.
- Uang terbanyak di akhir menang.

Opsi kustom: **dagangan pesaing rahasia** (produk, harga, iklan, dan hasil jualan orang lain tidak dibuka; yang terlihat hanya jumlah
penjual & pembeli tiap produk), **ketepatan ramalan** (0 = tanpa ramalan), **stok tahan sehari** (barang yang tidak laku bisa dijual lagi
besok kalau produknya sama, dijual lebih dulu, setelah itu basi), **kejadian pasar** (razia: satu produk dilarang hari itu, viral:
permintaan ×2,5, bahan naik: modal ×1,5, subsidi: modal separuh; diumumkan pagi hari).

## 7. Lelang Rahasia

**2–8 pemain · bersamaan · `def aksi():`**

- 12 barang dilelang satu per satu. Default: **nilai semua barang sudah diumumkan dari awal** (strip jadwal di atas).
- Setiap ronde semua menawar tertutup, maksimal koin yang dimiliki (modal 100, tidak bertambah kecuali opsi *koin tiap ronde*).
- Penawar tertinggi membayar dan mendapat poin barang itu. Tawaran tertinggi **seri** = barang hangus, tidak ada yang dapat.
- Skor = poin barang + koin sisa × 0,1.

Opsi kustom:

- **Jadwal terlihat N barang ke depan** (0–30; 0 = lelang rahasia penuh: kamu baru tahu barangnya saat dilelang). Barang yang sudah
  lewat tetap terlihat di riwayat.
- **Nilai barang**: pasti / **taksiran pribadi** (tiap pemain melihat angka yang sedikit berbeda, ±selisih) / rahasia sampai terjual.
- **Koin lawan rahasia**, **tawaran dibuka**: semua / hanya pemenang & harga / tidak dibuka.
- **Jenis lelang**: harga pertama, **harga kedua** (pemenang membayar tawaran tertinggi kedua), atau **semua bayar**.
- **Koin seri ikut hangus (%)**: kalau tawaran tertinggi seri, para penawar seri kehilangan sekian persen tawarannya.
- **Barang minus**: barang kutukan bernilai −1 sampai −8. Tidak ada yang bayar, tapi poin minusnya kena ke penawar **tertinggi** dan
  **terendah** (semua yang seri di ujung ikut kena), plus penawar **tengah** kalau jumlah pemain ganjil dan lebih dari 3.
- **Bonus set** (3 barang satu kategori: Pusaka, Seni, Kriya, Harta) dan **koin tiap ronde**.
- **Dividen poin** (preset *Investor*): setiap *N* ronde (default 2), poin barang + bonus set yang kamu miliki menghasilkan koin
  sebesar *X%* (misalnya 20 poin × 10% = 2 koin). Pecahan koin disimpan untuk pembayaran berikutnya. Barang yang dibeli lebih awal
  jadi ikut membiayai tawaranmu berikutnya, bukan cuma poin diam.

Tips: perhatikan dompet lawan. Kalau semua lawan tinggal sedikit koin, barang bagus bisa didapat murah. Untuk barang minus, posisi
tawaranmu yang menentukan: jangan di ujung, jangan di tengah.

## 8. Rebutan Lahan

**2–8 pemain · bersamaan · `def aksi():`**

- Tiap ronde bagi 100 pasukan ke 5 medan. Setiap medan bernilai 1–5 (nilai ronde ini dan ronde berikutnya terlihat).
- Pasukan terbanyak di sebuah medan mendapat nilainya; seri dibagi rata. Pasukan penuh lagi setiap ronde.
- Alokasi dimulai dari **0 di semua medan**. Isi jumlah per medan (tombol −5/+5), lalu **Kirim alokasi**. **Bagi rata** dan
  **Nol semua** untuk cepat. Waktu habis: alokasi terakhirmu dikirim (sisa pasukan tidak dipakai); belum diubah sama sekali = dibagi rata.

Tidak ada strategi yang selalu menang: semuanya tergantung tebakan alokasi lawan (lihat tabel alokasi ronde lalu).

Opsi kustom: **alokasi lawan rahasia** (setelah ronde hanya penguasa tiap medan yang dibuka), **nilai ronde berikutnya** boleh
disembunyikan, **benteng** (penguasa tunggal ronde lalu dihitung +X% di medan itu), **pasukan menyusut** (pasukan di medan yang kalah
hilang, ditambah bala bantuan tiap ronde), **medan kejutan** (⭐ nilai ganda atau 🌫️ misteri −3 sampai 6 yang baru dibuka setelah ronde).

## 9. Dilema Kas Desa

**2–8 pemain · bersamaan · `def aksi():`**

- Tiap ronde semua dapat 10 koin. Sumbang berapa pun ke kas desa; kas dikali 1,6 lalu dibagi rata ke semua orang.
- **Target gotong royong:** kalau kas ronde itu mencapai target (default 50% dari total pendapatan semua pemain, misalnya 4 pemain → 20 koin),
  **semua** pemain dapat **bonus +10**. Kurang satu koin saja, bonusnya hilang.
- **Ronde terakhir dirahasiakan:** jumlah ronde sebenarnya ±25% dari pengaturan, jadi "khianat di ronde terakhir" berisiko.
- Sumbangan tiap orang terlihat setelah ronde (bisa dimatikan host). Koin terbanyak menang.

Kenapa menyumbang bisa masuk akal: tanpa target, setiap koin yang disumbang hanya kembali 1,6/jumlah pemain, jadi menyumbang 0 selalu
paling untung. Dengan target, kalau kas kurang sedikit, menutup kekurangannya justru menguntungkanmu sendiri (bonusmu lebih besar dari
koin yang kamu keluarkan). Tapi kalau orang lain sudah menutup target, menyumbang lebih lagi kembali rugi. Jadi pertanyaannya: siapa yang
menutup target, dan apakah kamu percaya mereka? Host bisa kembali ke versi klasik dengan target 0 dan akhir tidak dirahasiakan.

Opsi kustom: **pengali kas rahasia** (tiap ronde acak ½×–1½×, dibuka setelah ronde), **sumbangan tertutup**, **fase sanksi** setelah
sumbangan dibuka: **denda** (bayar 1 koin → tabungan orang itu −X) dan **voting usir** (yang dipilih lebih dari separuh pemain lain
tidak bisa menyumbang dan tidak dapat bagian kas maupun bonus di ronde berikutnya), **bencana** (target gagal 2× berturut-turut →
semua kehilangan sekian persen tabungan). Preset *Desa Tegas* menyalakan sanksi dan bencana.

## 10. Angka Dua Pertiga

**2–8 pemain · bersamaan · `def aksi():`**

- Semua menebak angka 0–100. Target = faktor × rata-rata semua tebakan. Yang paling dekat target dapat 1 poin.
- **Faktor rahasia** (default): tiap ronde faktornya acak antara 0,5 dan 1,5 dan baru diumumkan setelah semua menebak.
- **Tebakan kembar gugur** (default): angka yang dipilih dua orang atau lebih tidak bisa menang (tetap dihitung di rata-rata).
- Garis angka menampilkan tebakan semua orang, target, dan faktor ronde lalu; tebakan kembar dicoret.
- Host bisa kembali ke versi klasik: faktor **tetap** ⅔ (atau 0,1–2,0) dan kembar tidak gugur.

Kenapa diubah: di versi klasik tebakan cepat berkumpul di satu titik (0 kalau faktor < 1, batas kalau > 1, tengah kalau = 1) dan permainan
jadi membosankan. Sekarang kamu harus dekat target **dan** berbeda dari orang lain.

Opsi kustom: **acuan median** (target = faktor × median, tidak terpengaruh satu-dua tebakan ekstrem), **poin 3-2-1** untuk tiga tebakan
sah terdekat, **tebakan lawan rahasia** (setelah ronde hanya rata-rata/median, target, dan pemenang yang dibuka), **angka terlarang**
(sekian angka acak diumumkan di awal ronde; tebakan di angka itu gugur).

## 11. Pasar Malam Sepi

**2–12 pemain · bersamaan · `def aksi():`**

- Tiap malam pilih **🎡 Datang** atau **🏠 Di rumah**. Asyik kalau yang datang paling banyak 60% pemain (+1); kalau lebih, sumpek (−1).
  Di rumah = 0.
- Grafik batang menampilkan pengunjung tiap malam dan kapasitas malam itu (garis kuning).
- Opsi kustom: **beberapa tempat** (🎡 Pasar Malam +1, 🎤 Konser +2 dengan kapasitas separuhnya, 🍢 Bazar Kuliner +3 dengan kapasitas
  kecil), **kapasitas berubah** tiap malam (diumumkan sore hari, atau rahasia sampai malam selesai), **hadiah/hukuman**, **malam spesial**
  (🎉 Festival: kapasitas ×1,5 dan hadiah ×2, 🌧️ Hujan: kapasitas separuh), **jumlah pengunjung rahasia** (hanya diumumkan nyaman/sumpek).
- Bot yang semuanya berpikir sama akan datang bersamaan dan rugi bersama. Template **Bergiliran Kursi** memakai nomor kursi (`saya()`)
  supaya tiap malam yang datang pas kapasitas.

## 12. Wordle Mabar

**1–8 pemain · balapan real-time / serentak / bergiliran · `def aksi():`**

- Tebak kata rahasia **5 huruf bahasa Indonesia**: 🟩 huruf & posisi benar, 🟨 huruf ada di posisi lain, ⬜ tidak ada. Satu match berisi
  beberapa kata (default 3); setelah tiap kata, jawabannya dan semua papan dibuka.
- **Balapan** (default): papan masing-masing, real-time. Benar di baris ke-*k* = (maks tebakan + 1 − *k*) poin, plus **+3 / +2 / +1**
  untuk tiga tercepat. **Anti spam:** setiap baris yang terpakai mengurangi poin, dan setelah tebakan salah kamu harus menunggu
  **3 detik** (bisa diatur host) sebelum boleh menebak lagi. Kata yang tidak ada di kamus ditolak tanpa memakan baris.
- **Serentak**: semua menebak satu kata di setiap langkah, bersamaan. **Bergiliran**: satu papan bersama; menebak benar +5, tebakan
  yang membuka huruf hijau baru +1.
- Opsi: papan lawan (warna saja / huruf & warna / tidak terlihat), **mode sulit**, kata di luar kamus (ditolak / memakan baris /
  bebas), **kata licik** (jawaban belum ditentukan dan terus menghindar, gaya Absurdle), jumlah kata, dan maksimal tebakan.
- Mengetik: di HP dipakai **keyboard bawaan HP** (huruf berwarna tetap terlihat sebagai petunjuk); di laptop keyboard biasa atau papan
  huruf di layar. Bisa ditukar dengan tautan di bawah papan. Kata yang sudah lengkap di layar ikut terkirim kalau waktu habis.
- Setelah satu kata selesai, **semua tebakan semua pemain (huruf + warna)** dibuka, dan bisa dilihat lagi di riwayat kata.
- Kamus memakai daftar kata dasar Sastrawi (lisensi MIT, lihat `backend/app/games/data/LISENSI-KATA.txt`); kata jawaban dipilih dari
  daftar kata umum.

## 13. Labirin Mabar

**1–8 pemain · balapan real-time · `def aksi():`**

- Semua mulai dari pojok kiri atas labirin yang sama dan berlomba ke **pintu keluar** 🚪. Setiap pemain bergerak sendiri-sendiri
  secepat mungkin (panah / WASD, atau tombol di layar). **🏃 Lari** menyusuri lorong sampai persimpangan dengan satu tekan.
- Finis ke-1, ke-2, ... dapat 10 / 7 / 5 / 4 / 3 / 2 / 1 poin, koin 🪙 +1. Ada jatah langkah per labirin, dan begitu ada yang finis yang
  lain tinggal punya 30 langkah.
- **Pandangan**: *terang* (seluruh labirin terlihat), *kabut yang diingat* (jalan yang pernah terlihat tetap terbuka di petamu), atau
  *kabut tanpa ingatan* (hanya sekitarmu: harus hafal jalan). Jarak pandang, posisi lawan, dan kompas pintu keluar bisa diatur.
- Kemampuan terbatas yang terlihat **semua pemain**: 📍 **tanda / gambar** (↑ ↓ ← → ✖ ⭐ ❓ 💀) di petakmu, 🧵 **tali** (jejak jalanmu),
  dan 🔦 **suar** (pandangan jauh sebentar). Tanda bisa menolong... atau menyesatkan lawan.
- Opsi kejutan: koin, **jebakan** tersembunyi (−5 jatah langkah dan tertahan 3 detik), **portal** berpasangan, dan jalan pintas.

## 14. Satu! (gaya UNO)

**2–8 pemain · bergiliran · `def aksi():`**

- Habiskan kartu lebih dulu: mainkan kartu yang **sewarna** atau **sama angka/simbolnya**, atau kartu liar. ⊘ lewati, ⇄ balik,
  +2, 🌈 ganti warna, +4. Tekan **📢 SATU!** saat memainkan kartu kedua terakhir (lupa = tarik 2).
- Pemenang ronde mendapat poin dari sisa kartu lawan (angka = nilainya, aksi 20, liar 50). Default 3 ronde.
- Opsi: **tumpuk +2/+4**, ambil sampai dapat, **aturan 7-0** (7 = tukar kartu, 0 = semua tangan berpindah), jumlah kartu lawan rahasia.
- **Kartu power kustom**: host bisa menambah sampai 8 jenis kartu buatan sendiri di pengaturan room. Efeknya ditulis dengan kode
  `def efek():` (subset Python yang sama dengan bot), misalnya `tukar_tangan(pemain_ini(), target())` atau `for n in lawan(): tarik(n, 1)`.
  Ada contoh siap pakai (Tukar Tangan, Hujan Kartu, Putar Tangan, Hadiah, Lompat Dua, Sial Bersama, Main Lagi, Balas Dendam), tombol
  **🧪 Coba** yang menjalankan kartu di meja contoh, dan **📋 Tempel JSON** untuk kartu buatan AI. Panduan menulis kartu (untuk ditempel
  ke AI) ada di tab **Panduan bot** game ini, bagian *Membuat kartu power kustom*.

## 15. Evolusi Hex

**1–6 pemain · bersamaan per giliran · `def aksi():`**

- Peta heksagonal dengan tanah, 🌿 semak (isi tersembunyi), dan 🪨 batu. Setiap pemain punya satu **spesies** yang mulai dengan 2
  makhluk di sarangnya.
- Giliran 0: **desain spesies**, bagi 15 poin ke 👁️ **pandangan** (melihat lurus ke 6 arah, biaya 0,25×nilai energi per giliran),
  🐾 **kelincahan** (langkah per giliran), dan 🦣 **ukuran** (HP & energi maksimal). Biaya per langkah = **(ukuran/5)³ × (kelincahan/5)**,
  jadi makhluk besar sekaligus cepat sangat boros (seperti simulasi evolusi di video).
- Makanan: 🌱 rumput +12, 🍎 buah +25, 🍖 daging +45 (dari makhluk yang mati). Makhluk yang ukurannya **≥ 1,2×** lawan memangsanya.
  Energi habis = kelaparan (HP turun).
- **Beranak** (toggle per makhluk): kalau energinya cukup, makhluk melahirkan anak dengan desain spesies saat ini, kadang
  **bermutasi** ±1. Makhluk diberi nomor otomatis yang bisa diganti namanya di daftar samping.
- Perintah per makhluk: **🧠 naluri** (otomatis), **🎯 tujuan** (klik petak di peta, makhluk jalan sendiri), **🕹️ manual** (pilih langkah
  satu per satu), atau **⏸ diam**. Pasang **🪨 batu** atau **🌵 duri** tersembunyi di sebelah makhlukmu (jatah 3).
- Poin: makanan 1/2/3, memangsa +5, kelahiran +3, +5 per makhluk yang hidup di akhir. Opsi: kabut, rasio memangsa, semak, batu,
  jebakan, peluang mutasi, kelimpahan makanan, dan bangkit setelah punah.

## 16. Juragan Nusantara (gaya Monopoli)

**2–6 pemain · bergiliran · `def aksi():`**

- Papan 40 petak berisi kota-kota Indonesia (Pacitan sampai Jakarta), 4 transportasi, PLN & PDAM, pajak, Kesempatan, dan Dana Umum.
- Lempar dua dadu, beli properti, tagih sewa, bangun rumah & hotel setelah memiliki satu kelompok warna lengkap, gadai/tebus.
  Dadu kembar = lempar lagi; tiga kali kembar = penjara.
- Properti yang tidak dibeli **dilelang tertutup** ke semua pemain (seperti Lelang Rahasia). **Tukar-menukar**: di gilirannya pemain
  boleh menawarkan properti/uang ke pemain lain, yang lalu menerima atau menolak.
- Tidak bisa bayar = rumah dijual & properti digadai otomatis; masih kurang = bangkrut. Menang: pemain terakhir, atau kekayaan bersih
  terbesar setelah batas putaran (default 25).
- Opsi: uang awal, gaji lewat Mulai, batas putaran, lelang, tukar-menukar, jackpot Parkir Bebas, uang lawan rahasia.

## 17. Domino (Gaple & Draw)

**2–6 pemain · bergiliran · `def aksi():`**

- Tempel kartu di **ujung kiri atau kanan** meja; angkanya harus sama dengan ujung itu. **Gaple**: tidak ada yang cocok = lewat.
  **Draw**: ambil dari tumpukan sampai dapat (tumpukan habis baru boleh lewat).
- Ronde selesai saat ada yang kartunya habis, atau meja **buntu** (semua lewat berturut-turut: sisa mata paling sedikit menang).
  Pemenang mendapat jumlah mata sisa kartu lawan (atau semua kena minus sisa matanya sendiri). Ronde pertama dibuka balak tertinggi.
- **Tim 2 lawan 2** (4 pemain), set **balak 6** atau **balak 9**, target poin.
- **Tantangan**: kartu terbuka (semua tangan terlihat), **bonus tutup balak** ×2, **denda tiap lewat**, kartu **0-0 jadi bom**
  (pemain berikutnya ambil 2 kartu / kena denda).

## 18. Ular Mabar

**1–8 pemain · real-time · `def aksi():`**

- Snake multiplayer: semua ular bergerak **bersamaan terus-menerus** (default 6 langkah per detik, bisa 3–12). Belok dengan panah /
  WASD, geser di layar HP, atau tombol panah.
- 🍎 apel +1 (tumbuh 1), ⭐ emas +3 (tumbuh 2), 🤢 busuk −2 (menyusut 2, opsional).
- **Tidak boleh saling timpa**: menabrak badan ular mana pun, tembok, atau tepi = tumbang (−3, bangkit 2 detik lagi; atau keluar ronde).
  Pemilik badan yang ditabrak +2. Adu kepala: keduanya tumbang (atau yang lebih panjang menang).
- Akhir ronde: yang hidup +3, terpanjang +5. Opsi: tepi tembus, rintangan, jumlah buah, bangkai jadi buah, lama ronde.
- Server melangkah sendiri tiap detak; bot berpikir tiap detak dengan batas 4.000 langkah kode.

## 19. Tembak Jitu

**1–12 pemain · real-time · khusus manusia**

- Lingkaran sasaran muncul satu per satu. **Klik / ketuk sedekat mungkin ke tengah**, secepat mungkin. Poin = **cincin (1–10) × 10 ×
  faktor waktu** (1,0 kalau instan, turun proporsional sampai 0,3 di batas waktu). Meleset atau terlambat = 0, satu peluru per sasaran.
- Semua pemain mendapat urutan sasaran yang sama, mulai serentak dengan hitung mundur, dan **waktu reaksi dihitung di browser
  masing-masing** (koneksi lambat tidak merugikan). Server hanya mengirim sasaran yang sedang aktif.
- Kursor bidik dengan pistol mini, tombol **layar penuh**. Kejutan: sasaran bergerak, menyusut, **sandera** (jangan ditembak),
  dan target ganda.

## 20. Hitung Uang

**1–12 pemain · real-time · khusus manusia**

- Segepok uang rupiah (desain fiktif "Bank Mabar") yang sama untuk semua pemain. Ketuk lembar teratas untuk menggesernya ke tumpukan
  "sudah dihitung", lalu **ketik totalnya**. Mode sebar: semua uang disebar di meja.
- Benar pertama +15, kedua +12, ketiga +10, dan seterusnya. Salah −3 dan hukuman tunggu (maksimal 3 kali salah per gepok).
- Tantangan: uang **berantakan**, **terbalik** (sisi belakang), campur **koin**, uang **palsu** (tanpa pita perak, tidak dihitung),
  dan **kupon / uang mainan** (tidak dihitung).

## 21. Tebak Gambar

**2–10 pemain · bergiliran · khusus manusia**

- Setiap pemain mendapat gambar rahasia yang terlihat oleh semua orang **kecuali dirinya sendiri**. Di giliranmu, tanyakan sesuatu
  ("Apakah aku hewan?"): ketik di kolom pertanyaan, atau ucapkan lewat panggilan suara lalu tekan **Tanya lewat suara**.
- Pemain lain menjawab dengan tombol **Ya / Tidak / Mungkin** (atau 5 pilihan). Semua tanya-jawab tercatat di papan.
- Tebak kapan saja di giliranmu (salah ketik satu huruf masih diterima). Benar = menang (yang lebih dulu poinnya lebih besar);
  salah mengurangi kesempatan. Selesai saat semua sudah menebak/kalah, atau saat ada satu pemenang (opsi).
- Gambar: emoji dari 7 kategori bawaan, **isian tambahan** host (emoji + nama + alias), dan **foto yang diunggah host** (diperkecil
  otomatis, disimpan di memori room dan ikut terhapus bersama room). Nama tertentu bisa dibuang dari kategori bawaan.
- **Mode Tulisan pemain (full kustom)**: pilih *Sumber tebakan → Tulisan pemain*. Host mengetik kategori (satu baris = tetap,
  beberapa baris = diacak; satu kategori untuk semua atau acak per pemain). Saat game mulai, tiap pemain menulis 1–3 kata sesuai
  kategorinya (boleh dengan nama lain: `Soekarno | Bung Karno`). Kata dikumpulkan, diacak, lalu dibagikan sehingga tidak ada yang
  mendapat kata tulisannya sendiri dan tidak ada kata kembar. Kartu tampil sebagai tulisan saja. Pemain yang kehabisan waktu tidak
  menyumbang kata; kekurangannya diisi dari kategori bawaan. Di akhir game terlihat siapa penulis tiap kata.

## 22. Robot Tarung

**2–4 pemain · real-time 20 detak/detik · `def aksi():` · tampilan 3D (Three.js)**

- **Garasi**: rakit robot dalam batas berat (default 100 kg): sasis (kotak / baji / kubah), roda & motor (ringan / sedang / kuat),
  baterai (kecil / sedang / besar), armor per sisi (depan, kanan, belakang, kiri; 0–8 tingkat), senjata, dan pembalik badan.
  Pratinjau 3D berputar, 6 contoh rakitan, tombol **Sesuaikan berat**, dan rakitan bisa **disimpan** di browser.
- **Senjata**: spinner horizontal (terkuat, perlu waktu berputar), drum vertikal (melontarkan, tetap 70% saat terbalik), flipper
  (melempar dan membalikkan lawan, bisa membalikkan diri sendiri), palu (menembus armor, 2× untuk lawan terbalik), gergaji (menggerus
  terus), atau tanpa senjata (penyeruduk: tabrakan depan 2× untuk lawan).
- **Kerusakan per komponen**: armor sisi yang terkena menahan dulu; kalau habis, yang rusak rangka dan komponen di baliknya
  (depan → senjata, kiri/kanan → motor sisi itu, belakang → baterai). Baji mengangkat roda lawan, kubah memantulkan pukulan samping.
- **Arena** (9–13 m): lubang di pojok (terbuka setelah 45 detik), gergaji lantai, palu arena, dinding berduri (opsi).
- **Menang**: KO (rangka hancur, jatuh ke lubang, atau tidak bergerak 10 detik), atau nilai juri saat waktu habis (kerusakan 50%,
  agresi 25%, kontrol 25%). Poin: menang ronde +10, KO +3, +1 tiap 10 kerusakan.
- **Kendali**: WASD/panah untuk jalan (gaya tank), Spasi untuk senjata (spinner/gergaji: nyala-mati; flipper/palu: tahan),
  E untuk berdiri lagi. Di HP: joystick kiri + tombol senjata/balik. Kamera **Arena / Dekat / Ikuti**, dan layar penuh.
- Fisika berjalan di server (2D dari atas); browser hanya menggambar 3D dan menginterpolasi gerak. Three.js diunduh hanya saat
  game ini dibuka. Bot: 5 template (drum, gasing, pelempar, godam, buldoser), batas 3.000 langkah kode per detak.

## 23. Susun (Angka & Kata)

**2–4 pemain · bergiliran · bisa lawan bot** (Skor Tertinggi, Banyak Keping, Hemat Kosong; pencari langkahnya
terbatas: kata/persamaan dari rak atau yang menyilang satu keping papan, jadi bot ini lawan latihan, bukan juara turnamen)

Susun keping di papan 15×15 seperti teka-teki silang. Tiap giliran pasang 1 keping atau lebih dalam satu baris/kolom tanpa
celah, menempel keping yang sudah ada (langkah pertama menutupi bintang di tengah). Semua deret yang terbentuk harus sah.

- **Mode Angka (mengikuti A-Math, Thailand)**: setiap deret harus persamaan yang benar, misalnya `3×4=12`, `20=5×4=10+10`,
  `−6=4−10`, `2÷4=4÷8`. Angka 0–9 yang berdempetan jadi satu bilangan (maks. 3 angka, tidak boleh diawali 0); keping 10–20 tidak
  bisa digabung; tanda − boleh di depan bilangan bukan nol; tidak ada + di depan bilangan; dua operator tidak boleh berdampingan;
  kali/bagi dulu; tidak boleh bagi 0; boleh beberapa tanda =. Pecahan dihitung tepat (bisa dimatikan: mode bilangan bulat).
  - **Set resmi 100 keping**: 0–9, 10–20, + − × ÷, keping pilihan +/− dan ×/÷, 11 tanda =, 4 keping kosong. **Set pemula 70
    keping**: angka 0–16 dan 20, tanpa × dan ÷ terpisah.
  - Rak 8 keping; memakai kedelapannya sekaligus **+40**.
- **Mode Kata (bahasa Indonesia)**: setiap deret harus kata di kamus KBBI (singkatan seperti DPR, SMA, KG tidak sah; kata
  2 huruf terbatas pada kata umum seperti *di, ke, ia, ya, oh*, nama huruf, dan not *do re mi*). Kamus **longgar** (bawaan)
  juga menerima bentuk di- (*dimainkan*, *dipergunakan*) dan akhiran -nya/-lah/-kah/-pun/-ku/-mu; kamus **ketat** hanya entri
  KBBI. Sebaran 100 keping huruf Indonesia (tanpa Q dan X, 2 keping kosong). Rak 7; memakai ketujuhnya **+50**.
  - **Mode tantang** (seperti turnamen): kata tidak dicek saat dipasang. Pemain berikutnya boleh menantang: ada kata salah = langkah
    dibatalkan dan penantang lanjut; semua kata sah = penantang kehilangan giliran. Langkah penutup (keping habis) bisa ditantang.
- **Skor**: jumlah nilai keping tiap deret yang terbentuk. Petak oranye (×2) dan biru (×3) melipatgandakan keping baru; petak
  kuning (×2) dan merah (×3) melipatgandakan seluruh deret. Bintang tengah: mode Angka keping ×3, mode Kata kata ×2.
- **Tukar** keping memakan giliran (isi kantong minimal 5 untuk Angka, 7 untuk Kata); **lewat** juga boleh.
- **Selesai** saat kantong kosong dan ada yang menghabiskan kepingnya (Angka: ia dapat 2× nilai sisa lawan; Kata: ia dapat nilai sisa
  lawan dan lawan dikurangi nilai sisanya sendiri), atau semua pemain lewat/tukar 3 kali berturut-turut (semua dikurangi nilai sisa).
- **Pengaturan**: main tim 2 lawan 2 (4 pemain), **papan acak** (petak bonus diacak, tetap simetris), **misi giliran** (misalnya
  "pakai ÷: +10", "kata 6 huruf atau lebih: +10"). Preset: Bilangan bulat, Turnamen kata, Turnamen A-Math, Pesta.
- **Mahir+** (aturan, mode Angka, tidak resmi): kantong ditambah keping `^` (pangkat, nilai 3), `√` (akar kuadrat, nilai 3),
  `(` dan `)` (nilai 2), 3 keping masing-masing (set pemula: 2). Pangkat dihitung dari kanan (`2^3^2 = 2^9`), lebih dulu dari
  kali/bagi; `−2^2 = −4`. Akar harus menghasilkan bilangan tepat (`√16`, `√(9÷4)`), pangkat harus bilangan bulat (maks. 40),
  tidak ada kali tersembunyi (`2(3)`, `2√4` tidak sah), dan tanda − di depan hanya di awal ruas atau setelah kurung buka.
  Keping kosong juga bisa jadi simbol ini. Di laptop: ketik `^`, `(`, `)`, dan `v` untuk √.
- **Jam catur** (aturan, 0 = mati): tiap pemain punya bank waktu untuk seluruh game (turnamen: 22 menit), menggantikan batas
  waktu per giliran. Hitung mundur giliran memakai bank pemain itu; sisa bank semua pemain tampil di papan skor. Bank habis:
  setiap giliran berikutnya hanya 30 detik, dan setiap menit (atau bagiannya) lewat waktu **−10 poin** di akhir game.
- **Tampilan**: ketuk keping lalu ketuk petak (keping kosong dan keping pilihan memunculkan pemilih simbol), atau di laptop klik
  petak lalu ketik (klik lagi untuk ganti arah, Enter kirim, Backspace mundur, Esc tarik semua). Sebelum dikirim, setiap deret
  ditampilkan dengan ✓/✗ beserta alasannya dan skornya. Panel **sisa keping** menghitung keping yang belum terlihat olehmu.

## 24. Undercover

Game tebak kata sosial untuk 3–12 orang (khusus manusia), paling seru sambil voice call atau kumpul langsung.

- **Peran**: **Normal** (paling banyak) dapat kata yang sama; **Impostor** dapat kata yang mirip tapi beda (*kopi* vs *teh*);
  **Mr. White** tidak dapat kata sama sekali. Bawaan: Normal dan Impostor tidak diberi tahu perannya, hanya katanya (bisa
  dinyalakan di pengaturan). Mr. White selalu tahu. Jumlah tiap peran ditampilkan; Mr. White dikurangi otomatis kalau pemain
  terlalu sedikit (Normal harus lebih banyak dari Impostor + Mr. White).
- **Ronde**: bergiliran tiap pemain memberi **satu petunjuk** (diketik di layar, atau mode lisan: diucapkan lalu tekan Selesai).
  Petunjuk tidak boleh memuat kata rahasianya sendiri. **Mr. White tidak pernah giliran pertama.** Lalu semua vote siapa yang
  dikeluarkan; suara terbanyak keluar dan perannya diumumkan (bisa dirahasiakan sampai akhir).
- **Seri**: bawaan, pemain yang seri memberi 1 petunjuk tambahan lalu vote ulang di antara mereka (masih seri = tidak ada yang
  keluar). Bisa diganti: diundi, atau langsung tidak ada yang keluar.
- **Mr. White ke-vote keluar**: ia menebak kata Normal (salah ketik 1 huruf masih diterima, bisa dimatikan). Benar = Mr. White
  langsung menang.
- **Menang**: Normal kalau semua Impostor dan Mr. White sudah keluar; Impostor & Mr. White kalau Normal tinggal 1 orang (atau
  sampai batas ronde). Poin: tiap Normal 2 (termasuk yang sudah keluar), Mr. White 6, Impostor 10 (hanya yang bertahan).
- **Kata**: 128 pasangan bawaan (makanan, hewan, tempat, benda, kegiatan) atau diketik host (`kata A / kata B` per baris).

## 25. Buka Tirai

Pesta kuis ala acara TV *Super Deal* untuk 2–10 orang (bisa lawan bot: Main Aman, Hitung Nilai, Nekat). Nilai hadiah terbanyak menang.

- **Pilih tirai**: tiap ronde semua pemain diam-diam memilih satu tirai (jumlah tirai = pemain + 1, 3–6). Isinya hadiah besar
  (motor, umrah, emas, kadang **mobil**), hadiah sedang/kecil, atau **ZONK** (pisang, sandal jepit, ember, ...). Daftar hadiah
  ronde itu ditampilkan tanpa letaknya. Tirai yang dipilih beberapa orang isinya **dibagi rata**.
- **Host mengintip**: satu tirai yang tidak dipilih siapa pun dibuka dulu.
- **Tawaran**: tiap pemain ditawari **amplop** berisi uang pasti (dihitung dari rata-rata hadiah yang belum terbuka, kadang murah
  hati, kadang pelit) atau **kotak misteri** (bisa zonk, bisa hadiah besar). Teman setirai yang mengambil amplop membuat isi
  tirai jadi milik yang bertahan.
- **Super Deal** (akhir game): boleh pertaruhkan semua hadiah di 1 dari 3 tirai: **×2**, **tetap**, atau **hangus**.
- **Pengaturan**: jumlah ronde, jumlah tirai, tawaran amplop, kotak misteri, intip host, daftar hadiah, Super Deal.
  Preset **Nekat**: tanpa tawaran dan tanpa info, murni keberuntungan.

## 26. Dadu Bohong

Game gertakan ala *Liar's Dice / Perudo* untuk 2–8 orang (bisa lawan bot: Hitung Peluang, Jujur, Penggertak). Pemain terakhir yang masih punya dadu menang.

- **Ronde**: semua dadu dikocok; kamu hanya melihat dadumu sendiri. Bergiliran menawar **"minimal N dadu angka F di meja"**
  (dihitung dari dadu semua pemain). Tawaran berikutnya harus lebih tinggi: jumlah lebih banyak, atau jumlah sama dengan
  angka lebih besar.
- **BOHONG!**: daripada menaikkan, tuduh tawaran terakhir. Semua dadu dibuka; kalau jumlahnya kurang, penawar kehilangan
  1 dadu, kalau cukup, penuduh yang kehilangan 1 dadu. Yang kalah memulai ronde berikutnya; dadu habis = keluar.
- **Joker** (bawaan): angka 1 ikut dihitung sebagai angka apa pun. Menawar angka 1 cukup setengah jumlahnya (dibulatkan ke
  atas), kembali dari angka 1 harus 2× + 1, dan tawaran pembuka tidak boleh angka 1.
- **TEPAT** (bawaan): tebak tawaran terakhir pas jumlahnya. Benar = dadumu +1 (maks. jumlah awal), salah = −1.
- **Pengaturan**: dadu tiap pemain (2–6), joker, TEPAT, tampilkan jumlah dadu tiap pemain.

## 27. Kudeta

Game gertakan ala *Coup* untuk 2–6 orang (bisa lawan bot: Jujur, Pembohong, Penantang). Tiap pemain memegang **2 kartu peran rahasia**; kehilangan kartu
berarti kartunya dibuka, dua-duanya terbuka = keluar. Pemain terakhir menang.

- **Aksi umum**: Pendapatan +1 koin, Bantuan asing +2 (bisa diblok), **Kudeta** bayar 7 (lawan kehilangan 1 kartu, wajib
  kalau koinmu 10+).
- **Aksi peran** (boleh mengaku peran yang tidak kamu punya!): Bendahara **Pajak** +3 dan memblok bantuan asing ·
  Pembunuh **Bunuh** bayar 3 (diblok Permaisuri) · Panglima **Rampas** 2 koin (diblok Panglima atau Duta) · Duta **Tukar**
  kartu dengan tumpukan.
- **Tantang**: siapa pun boleh menantang pengakuan peran, baik aksi maupun blok. Yang ketahuan bohong kehilangan 1 kartu
  dan aksinya batal; kalau ternyata jujur, penantang yang kehilangan kartu dan kartu yang ditunjukkan dikocok ganti.
- Dek berisi 3 kartu tiap peran. **Pengaturan**: koin awal (bawaan 2).

## 28. Sandi Kata

Game tebak kata beregu ala *Codenames* untuk 4–12 orang (khusus manusia): **Tim Merah** lawan **Tim Biru**.

- **Papan** 5×5 kata: 9 milik tim yang mulai, 8 milik tim lain, 7 netral, 1 **BOM**. Tiap tim punya satu **pemberi sandi**
  (acak) yang melihat warna semua kata.
- **Giliran**: pemberi sandi mengetik **satu kata + angka** (misalnya `laut 2`; tidak boleh kata di papan atau bagiannya).
  Penebak memilih kata; kalau penebak lebih dari satu, pilihan terbanyak yang dipakai (seri: pilihan pemain di kursi paling
  awal). Boleh menebak sampai angka + 1 kali atau berhenti kapan saja.
- Kata tim sendiri = lanjut; netral atau milik lawan = giliran pindah; **BOM** = timmu langsung kalah. Tim yang lebih dulu
  membuka semua katanya menang.
- Pemberi sandi yang kehabisan waktu dianggap lewat. Kalau 4 giliran berturut-turut lewat, game dihentikan dan tim dengan
  sisa kata lebih sedikit menang.
- **Pengaturan**: pembagian tim (selang-seling kursi atau acak), sumber kata (320 kata bawaan atau daftar dari host), boleh
  menebak 1 kata lebih dari angka sandi.

## 29. Rebutan Lauk

Draft kartu makanan ala *Sushi Go* untuk 2–8 orang (bisa lawan bot: Serakah, Perencana, Kolektor Set). Skor terbanyak setelah 3 ronde menang.

- **Tiap giliran** semua pemain diam-diam mengambil 1 kartu dari tangannya, lalu tangan dioper ke tetangga (ronde ganjil ke
  kanan, genap ke kiri). Ronde selesai saat tangan habis. Jumlah kartu menyesuaikan jumlah pemain dan ronde.
- **Nilai**: 🍗 Ayam 3 · 🐟 Ikan 2 · 🍳 Telur 1 · 🌶️ Sambal: lauk berikutnya ×3 · 🟫 Tempe: tiap 2 = 5 · 🍢 Sate: tiap 3 = 10 ·
  🥟 Bakwan: 1/2/3/4/5+ kartu = 1/3/6/10/15.
- 🍘 **Kerupuk** (×1–×3): tiap ronde, ikon terbanyak +6, kedua +3 (seri dibagi). 🍧 **Es campur** disimpan sampai akhir:
  terbanyak +6, paling sedikit −6 (tanpa minus kalau 2 pemain).
- **Pengaturan**: jumlah ronde (1–5), lihat isi tangan yang akan dioper kepadamu.

## 30. Adu Pagar

Balapan taktik ala *Quoridor* untuk 2–4 orang (bisa lawan bot: Pelari, Penghadang, Seimbang) di papan 9×9. Yang pertama mencapai sisi seberang menang.

- **Tiap giliran** pilih satu: **melangkah** 1 kotak (boleh **melompati** bidak lawan; kalau di belakangnya pagar atau tepi
  papan, boleh serong ke sampingnya), atau **memasang pagar** sepanjang 2 kotak, mendatar atau tegak.
- Pagar tidak boleh bertumpuk atau bersilangan, dan **setiap pemain harus tetap punya jalan** ke tujuannya (dicek server:
  pagar yang menutup jalan ditolak).
- Pagar tiap pemain: bawaan 10 (2 pemain), 7 (3 pemain), 5 (4 pemain); bisa diatur 1–20.
- Waktu habis = bidak otomatis melangkah di jalur terpendek. Game dihentikan setelah 400 langkah (yang paling dekat tujuan
  menang).

## 31. Dewan Rahasia

Game deduksi sosial untuk 5–10 orang (bot bisa menggenapi kursi: Setia, Waspada, Licik), **diadaptasi dari *Secret Hitler*** karya Goat, Wolf & Cabbage
(lisensi [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)) dengan tema netral: **Warga Jujur** melawan
**Sindikat** yang dipimpin **Bos** yang menyamar. Karena lisensinya, game ini tidak boleh dipakai untuk tujuan komersial.

- **Peran rahasia**: anggota Sindikat saling kenal dan tahu siapa Bosnya; Bos hanya kenal anak buahnya di game 5–6 pemain.
- **Tiap ronde**: **Ketua** (bergiliran) mencalonkan **Wakil**; wakil terpilih terakhir tidak boleh dicalonkan, begitu
  juga ketua terakhir kalau pemain yang tersisa lebih dari 5. Semua memilih Ya/Tidak; gagal 3 kali berturut-turut = kebijakan teratas langsung
  disahkan.
- **Sidang**: ketua mengambil 3 kartu kebijakan, membuang 1, menyerahkan 2 ke wakil; wakil membuang 1 dan mengesahkan sisanya.
  Isinya rahasia, jadi boleh berbohong soal kartu yang didapat!
- **Kuasa** dari kebijakan **Korup** (tergantung jumlah pemain): intip 3 kartu teratas, selidiki kesetiaan, tunjuk ketua
  berikutnya, penjarakan pemain. Setelah 5 kebijakan korup, wakil boleh mengusulkan **veto**.
- **Menang**: Warga Jujur dengan 5 kebijakan **Bersih** atau memenjarakan Bos; Sindikat dengan 6 kebijakan Korup atau Bos
  terpilih jadi wakil setelah 3 kebijakan korup.

## 32. Blok Wilayah

Game wilayah ala *Blokus* untuk 2–4 orang (bisa lawan bot: Besar Dulu, Penghadang, Ekspansi). Kotak terpasang terbanyak menang.

- Tiap pemain punya **21 keping** poliomino (1–5 kotak, total 89). Bergiliran memasang 1 keping; keping bisa **diputar** dan
  **dibalik**; ketuk papan untuk pratinjau (merah = tidak sah), ketuk lagi untuk memasang.
- Keping pertama menutupi **titik awal** (2 pemain: titik bertanda di papan 14×14; 3–4 pemain: sudut papan 20×20).
- Keping berikutnya harus menyentuh kepingmu sendiri **hanya di sudut**, tidak boleh bersisian dengan kepingmu sendiri.
  Bersisian dengan keping lawan boleh.
- Tidak bisa memasang lagi? Tekan **Selesai**. Skor = kotak terpasang, +15 kalau semua keping terpasang, +5 lagi kalau keping
  terakhir adalah keping 1 kotak.

## 33. Saham Gorengan

Game saham ala *Acquire* untuk 2–6 orang (bisa lawan bot: Investor, Pendiri, Hemat). Uang terbanyak di akhir game menang.

- **Giliranmu**: pasang 1 petak dari tangan di papan 12×9 → beli sampai 3 saham perusahaan yang sudah berdiri → ambil petak
  baru.
- Petak yang menyambung ke petak lepas **mendirikan** perusahaan (pendiri dapat 1 saham gratis); petak yang menyambung ke
  satu perusahaan **membesarkannya** dan menaikkan harga sahamnya.
- **Pencaplokan**: petak yang menyambungkan beberapa perusahaan membuat yang terbesar bertahan. Pemegang saham terbanyak
  perusahaan yang bubar dapat bonus **10× harga**, kedua **5×**; lalu tiap pemegang memilih jual, tukar 2:1, atau simpan.
- Perusahaan 11+ petak **aman** dari pencaplokan. Saat ada perusahaan 41+ petak atau semuanya aman, pemain yang sedang
  giliran boleh **mengakhiri game**.
- 7 perusahaan dalam 3 kelas harga (Tahu Bulat & Cireng murah; Bakwan, Pisang Molen & Risol sedang; Lumpia & Martabak mahal).
- **Pengaturan**: modal awal (bawaan 6000), rahasiakan saham & uang pemain lain.

## 34. Pulau Rempah

Game membangun & berdagang ala *Catan* untuk 2–4 orang (bisa lawan bot: Pembangun, Kota Dulu, Penjelajah). Yang pertama mencapai **10 poin** menang (bisa
diatur 5–15).

- **Poin**: desa 1, kota 2, jalan terpanjang (5+) 2, pasukan terbesar (3+ ksatria) 2, kartu poin 1.
- **Awal**: tiap pemain memasang 2 desa + 2 jalan (urutan maju lalu mundur); desa kedua langsung memberi bahan.
- **Giliran**: lempar 2 dadu, heksagon bernomor itu memberi bahan (🌲 kayu, 🧱 bata, 🌿 rempah, 🌾 padi, ⛰️ bijih) ke desa (1)
  dan kota (2) di sudutnya. Lalu bangun jalan / desa / kota / kartu, tukar ke bank 4:1 (pelabuhan 3:1 atau 2:1), atau
  **tawarkan tukar ke pemain lain**.
- **Tawaran antarpemain**: negosiasinya lewat Discord; di game, pemain lain menerima atau menolak tawaranmu. Kalau beberapa
  orang menerima, yang paling dekat urutan gilirannya yang dapat.
- **Angka 7**: pemain dengan lebih dari 7 kartu **otomatis** membuang separuhnya (dari bahan yang paling banyak); pelempar
  memindahkan **perampok** dan mencuri 1 kartu.
- **Kartu**: Ksatria, Bangun 2 jalan, Panen raya, Monopoli, Poin.

## 35. Diplomasi Nusantara

Game perang tanpa dadu ala *Diplomacy* untuk 2–7 orang (bisa lawan bot tanpa negosiasi: Ekspansi, Bertahan, Penyerang). Tiap pemain memimpin satu kerajaan (Majapahit,
Sriwijaya, Gowa, Kutai, Ternate, Aceh, Mataram, diundi) di peta 43 wilayah dengan 23 **pusat logistik** ★.

- **Tujuan**: kuasai mayoritas pusat logistik (12 dari 23), atau terbanyak saat batas tahun (bawaan 8 tahun, bisa 2–30).
- **Unit**: pasukan (**P**) di darat & pantai, kapal (**K**) di laut & pantai. Pasukan menyeberang antarpulau lewat **selat**
  (garis titik-titik di peta).
- **Tiap musim semua menulis perintah serentak**: ketuk unit → **Tahan**, **Gerak** ke wilayah tetangga (tujuan sah menyala),
  atau **Dukung** unit lain (milik siapa pun) yang bergerak atau bertahan. Unit tanpa perintah bertahan.
- **Penyelesaian**: kekuatan = 1 + dukungan sah; yang terkuat masuk, kekuatan sama = semua terpental. Dukungan **putus**
  kalau pendukungnya diserang dari wilayah lain. Unit sendiri tidak bisa mengusir unit sendiri. Unit yang terusir **bubar**.
- **Akhir Musim Timur**: pusat logistik jadi milik yang menempatinya; unit disesuaikan dengan jumlah pusat (bangun di pusat
  asal yang kosong, atau bubarkan unit).
- Waktu menulis perintah 180 detik per musim. **Negosiasi, aliansi, dan pengkhianatan lewat Discord.**
- **Penyederhanaan** dari aturan Diplomacy: tidak ada konvoi (diganti selat), unit yang terusir langsung bubar (tanpa fase
  mundur), dan tidak ada pantai ganda.

## 36. Rasa Waktu

Game "rasa waktu" untuk 1–12 orang (khusus manusia): tekan dua kali dengan jarak waktu **sepersis mungkin** dengan
target, **tanpa melihat jam**.

- **Cara menekan**: tekan **MULAI** (tombol besar di layar, **Spasi**, atau **Enter**), hitung dalam hati, tekan lagi untuk
  **BERHENTI**. Klik di luar tombol tidak dihitung. Durasi diukur di browser masing-masing, jadi koneksi lambat tidak
  berpengaruh. Selama menghitung tidak ada angka/jam di layar pemain; bar sisa waktu room juga disembunyikan.
- **Asal target**: **tetap** (mis. 5 detik), **acak** dalam rentang, **ditentukan pemain** (bergiliran mengetik angka),
  atau **tiru waktu**: tiap peserta merekam durasi sesukanya (juga tanpa angka), lalu meniru rekaman peserta lain setelah
  melihat **lampu** menyala sepanjang rekaman itu sekali (ada bunyi bip). Mode tiru dinilai dengan selisih **persen**.
- **Format**:
  - **Semua lawan semua**: tiap ronde yang terdekat dapat 10 / 7 / 5 / 4 / 3 / 2 / 1 poin.
  - **1 lawan 1 bergiliran**: tiap babak semua dipasangkan dengan lawan sepadan (sistem Swiss, sebisa mungkin tidak
    bertemu dua kali); duel dimainkan satu per satu sementara yang lain **menonton** langsung. Menang duel = 1 poin;
    jumlah ganjil = satu pemain bye (+1).
  - **Tim lawan tim** (2–4 tim): rata-rata selisih anggota; tim terbaik tiap ronde dapat poin terbanyak.
  - **Turnamen gugur**: bagan duel dengan bye otomatis; yang kalah menonton sampai final.
  - Duel memakai 1 ronde, best of 3 (bawaan), atau best of 5; ronde seri tidak dihitung.
- **Bonus**: selisih di bawah 0,1 detik (tiru: di bawah 3%) = **Jitu +3**. Tiru di semua lawan semua: kalau peniru
  rekamanmu meleset ≥ 20%, kamu +2.
- **Pengaturan lain**: tidak boleh lewat (melebihi target = 0 poin), penonton melihat timer berjalan (bisa dimatikan supaya
  tidak ada yang membisiki hitungan di Discord), bunyi bip lampu tiru, **mode gangguan** (angka palsu & kedipan acak di
  layar saat menghitung). Preset **Detik Jitu** dan **Kacau**.

## 37. Nekat 7

Gaya *Flip 7*, 2–12 pemain, boleh bot. Kartu dibuka satu per satu; berani ambil lagi atau berhenti?

- **Dek 94 kartu**: kartu angka **0–12** (jumlah salinan = nilainya; angka 0 satu kartu), pengubah **+2, +4, +6, +8, +10, ×2**
  (masing-masing satu), kartu aksi **Beku**, **Ambil Tiga**, **Nyawa Kedua** (masing-masing tiga). Pengubah dan kartu aksi bisa
  dimatikan (preset **Polos**).
- Awal ronde tiap pemain dapat 1 kartu terbuka (mulai dari pembagi; pembagi bergilir tiap ronde). Lalu tiap **putaran semua pemain
  aktif memilih bersamaan**: **🎴 Ambil** (dapat 1 kartu, dibagikan urut kursi mulai pembagi) atau **✋ Berhenti** (mengamankan
  poin ronde ini). Timer 20 detik; waktu habis = Berhenti.
- **Angka kembar → hangus** (poin ronde 0), kecuali punya **Nyawa Kedua**: nyawa dan kartu kembar itu dibuang.
- **7 angka berbeda** → bonus **+15** dan ronde langsung selesai untuk semua (pemain lain mengamankan poinnya, kecuali yang hangus).
- **Kartu aksi**: penerimanya memilih sasaran (pemain yang masih aktif, boleh diri sendiri). **Beku**: sasaran langsung berhenti.
  **Ambil Tiga**: sasaran menerima 3 kartu beruntun (berhenti lebih awal kalau hangus atau 7 angka); kartu aksi yang keluar di
  tengahnya diselesaikan setelah ketiganya (dibuang kalau sasaran hangus). **Nyawa Kedua**: dipegang sendiri (maks 1); kalau sudah
  punya, harus diberikan ke pemain aktif lain yang belum punya, atau dibuang kalau tidak ada. Kalau sasaran sahnya cuma satu,
  kartu aksi dijalankan otomatis. Kartu aksi yang keluar saat pembagian awal diselesaikan setelah semua pemain mendapat kartu pertama.
- **Poin ronde** = jumlah angka (×2 kalau punya ×2) + pengubah tambah. Game selesai di akhir ronde ketika ada total ≥ **target**
  (100/200/300, bawaan 200). Seri: lebih banyak ronde 7 angka, lalu lebih sedikit hangus.
- Dek tidak dikocok ulang tiap ronde; kartu di meja masuk tumpukan buang di akhir ronde. Dek habis → tumpukan buang dikocok jadi dek
  baru (kartu yang sedang di meja tidak ikut). Panel **Sisa di dek** menunjukkan isi dek (bukan urutannya).
- Opsi **Tampilkan peluang hangus** (bawaan mati, preset **Belajar**): tiap pemain melihat persen peluang kartu berikutnya membuatnya
  hangus. Bot selalu bisa menghitungnya lewat `peluang_hangus()`.
- Template bot: **Hati-hati** (berhenti di 20 poin / peluang 20%), **Nekat** (35 / 35%), **Pengejar** (makin nekat kalau tertinggal
  ≥ 50 poin).

## 38. Ludo & Ular Tangga

Dua game papan klasik dalam satu game, 2–6 pemain, boleh bot. Pilih **Mode** di pengaturan.

**Ludo**
- Papan **silang 4 lengan** untuk 2–4 pemain, papan **heksagon 6 lengan** untuk 5–6 pemain (opsi: selalu heksagon). Warna: merah,
  hijau, kuning, biru, ungu, oranye. Papan diputar supaya warnamu ada di bawah.
- Tekan **🎲 Lempar**, lalu klik bidak yang berdenyut (petak tujuannya ditandai). Langkah sah cuma satu → bidak jalan sendiri;
  tidak ada langkah sah → giliran lewat. Timer 20 detik: waktu habis = dadu dilempar dan langkah bawaan dijalankan.
- Aturan bawaan (semua bisa diubah): keluar kandang hanya dengan **6**; dapat 6 → lempar lagi; **tiga kali 6** berturut-turut → giliran
  hangus; **petak aman** = petak start (▶) dan bintang (⭐, 8 petak setelah start); masuk rumah **harus pas**; makan bidak lawan →
  lempar lagi; bidak masuk rumah → lempar lagi.
- **Makan**: mendarat di petak yang tidak aman dan berisi bidak lawan → semua bidak lawan di petak itu pulang ke kandang. Bidak
  sendiri boleh menumpuk.
- 2–4 bidak per pemain (bawaan 4). Bawaannya game selesai begitu ada juara 1 dan sisanya diurutkan dari kemajuan bidak (opsi: lanjut
  sampai semua selesai). Opsi **dadu dilempar otomatis** (preset **Kilat**); preset **Santai** mematikan aturan pas dan tiga kali 6.
- Template bot: **Pemburu** (makan > keluar kandang > petak aman > bidak terdepan), **Aman** (menjauhi bidak lawan di belakang),
  **Pelari** (majukan bidak terdepan).

**Ular Tangga**
- Papan 10×10 dengan 8 ular + 8 tangga **acak tiap game** dari seed (opsi papan tetap). Ujung ular/tangga tidak pernah di petak 1
  atau 100, tidak berantai, dan selalu beda baris.
- Lempar dadu, bidak jalan otomatis. Yang pertama sampai **petak 100** menang (bawaan harus pas; kalau lebih, bidak diam). Opsi dapat
  6 lempar lagi.

## 39. Coret Berantai

Gaya *Gartic Phone*, 4–12 pemain, khusus manusia: telepon berantai pakai gambar.

- **Langkah 1** semua menulis kalimat (40 detik). Lalu bergantian: **menggambar** kalimat orang lain (90 detik), **menebak** isi gambar
  orang lain (40 detik), menggambar lagi, dan seterusnya. Jumlah langkah bawaan = jumlah pemain (bisa setengah atau angka tetap);
  waktu tiap jenis langkah bisa diatur. Rotasi diatur supaya kamu tidak pernah mendapat rantaimu sendiri.
- Waktu habis → tulisan/coretan yang sedang di layar terkirim apa adanya. Kalimat awal kosong → diganti kalimat acak dari bank;
  tebakan kosong → "(tidak menebak)".
- Akhir: **album** per rantai. Tiap pemain memberi **❤️** ke maksimal 3 hasil milik orang lain (bisa diatur). Jumlah ❤️ yang diterima =
  skor dan masuk klasemen sesi.
- **Kanvas**: 14 warna, 3 ketebalan, penghapus, **ember isi**, undo (juga Ctrl+Z), hapus semua. Bisa digambar dengan jari di HP.

## 40. Tebak Coretan

Gaya *skribbl.io*, 2–12 pemain, khusus manusia. Bedanya dengan Tebak Gambar: di sini ada orang yang benar-benar menggambar.

- Tiap giliran satu **penggambar** memilih 1 dari 3 kata (15 detik; waktu habis = kata pertama), lalu menggambar selama 80 detik.
  Yang lain mengetik tebakan sebanyak-banyaknya.
- Panjang kata (dan spasi) terlihat sejak awal. **Huruf petunjuk**: satu huruf terbuka di 50% waktu dan satu lagi di 75% (bisa dimatikan).
- Tebakan **salah terlihat semua**; tebakan **hampir benar** (beda 1 huruf, kata ≥ 4 huruf) hanya memberi tanda "hampir!" ke penebaknya;
  tebakan **benar** tidak ditampilkan isinya, hanya "Budi menebak!". Yang sudah benar ikut melihat katanya.
- **Poin**: penebak benar mendapat `50 + 250 × sisa waktu / total waktu`; penggambar +40 untuk tiap penebak yang benar. Semua sudah
  benar → giliran selesai lebih awal. Kata diperlihatkan 5 detik di akhir giliran.
- Tiap pemain jadi penggambar **2 kali** (1–3). Bank ±470 kata benda/kerja yang mudah digambar + **kata kustom** host (satu per baris;
  opsi hanya kata kustom). Kanvasnya sama dengan Coret Berantai. Galeri semua gambar muncul di hasil akhir.
- Game berdetak (0,3 detik per langkah, server yang menghitung waktu), jadi gambar tampil hampir langsung di layar penebak.

## 41. Jinakkan Bom

Gaya *Bomb Busters*, 2–5 pemain, **kerja sama**, bot boleh jadi rekan tim (Perkiraan, Ikut Saran, Dari Pinggir). Semua pemain menang atau kalah bersama; hasilnya tidak masuk
liga, dan di klasemen sesi menang = semua dapat poin juara.

- **Kabel**: biru bernilai 1–12 (masing-masing 4), plus kuning (nilai x,1) dan merah (nilai x,5) sesuai **tingkat**: Latihan (0
  kuning, 0 merah, 8 kesalahan), Normal (2, 1, 6), Sulit (4, 2, 5), Neraka (4, 3, 4). Semua kabel dibagi rata (sisanya ke pemain
  pertama); rak tiap pemain **urut naik** dan hanya terlihat oleh pemiliknya.
- **Awal**: semua serentak memasang 1 **token info** di salah satu kabel birunya (30 detik; waktu habis = kabel biru paling kiri).
- **Giliran** urut kursi: **Potong Berdua** (ketuk kabel teman, pilih nilai yang kamu punya; kabel kuning disebut "kuning"),
  **Potong Sendiri** (semua sisa kabel bernilai itu ada di rakmu), atau **Buka Merah** (sisa kabelmu tinggal merah).
- Benar → kedua kabel terpotong dan nilainya terbuka. Salah → **detonator +1** dan nilai asli kabel teman itu terbuka sebagai
  token info. Menunjuk kabel **merah** → bom langsung meledak. Pemain yang semua kabelnya terpotong dilewati.
- **Menang**: semua kabel biru dan kuning terpotong. **Kalah**: detonator penuh atau kabel merah terpotong.
- Aturan kehormatan: jangan menyebut nilai kabelmu sendiri di Discord.

## 42. Ikut Arus

Gaya *Herd Mentality*, 3–20 pemain, khusus manusia. Tujuannya menjawab **sama seperti kebanyakan orang**.

- Tiap ronde satu pertanyaan ("Sebut buah yang paling enak") dari bank ±200 pertanyaan atau pertanyaan kustom host (sumber: bank /
  kustom / campur). Semua menjawab bersamaan (30 detik, maksimal 30 huruf); jawaban kosong = tidak ikut ronde itu.
- Jawaban dikelompokkan otomatis (huruf besar/kecil & tanda baca diabaikan). **Juri ronde** (kursi bergiliran) boleh menggabung
  kelompok yang maknanya sama atau memisahkan jawaban, lalu menekan **Selesai** (waktu per aksi bisa diatur, bawaan 45 detik).
- **Kelompok terbesar** (harus satu-satunya yang terbesar, minimal 2 orang) → anggotanya +1. Seri → tidak ada poin.
- 🐐 **Kambing Belang**: kalau tepat satu orang jawabannya beda sendiri, kambing pindah ke orang itu; kalau tidak, kambing tetap.
- **Menang**: pertama mencapai **8 poin** (5–15) dan tidak memegang kambing, dicek di akhir ronde. Pengaman: maksimal 20 ronde.

## 43. Serigala Semalam

Gaya *One Night Ultimate Werewolf*, 3–10 pemain, khusus manusia. Diskusi dan saling tuduh lewat Discord.

- Kartu = jumlah pemain + 3 (3 di tengah). Set peran otomatis: Serigala ×2 (bisa 1), Peramal, Pencuri, Pembuat Onar, + Pemabuk
  (mulai 5 pemain), Insomnia (6), Kaki Tangan (7), Badut (8), sisanya Warga. Tiap peran tambahan bisa dipaksa ada/tidak.
- **Malam** (30 detik): semua menekan sesuatu (peran tanpa aksi menekan *Tidur*) supaya waktu menekan tidak membocorkan peran.
  Urutan penyelesaian: Serigala (saling kenal; serigala tunggal mengintip 1 kartu tengah) → Kaki Tangan (tahu serigala) → Peramal
  (lihat 1 pemain atau 2 kartu tengah) → Pencuri (tukar & lihat kartu baru) → Pembuat Onar (tukar dua pemain lain) → Pemabuk
  (tukar dengan kartu tengah tanpa melihat) → Insomnia (lihat kartu akhir). Waktu habis: Peramal melihat tengah 1–2, Pencuri &
  Pembuat Onar tidak menukar, Pemabuk menukar tengah 1, serigala tunggal mengintip tengah 1.
- **Siang**: diskusi (bawaan 4 menit); kalau semua menekan *Siap voting*, langsung voting. **Voting** serentak 30 detik, bukan diri
  sendiri, boleh abstain. Suara terbanyak dengan minimal 2 suara mati; seri = semua yang seri mati.
- **Menang** dari kartu **akhir**: Warga (ada serigala mati, atau tidak ada serigala di pemain dan tidak ada yang mati); Tim serigala
  (ada serigala di pemain, tidak ada serigala mati, Badut tidak mati); Badut (dia mati); Kaki Tangan tanpa serigala di pemain
  (orang lain mati).
- Bawaan **3 malam**; kartu dikocok ulang tiap malam, anggota tim pemenang +1 poin. Setelah voting tabel kartu awal → akhir dan
  urutan tukar dibuka.

## 44. Kartu Remi Nusantara

Tiga permainan kartu remi dalam satu game; pilih lewat pengaturan **Permainan**. Bisa lawan bot (templat Hemat, Banting,
Kumpul Jenis, Buang Tinggi). Kartu memakai kode yang sama dengan Poker (`"Th"` = 10♥).

**Capsa Banting** (2–4 pemain; room menolak mulai kalau lebih dari 4)
- 4 pemain 13 kartu; 3 pemain 17 kartu + sisa 1 ke pemegang kartu terkecil; 2 pemain 13 kartu (sisanya tidak dipakai).
- Urutan 3 < … < A < 2 dan ♦ < ♣ < ♥ < ♠. Pemegang kartu terkecil (biasanya 3♦) membuka dengan kombinasi berisi kartu itu.
- Tunggal, pasang, tris, atau 5 kartu (straight < flush < full house < empat+1 < straight flush). Straight dibandingkan dari
  kartu puncak (A2345 terendah, 10JQKA tertinggi, tidak boleh berputar); flush dari kartu tertinggi. **Bom** (empat+1 / straight
  flush) mengalahkan tunggal 2 atau pasang 2.
- Yang sudah lewat tidak ikut sampai meja bersih. Sisa kartu = minus (×2 kalau ≥ 10 kartu, ×3 kalau belum keluar sama sekali).

**Remi 41** (2–6 pemain): ambil dari tumpukan atau buangan pemain sebelumnya, lalu buang. Skor = jumlah jenis terbanyak − jenis
lain (A = 11, 10/J/Q/K = 10). Tepat 41 → ronde selesai. Ketuk → pemain lain dapat satu giliran terakhir. Tumpukan habis → ronde
selesai.

**Cangkulan** (2–6 pemain): kartu tumpukan yang dibuka menentukan jenis trik pertama. Wajib ikut jenis; kalau tidak punya,
server mencangkul otomatis dari tumpukan (habis → lewat). Kartu tertinggi menang trik dan membuka bebas. Poin ronde = jumlah
pemain − 1 − peringkat habis.

Ronde bawaan: Capsa & 41 5 ronde, Cangkulan 3 ronde (pengaturan **Jumlah ronde**, 0 = bawaan). Waktu habis: Capsa lewat (atau
tunggal terkecil kalau wajib membuka), 41 ambil tumpukan lalu buang kartu terkecil dari jenis minoritas, Cangkulan kartu sah
terkecil.

## 45. Sehati

Gaya *The Mind*, **game kerja sama** 2–4 pemain, khusus manusia. Semua menang atau kalah bersama (klasemen sesi aturan koop,
tidak masuk liga). Jangan bicara soal angka.

- Kartu 1–100. Level *n*: tiap pemain memegang *n* kartu. Target: 2 pemain level 12, 3 pemain level 10, 4 pemain level 8.
- **Real-time** (mode mandiri, bar waktu disembunyikan): **TARUH** selalu menaruh kartu terkecilmu; urutan ditentukan siapa yang
  lebih dulu sampai di server.
- **Salah urutan** → nyawa −1, semua kartu yang lebih kecil di tangan siapa pun dibuang terbuka. Nyawa habis = kalah.
- **Bintang**: usul/setuju; kalau semua pemain yang masih memegang kartu setuju, tiap orang membuang kartu terkecilnya. Usulan
  batal kalau ada yang menolak atau menaruh kartu.
- **Fokus ✋** menghentikan permainan sampai semua Siap; awal tiap level juga wajib Siap.
- Nyawa awal = jumlah pemain, bintang awal 1; ⭐ setelah level 2/5/8, ❤️ setelah level 3/6/9 (maks 5 ❤️, 3 ⭐).
- Pengaman: diam 5 menit (batas waktu room) → kartu terkecil ditaruh otomatis.

## 46. Panjat Pinang

Gaya *Can't Stop* bertema 17 Agustusan, 2–4 pemain, bisa lawan bot (templat Aturan 28, Hati-hati, Nekat).

- 11 tiang **2–12** (tinggi 3/5/7/9/11/13/11/9/7/5/3; pengaturan *Tiang pendek* −2, minimal 1) dengan hadiah emoji di puncak.
- Lempar 4 dadu, pilih satu dari tiga cara memasangkan → tiap jumlah memajukan penanda sementara satu langkah. Maksimal 3 penanda
  sementara. Kalau dua jumlah bisa dipakai, keduanya wajib dipakai; kalau penanda tinggal satu, pilih salah satu.
- **Lanjut** atau **Berhenti** (penanda sementara jadi posisi tetap). Lemparan yang tidak bisa dipakai = **jatuh**: kemajuan giliran
  itu hilang.
- Berhenti dengan penanda di puncak = tiang **dikuasai** (tertutup, bidak lawan di tiang itu turun). Kuasai **3 tiang** untuk
  menang. Waktu habis: pilihan sah yang paling memajukan, lalu berhenti.
- Pustaka bot: `pilihan_sah()`, `penanda()`, `langkah_giliran()`, `posisi(t, p)`, `tinggi(t)`, `milik(t)`, `peluang_jatuh()`.

## 47. Satu Frekuensi

Gaya *Wavelength*, 2–12 pemain, khusus manusia. Mode mandiri: banyak orang boleh menggeser jarum kapan saja.

- Tiap ronde ada skala dua kutub (bank 150+ skala buatan sendiri di `data/frekuensi.txt`, atau skala kustom host `kiri | kanan`)
  dan target rahasia 0–100. **Pemberi** (bergilir di dalam tim) melihat target dan mengetik satu petunjuk (≤ 40 huruf).
- **Tim penebak** menyeret **jarum bersama** (posisi terakhir dipakai; klien mengirim paling sering tiap 150 ms dan menunggu
  balasan server dulu), lalu siapa saja menekan **Kunci**. **Tim lawan** menebak kiri/kanan (suara terbanyak; seri = tidak menebak).
- Poin: selisih ≤ 4 → 4, ≤ 12 → 3, ≤ 20 → 2, lainnya 0. Tebakan arah lawan yang benar +1.
- **Mode tim** (bawaan ≥ 4 pemain; dibagi acak & rata): pertama 10 poin menang, seri → ronde tambahan (pengaman 40 ronde).
  **Mode kerja sama** (bawaan 2–3 pemain; mode tim dengan < 4 pemain juga jadi kerja sama): 8 ronde, skor bersama, tim menang
  kalau rata-rata ≥ 2 poin per ronde. Hasil kerja sama memakai aturan koop (klasemen sesi, tidak masuk liga).
- Waktu tiap langkah = waktu room (bawaan 60 detik). Waktu habis: petunjuk kosong, jarum dikunci, lawan tidak menebak.

## 48. Kuis Kilat

Gaya *Kahoot*, 1–20 pemain, khusus manusia. Satu langkah room = satu soal (semua menjawab bersamaan).

- Bank 300+ soal pilihan ganda buatan sendiri di `data/kuis.json` (`{"k", "q", "a", "s": [salah ×3]}`), 6 kategori yang bisa
  dicentang: Umum, Indonesia, Sains, Olahraga, Hiburan, Bahasa. Fakta yang stabil saja (tanpa jabatan/angka yang cepat berubah).
  Soal host: `Pertanyaan | benar | salah 1 | salah 2 | salah 3`, sumber bank/host/campur.
- Pengaturan: jumlah soal (bawaan 15), waktu per soal (bawaan 20 detik). Urutan soal & pilihan diacak lewat seed.
- **Poin** benar = round(500 + 500 × sisa waktu ÷ waktu total); salah/tidak menjawab 0; benar ≥ 3 beruntun → +100 per soal.
  Waktu diukur di browser sejak soal tampil (setelah jeda lihat hasil selesai) dan dijepit ke 0..waktu; server memberi +1 detik.
- Setelah tiap soal (jeda 5 detik): jawaban benar, sebaran pilihan, dan 5 teratas. Seri: lebih banyak jawaban benar.

## 49. Ubin Keraton

Gaya *Azul*, 2–4 pemain, bisa lawan bot (templat Rapi, Rakus, Kolom). Lima motif batik buatan sendiri (SVG): Kawung, Parang,
Truntum, Mega Mendung, Sidomukti; 20 ubin per motif.

- Pabrik: 2 pemain 5, 3 pemain 7, 4 pemain 9 (4 ubin per pabrik). Ambil semua ubin satu motif dari satu pabrik (sisa ke tengah)
  atau dari tengah (yang pertama mendapat token pembuka: −1 di lantai, membuka ronde berikutnya).
- Taruh di baris pola (baris *n* muat *n*); satu motif per baris, motif belum ada di baris dinding yang sama. Kelebihan jatuh ke
  lantai (7 kotak: −1, −1, −2, −2, −2, −3, −3; lebih dari itu dibuang ke kotak).
- Dinding pola tetap: warna di baris r, kolom c = (c − r) mod 5. Akhir ronde: baris pola penuh memasang 1 ubin, poin sambungan
  mendatar + menurun (1 kalau sendiri); sisa ubin baris itu ke kotak; skor minimal 0. Kantong habis → kotak dikocok (seed).
- Game berakhir setelah ronde di mana ada baris dinding lengkap (pengaman 30 ronde). Bonus baris +2, kolom +7, motif lengkap
  +10. Seri: lebih banyak baris lengkap. Waktu habis: langkah "Rapi" (paling sedikit ubin jatuh).
- Pustaka bot: `langkah_sah()` (dengan `ambil`, `ke_lantai`, `penuh`, `poin`, `kolom`), `papan(p)`, `isi_kolom(c)`.

## 50. Adu Ketik

Gaya *TypeRacer*, 1–12 pemain, khusus manusia, mode mandiri.

- Teks: **kata acak** (40 dari ±940 kata umum di `data/ketik_kata.txt`), **kalimat** (50 paragraf buatan sendiri di
  `data/ketik_kalimat.txt`), atau **angka & simbol** (dibangkitkan dari pola). Dibangkitkan dari seed per ronde.
- Tiap ronde: semua menekan **Siap** → hitung mundur 3-2-1 di layar masing-masing → balapan. Huruf salah merah dan harus dihapus
  sebelum maju (salah lebih dari 8 huruf diblokir). Tempel diblokir.
- Klien mengirim `{"maju": n, "ms": t}` paling sering tiap 300 ms (menunggu balasan server dulu) dan `{"selesai": ms, "salah",
  "ketik"}` saat tamat. Server menolak progres mundur/melebihi teks dan waktu tamat < 50 ms per huruf. Batas ronde 90 detik
  (diukur di browser); yang belum tamat dicatat dengan progresnya.
- **KPM** = (huruf benar ÷ 5) per menit; **ketepatan** = huruf benar ÷ semua ketikan. Poin ronde 10/7/5/4/3/2/1 menurut urutan
  tamat (yang belum tamat diurutkan dari progres). Bawaan 3 ronde; seri: jumlah KPM.

## 51. Congklak

Permainan biji tradisional (dakon), 2 pemain, bisa lawan bot (templat **Mudah** = rakus, **Sedang** = minimax kedalaman 2,
**Sulit** = minimax kedalaman 4 dengan alfa-beta). Tanpa keacakan.

- Papan 16 lubang: 7 lubang kecil per pemain + 1 lumbung masing-masing; tiap lubang kecil berisi 7 biji (pengaturan 3–10).
- Ambil semua biji dari satu lubang kecilmu, sebar satu per satu: lubangmu → lumbungmu → lubang lawan (lumbung lawan dilewati).
  Di layar, baris bawah selalu milikmu dan arah sebar berlawanan jarum jam: bawah ke kanan → lumbung kanan → atas ke kiri.
  Jejak sebar langkah terakhir dianimasikan (kursor menyala ±120 ms per lubang).
- Biji terakhir di lumbungmu → main lagi; di lubang berisi → **berantai** (ambil semua, lanjut); di lubang kosong milikmu →
  **tembak** kalau lubang seberang berisi (biji itu + isi seberang masuk lumbung; kalau seberang kosong giliran selesai dan
  bijinya tetap di situ); di lubang kosong lawan → giliran selesai. Berantai dan tembak bisa dimatikan (gaya mancala).
  Pengaman 10.000 biji per giliran.
- Ronde selesai kalau pemain yang mendapat giliran tidak punya biji; sisa biji tiap pemain masuk lumbungnya sendiri.
  **Jumlah ronde 1–3** (bawaan 1; pemain pertama bergantian, biji semua ronde dijumlah). Biji terbanyak menang, seri =
  peringkat sama. Waktu habis: lubang yang memberi biji terbanyak.
- Pustaka bot: `langkah_sah()`, `simulasi(k)` (papan, giliran_lagi, dapat), `simulasi_papan(papan, kursi, k)`,
  `langkah_dari(papan, kursi)`, `isi(k, p)`.

## 52. Catur

Catur klasik 2 pemain, aturan FIDE lengkap, bisa lawan bot (templat **Mudah** = minimax 2 ply, **Sedang** = minimax 3 ply
dengan alfa-beta, **Rakus** = contoh memakai `coba()`). Mesin langkah sendiri di `catur_mesin.py`, diuji dengan perft
(posisi awal sampai kedalaman 4 = 197.281, Kiwipete, posisi Catur960, dll.).

- **Warna dibagi acak** (rng dari seed; pengaturan bisa menetapkan kursi pertama/kedua). Langkah gaya UCI (`"e2e4"`, promosi
  `"e7e8q"`; promosi tanpa huruf = ratu), rokade = raja jalan dua kotak. Riwayat dalam notasi SAN (Nf3, exd6, O-O, b8=Q+, Qh4#).
- **Jam catur** (bawaan 10 menit; pilihan 3+2, 5+3, 10+0, 15+10, atau tanpa jam): bank waktu per pemain lewat
  `batas_waktu`/`pakai_waktu`, tambahan detik setelah melangkah. Waktu habis = kalah, kecuali lawan tinggal raja (atau raja +
  satu kuda/gajah) → remis. Tanpa jam: waktu per langkah = waktu room, waktu habis = langkah otomatis (makan bidak paling
  berharga / promosi ratu). Saat memilih promosi, pilihan ratu dikirim sebagai draf, jadi waktu habis = ratu.
- Skakmat 1 poin; remis ½: pat, 50 langkah tanpa makan/gerak pion, posisi sama 3 kali, materi tidak cukup, atau **sepakat**:
  `{"remis": "tawar"}` (boleh bersama langkah), lawan `{"remis": "terima"|"tolak"}` atau melangkah (= menolak); maksimal
  3 tawaran per pemain. Pengaman 300 langkah penuh. Boleh menyerah.
- **Catur960** (pengaturan, bawaan mati): salah satu dari 960 susunan (penomoran Scharnagl, dipilih rng). Rokade umum: raja ke
  g/c, benteng ke f/d; ditulis raja ke kotak bentengnya sendiri (`"b1a1"`), di layar ketuk raja lalu benteng.
- Pustaka bot: `langkah_legal()` (= `langkah_sah()`), `evaluasi()` (centipawn dari sisimu), `coba(m)` (evaluasi, materi, skak,
  skakmat, remis, dimakan, balasan_terburuk), `terbaik(kedalaman)` (minimax alfa-beta 1–3 ply), `tawaran()`, `warna_saya()`,
  `bidak_di(k)`. Bot berpikir di thread terpisah, jadi room lain tidak ikut membeku.

## 53. Tebak Titik Nusantara

Tebak letak tempat di peta Indonesia (gaya GeoGuessr versi teks), 1–12 pemain, khusus manusia. Semua menjawab serentak.

- Tiap ronde muncul petunjuk teks: **kota** (dengan provinsinya), **gunung**, **tempat wisata**, atau **kuliner khas** (tebak
  kota asalnya). Ketuk peta untuk menaruh pin, lalu **Kunci**; pin yang belum dikunci saat waktu habis tetap dihitung (draf).
- **Poin** = round(5.000 × e^(−jarak ÷ 400 km)); jarak = haversine. Tidak menjawab = 0. Seri dipecah total jarak terkecil.
- Pengaturan: ronde 5–15 (bawaan 8), 30 detik per ronde, jenis tempat (campur/kota/wisata/gunung/kuliner), tingkat
  (mudah = 38 ibu kota provinsi + tempat sangat terkenal, sedang = + kota besar, sulit = semua). Jeda hasil 6 detik.
- Hasil ronde: bintang di lokasi benar, garis dari pin tiap pemain, jarak, poin. Koordinat jawaban tidak ada di tampilan
  pemain sampai hasil ronde.
- Data: 253 titik di `data/titik.json` (145 kota, 37 gunung, 37 wisata, 34 kuliner). Koordinat kota dari GeoNames
  (geonamescache), gunung dari Wikipedia "List of volcanoes in Indonesia" + Natural Earth, wisata dari infobox Wikipedia tiap
  tempat; provinsi dari poligon Natural Earth + perbaikan pemekaran 2012/2022. Dibangkitkan `bangun_titik.py` (vault
  `claude/alat/`), yang juga mengecek semua titik ≤ 15 km dari daratan.
- Peta: garis pantai Natural Earth 1:10m (domain publik), disederhanakan, di `frontend/src/games/aset/indonesia.ts`.
  Komponen `PetaZoom` (`renderers/petazoom.tsx`): roda mouse, cubit dua jari, seret, tombol + − ⟲; dipakai juga Rel Nusantara.

## 54. Balok Runtuh

Balok jatuh versi battle, 1–12 pemain (sendirian juga bisa), khusus manusia, mode mandiri (tiap pemain jalan sendiri).

- Papan 10 × 20, tujuh bentuk balok, urutan **kantong 7** dari benih yang sama untuk semua pemain (mulberry32 di browser,
  benih dari `rng(state)`). Simpan sekali per balok, bayangan, turun pelan, jatuh cepat, rotasi SRS dengan wall kick standar,
  jeda kunci 0,5 detik (maks. 15 kali reset).
- Kecepatan awal santai 1 / normal 0,8 / cepat 0,5 detik per baris, × 0,85 setiap 30 detik (paling cepat 0,05).
- **Serangan**: hapus 2 → 1 baris sampah, 3 → 2, 4 → 4; combo +1 mulai combo ke-2. Serangan menahan dulu sampah yang
  menunggu; sisanya ke sasaran: **acak** (rng), **penyerangku**, atau **terlemah** (tumpukan tertinggi).
- **Sampah** masuk dari bawah (satu lubang per kiriman, kolom dari rng penerima) setelah balok berikutnya mendarat tanpa
  menghapus baris (maks. 12 baris per balok). Indeks global (`mulai`/`dari`) mencegah sampah dihitung dua kali.
- Kalah = balok baru tidak muat, balok terkunci seluruhnya di 2 baris tersembunyi, atau sampah mendorong tumpukan keluar.
  Peringkat = kebalikan urutan kalah; poin = jumlah pemain + 1 − peringkat (sendirian: baris dihapus). Pemain hilang
  (5× waktu habis berturut-turut, ±10 detik offline) = kalah.
- **Pembagian kerja**: simulasi di klien (`renderers/balok_mesin.ts`, diuji `npm run uji` di `frontend/tests/`); server
  (`g_balok.py`) hanya menerima laporan `{"kunci": [{papan 200 karakter, hapus, terima, dari}, …]}` (sampai 12 per aksi,
  dikumpulkan klien selama menunggu balasan server = pola ack `aksi_saya`), `{"sasaran": …}`, `{"kalah": true}`.
  Laporan bisa dipalsukan; diterima karena main bareng teman (tertulis di aturan).
- Kontrol: desktop ← → (ulang otomatis), ↓, ↑/X, Z, Spasi, C/Shift; HP tombol layar ← → ↻ ↓ ⤓ Simpan. Papan mini semua
  lawan + jumlah sampah menunggu; lawan yang terakhir kamu serang ditandai 🎯. Palet warna sendiri (bukan warna khas merek).
- Pengait uji E2E: kalau `localStorage['uji-balok'] = '1'`, `window.__balok.papan(baris)` dan `.paksa(jenis)` tersedia.

## 55. Rel Nusantara

Strategi rute gaya *Ticket to Ride* di peta Sumatra–Jawa–Bali, 2–5 pemain, boleh bot (templat **Rute Pendek** dan
**Jalur Panjang**).

- Peta: 31 kota (koordinat GeoNames, diproyeksikan sama dengan peta Tebak Titik × 3), 50 jalur + 13 jalur ganda, panjang dari
  jarak lurus (km ÷ 65, 1–6). Feri Bakauheni–Merak (Bandar Lampung–Cilegon) dan Ketapang–Gilimanuk (Banyuwangi–Denpasar)
  = jalur abu-abu biasa. 30 tiket (nilai = jarak graf terpendek 5–20, tersebar merata, tiap kota maks. 3 tiket).
  Data `data/rel_peta.json` + `frontend/src/games/aset/rel_peta.ts`, dibangkitkan `bangun_rel.py` (vault `claude/alat/`) yang
  mengecek jalur tidak saling potong, jalur tidak melewati kota lain (< 14 px), label tidak bertumpuk/menimpa kota, semua kota
  tersambung, keseimbangan warna → `masalah: 0`.
- Kartu 8 warna × 12 + 14 lokomotif = 110, dikocok rng; tumpukan buangan dikocok ulang saat habis. 5 kartu terbuka; 3
  lokomotif terbuka → diganti semua. Awal: 4 kartu + 3 tiket (simpan ≥ 2, serentak). Pemain pertama dari rng.
- Giliran: ambil 2 kartu (`{"ambil": i | "tumpukan"}`, fase `ambil_kedua`; lokomotif terbuka = 2 kartu dan tidak boleh jadi
  kartu kedua), klaim jalur (`{"klaim": id, "bayar": {"merah": 3, "loko": 1}}`; abu-abu = satu warna apa saja), atau ambil 3
  tiket (`{"tiket": true}` → `{"simpan": [...]}`, simpan ≥ 1; sisanya ke bawah tumpukan). `{"lewat": true}` hanya kalau tidak
  ada aksi lain.
- Jalur ganda: kembarannya hanya dibuka untuk 4–5 pemain dan tidak untuk pemain yang sama. Poin panjang 1–6: 1/2/4/7/10/15;
  akhir: tiket ±nilai, rute terpanjang (DFS) +10 untuk semua yang seri. Seri skor dipecah selisih tiket.
- Gerbong: **30** (2–3 pemain) / **25** (4–5 pemain) karena peta lebih kecil dari aslinya (setting 0–45, 0 = otomatis).
  Sisa ≤ 2 → semua dapat satu giliran terakhir. Pengaman: semua pemain lewat berturut-turut atau 1.500 giliran → selesai.
- Waktu habis: ambil kartu tumpukan; saat memilih tiket, simpan tiket bernilai terkecil sebanyak minimal.
- Privasi: kartu tangan & tiket pemain lain hanya jumlahnya; semua tiket (✅/❌) dibuka di hasil akhir.
- Layar: peta `PetaZoom` (roda/cubit/seret/+−⟲), garis pantai dari `aset/indonesia.ts` diskalakan; ketuk jalur → dialog bayar
  (pilih warna untuk jalur abu-abu, ± lokomotif); kartu terbuka, tumpukan, tiket, tangan; tiketmu (sorot kota tujuannya).
- Pustaka bot: `jalur_sah()` (dengan saran bayar), `jalur_terpendek(a, b)`, `tiket()`, `kartu()`, `peta()`.

---

## Suit Bot Arena

Pemain tidak memilih senjata sendiri: **algoritma botmu** yang memilih, setiap ronde, tanpa unsur acak.

- **Room** sampai 8 pemain plus penonton (**Tonton saja**). Setiap pemain mengirim bot (blok visual atau Python), menekan **Siap!**,
  lalu host memulai match. Replay animasi diputar untuk semua orang di room, termasuk penonton.
- **Reaksi emoji** di header room melayang di layar semua orang.
- **Turnamen 1 lawan 1** (host, minimal 3 pemain siap): setiap pasangan bertanding sekali. Menang 3, seri 1, kalah 0; poin seri dipecah
  selisih HP. Hasilnya klasemen dan matriks; klik kotak matriks untuk menonton replay pasangan itu.
- **Debugger langkah demi langkah** di bawah replay (latihan dan room): pilih ronde, tekan **🐞 Debug ronde ini**. Server menjalankan ulang botmu
  dengan info yang sama persis seperti saat match, lalu kamu bisa menelusuri baris demi baris beserta isi variabel dan nilai `return`.
  Debugger memakai kode di editormu sekarang, jadi bisa dipakai untuk mencoba perbaikan.
- **Liga** (menu Liga): rating ELO untuk pemain yang masuk akun, dari setiap match dan turnamen di room.
- **Arena latihan** melawan 11 bot contoh, dengan pilihan aturan dan event.

### Mode event

Diatur host di **Aturan room** (atau di latihan):

| Event | Efek |
|---|---|
| Normal | Aturan biasa. |
| Taruhan Ganda | HP yang hilang saat kalah dikali 2. |
| Pikun | Ingatan bot hanya 3 ronde terakhir. |
| Kilat | Paling lama 30 ronde. |
| Darah Tipis | HP awal hanya 30% (minimal 100). |
| Kabut | Bot tidak melihat pilihan per pemain; hanya jumlah tiap senjata, perubahan HP, dan HP. |
| Kejutan | Salah satu event di atas diundi saat match dimulai (di turnamen, diundi sekali untuk semua pasangan). |

Panduan bot Suit Bot Arena untuk AI: [docs/PANDUAN_BOT_LLM.md](PANDUAN_BOT_LLM.md).

---

## Kilas Pasar

Simulasi trading di chart pasar **asli** (kripto, saham IDX, saham US). Kamu dilempar ke satu titik di masa lalu, candle berikutnya belum terlihat,
lalu memutuskan beli/jual sambil memajukan waktu. Mode: main sendiri, tantangan harian, dan balapan bareng teman.

Produk: **Spot** (semua pasar), **Futures perpetual** (kripto; long/short, leverage bertingkat, cross/isolated, funding, likuidasi),
dan **Margin + short** (saham US dengan aturan Reg T, saham IDX dengan aturan short selling BEI). "Aturan bebas" membuka short
dan futures untuk semua saham. Penjelasan lengkap (jenis order, cara eksekusi, fee, likuidasi, funding, bunga, mode buta, data)
ada di halaman **Cara main** di dalam Kilas Pasar.

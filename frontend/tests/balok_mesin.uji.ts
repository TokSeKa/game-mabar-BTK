/** Uji mesin Balok Runtuh tanpa pustaka tes: `npm run uji` (esbuild membundel lalu node menjalankan). */
import {
  ATAS, BARIS, JENIS, LEBAR, jatuhkan, jedaGravitasi, kantong7, kunci, muat, muncul, papanKosong, putar, sel, selBentuk,
  tambahSampah, teksPapan, type Papan,
} from '../src/games/renderers/balok_mesin';

let gagal = 0;
let lulus = 0;
function cek(kondisi: boolean, nama: string) {
  if (kondisi) lulus++;
  else { gagal++; console.error('GAGAL:', nama); }
}
const sama = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

// kantong 7: deterministik, tiap 7 balok berisi ketujuh bentuk
{
  const a = kantong7(12345);
  const b = kantong7(12345);
  const sa = Array.from({ length: 70 }, () => a());
  const sb = Array.from({ length: 70 }, () => b());
  cek(sama(sa, sb), 'kantong deterministik');
  for (let i = 0; i < 70; i += 7) cek(sama([...sa.slice(i, i + 7)].sort(), [...JENIS].sort()), `kantong ${i / 7} lengkap`);
  const c = kantong7(999);
  cek(!sama(Array.from({ length: 14 }, () => c()), sa.slice(0, 14)), 'benih lain → urutan lain');
}

// rotasi: 4 kali putar kembali ke awal; bentuk T arah kanan; I tegak di kolom 2
{
  for (const j of JENIS) cek(sama(selBentuk(j, 4), selBentuk(j, 0)), `rotasi 4× ${j}`);
  cek(sama([...selBentuk('T', 1)].sort(), [[1, 0], [1, 1], [1, 2], [2, 1]].sort()), 'T rotasi kanan');
  cek(selBentuk('I', 1).every(([x]) => x === 2), 'I tegak di kolom 2');
}

// wall kick: T di dinding kiri bisa diputar; I di dinding kanan
{
  const p = papanKosong();
  const t = { jenis: 'T' as const, rot: 1, x: -1, y: 10 };       // menempel dinding kiri
  cek(muat(p, t), 'T menempel dinding muat');
  const t2 = putar(p, t, 1);
  cek(t2 !== null && muat(p, t2!) && t2!.rot === 2, 'T putar di dinding (kick)');
  const i = { jenis: 'I' as const, rot: 1, x: 7, y: 10 };        // tegak di kolom 9
  const i2 = putar(p, i, 1);
  cek(i2 !== null && sel(i2!).every(([x]) => x >= 0 && x < LEBAR), 'I putar di dinding kanan (kick)');
  // tanpa tempat sama sekali: gagal
  const penuh: Papan = papanKosong().map((r, y) => (y >= 5 ? 'GGGG.GGGGG' : r));
  const tegak = { jenis: 'I' as const, rot: 1, x: 2, y: 15 };      // di sumur kolom 4
  cek(muat(penuh, tegak) && putar(penuh, tegak, 1) === null, 'I di sumur tidak bisa diputar');
}

// jatuh keras + hapus baris
{
  let p = papanKosong();
  p[BARIS - 1] = 'GGGGGGGG..';
  p[BARIS - 2] = 'GGGGGGGG..';
  const o = jatuhkan(p, { ...muncul('O'), x: 8 });
  cek(sama(sel(o).map(([, y]) => y).sort(), [BARIS - 2, BARIS - 2, BARIS - 1, BARIS - 1]), 'O jatuh ke dasar');
  const h = kunci(p, o);
  cek(h.hapus === 2 && h.papan.every((r) => r === '.'.repeat(LEBAR)) && !h.habis, 'hapus 2 baris');
  p = papanKosong();
  for (let y = BARIS - 4; y < BARIS; y++) p[y] = 'GGGGGGGGG.';
  const tegak = jatuhkan(p, { jenis: 'I', rot: 1, x: 7, y: 0 });
  cek(kunci(p, tegak).hapus === 4, 'I tegak hapus 4');
}

// sampah: masuk dari bawah dengan lubang; terdorong keluar atas = habis
{
  const p = papanKosong();
  const s = tambahSampah(p, [3, 3]);
  cek(s.papan[BARIS - 1] === 'GGG.GGGGGG' && s.papan[BARIS - 2] === 'GGG.GGGGGG' && !s.habis, 'sampah 2 baris');
  const tinggi = papanKosong().map((r, y) => (y >= 1 ? 'GGGGG.GGGG' : r));
  cek(tambahSampah(tinggi, [0, 0]).habis, 'sampah mendorong keluar atas');
  cek(teksPapan(s.papan).length === 200 && teksPapan(s.papan).endsWith('GGG.GGGGGG'), 'teks papan 200 karakter');
}

// muncul, kunci di baris tersembunyi = habis; gravitasi
{
  const p = papanKosong().map((r, y) => (y >= ATAS ? 'G.GGGGGGGG' : r));
  const b = muncul('O');
  cek(muat(p, b) && kunci(p, b).habis, 'terkunci di baris tersembunyi = habis');
  cek(Math.abs(jedaGravitasi(0.8, 0) - 0.8) < 1e-9 && Math.abs(jedaGravitasi(0.8, 30) - 0.68) < 1e-9 && jedaGravitasi(0.8, 3600) === 0.05, 'gravitasi');
}

console.log(`uji mesin balok: ${lulus} lulus, ${gagal} gagal`);
if (gagal) throw new Error('ada uji yang gagal');

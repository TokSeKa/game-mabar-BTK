/** Mesin Balok Runtuh (murni, tanpa React): papan 10 × 20 (+2 baris tersembunyi), 7 bentuk balok, kantong 7 dari benih,
 * rotasi SRS dengan wall kick standar, hapus baris, baris sampah. Diuji dengan `npm run uji` (frontend/tests). */

export const LEBAR = 10;
export const TINGGI = 20;
export const ATAS = 2;                       // baris tersembunyi di atas papan terlihat
export const BARIS = TINGGI + ATAS;
export type Jenis = 'I' | 'J' | 'L' | 'O' | 'S' | 'T' | 'Z';
export const JENIS: Jenis[] = ['I', 'J', 'L', 'O', 'S', 'T', 'Z'];
export type Papan = string[];                // BARIS × LEBAR, '.' = kosong
export interface Balok { jenis: Jenis; rot: number; x: number; y: number }

// bentuk awal (rotasi 0, sumbu y ke bawah) di kotak n × n; rotasi searah jarum jam: (x, y) → (n − 1 − y, x)
const AWAL: Record<Jenis, { n: number; sel: [number, number][] }> = {
  I: { n: 4, sel: [[0, 1], [1, 1], [2, 1], [3, 1]] },
  J: { n: 3, sel: [[0, 0], [0, 1], [1, 1], [2, 1]] },
  L: { n: 3, sel: [[2, 0], [0, 1], [1, 1], [2, 1]] },
  O: { n: 2, sel: [[0, 0], [1, 0], [0, 1], [1, 1]] },
  S: { n: 3, sel: [[1, 0], [2, 0], [0, 1], [1, 1]] },
  T: { n: 3, sel: [[1, 0], [0, 1], [1, 1], [2, 1]] },
  Z: { n: 3, sel: [[0, 0], [1, 0], [1, 1], [2, 1]] },
};

export function selBentuk(jenis: Jenis, rot: number): [number, number][] {
  const { n, sel } = AWAL[jenis];
  let s = sel;
  for (let r = 0; r < ((rot % 4) + 4) % 4; r++) s = s.map(([x, y]) => [n - 1 - y, x] as [number, number]);
  return s;
}

// tabel kick SRS (x ke kanan, y ke ATAS seperti tabel resmi; dibalik saat dipakai karena y papan ke bawah)
const KICK_JLSTZ: Record<string, [number, number][]> = {
  '0>1': [[0, 0], [-1, 0], [-1, 1], [0, -2], [-1, -2]], '1>0': [[0, 0], [1, 0], [1, -1], [0, 2], [1, 2]],
  '1>2': [[0, 0], [1, 0], [1, -1], [0, 2], [1, 2]], '2>1': [[0, 0], [-1, 0], [-1, 1], [0, -2], [-1, -2]],
  '2>3': [[0, 0], [1, 0], [1, 1], [0, -2], [1, -2]], '3>2': [[0, 0], [-1, 0], [-1, -1], [0, 2], [-1, 2]],
  '3>0': [[0, 0], [-1, 0], [-1, -1], [0, 2], [-1, 2]], '0>3': [[0, 0], [1, 0], [1, 1], [0, -2], [1, -2]],
};
const KICK_I: Record<string, [number, number][]> = {
  '0>1': [[0, 0], [-2, 0], [1, 0], [-2, -1], [1, 2]], '1>0': [[0, 0], [2, 0], [-1, 0], [2, 1], [-1, -2]],
  '1>2': [[0, 0], [-1, 0], [2, 0], [-1, 2], [2, -1]], '2>1': [[0, 0], [1, 0], [-2, 0], [1, -2], [-2, 1]],
  '2>3': [[0, 0], [2, 0], [-1, 0], [2, 1], [-1, -2]], '3>2': [[0, 0], [-2, 0], [1, 0], [-2, -1], [1, 2]],
  '3>0': [[0, 0], [1, 0], [-2, 0], [1, -2], [-2, 1]], '0>3': [[0, 0], [-1, 0], [2, 0], [-1, 2], [2, -1]],
};

/** PRNG mulberry32: sama di semua browser untuk benih yang sama. */
export function mulberry32(benih: number): () => number {
  let a = benih >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Urutan balok "kantong 7": tiap 7 balok berisi ketujuh bentuk dalam urutan acak (Fisher–Yates). */
export function kantong7(benih: number): () => Jenis {
  const acak = mulberry32(benih);
  let isi: Jenis[] = [];
  return () => {
    if (!isi.length) {
      isi = [...JENIS];
      for (let i = isi.length - 1; i > 0; i--) {
        const j = Math.floor(acak() * (i + 1));
        [isi[i], isi[j]] = [isi[j], isi[i]];
      }
    }
    return isi.shift()!;
  };
}

export function papanKosong(): Papan {
  return Array.from({ length: BARIS }, () => '.'.repeat(LEBAR));
}

export function muncul(jenis: Jenis): Balok {
  return { jenis, rot: 0, x: jenis === 'O' ? 4 : 3, y: jenis === 'I' ? -1 : 0 };
}

export function sel(b: Balok): [number, number][] {
  return selBentuk(b.jenis, b.rot).map(([x, y]) => [x + b.x, y + b.y] as [number, number]);
}

export function muat(p: Papan, b: Balok): boolean {
  return sel(b).every(([x, y]) => x >= 0 && x < LEBAR && y < BARIS && (y < 0 || p[y][x] === '.'));
}

export function geser(p: Papan, b: Balok, dx: number, dy: number): Balok | null {
  const c = { ...b, x: b.x + dx, y: b.y + dy };
  return muat(p, c) ? c : null;
}

/** Putar dengan wall kick SRS. arah 1 = searah jarum jam, −1 = berlawanan. */
export function putar(p: Papan, b: Balok, arah: 1 | -1): Balok | null {
  if (b.jenis === 'O') return b;
  const dari = ((b.rot % 4) + 4) % 4;
  const ke = (dari + arah + 4) % 4;
  const tabel = (b.jenis === 'I' ? KICK_I : KICK_JLSTZ)[`${dari}>${ke}`];
  for (const [dx, dy] of tabel) {
    const c = { ...b, rot: ke, x: b.x + dx, y: b.y - dy };
    if (muat(p, c)) return c;
  }
  return null;
}

export function jatuhkan(p: Papan, b: Balok): Balok {
  let c = b;
  for (;;) {
    const d = geser(p, c, 0, 1);
    if (!d) return c;
    c = d;
  }
}

/** Kunci balok ke papan lalu hapus baris penuh. habis = balok terkunci seluruhnya di baris tersembunyi (kalah). */
export function kunci(p: Papan, b: Balok): { papan: Papan; hapus: number; habis: boolean } {
  const baris = p.map((r) => r.split(''));
  let habis = true;
  for (const [x, y] of sel(b)) {
    if (y >= 0) baris[y][x] = b.jenis;
    if (y >= ATAS) habis = false;
  }
  const sisa = baris.map((r) => r.join('')).filter((r) => r.includes('.'));
  const hapus = BARIS - sisa.length;
  return { papan: [...Array.from({ length: hapus }, () => '.'.repeat(LEBAR)), ...sisa], hapus, habis };
}

/** Masukkan baris sampah dari bawah (satu lubang per baris). habis = tumpukan terdorong keluar atas (kalah). */
export function tambahSampah(p: Papan, lubang: number[]): { papan: Papan; habis: boolean } {
  if (!lubang.length) return { papan: p, habis: false };
  const k = lubang.length;
  const habis = p.slice(0, k).some((r) => r !== '.'.repeat(LEBAR));
  const baru = lubang.map((l) => Array.from({ length: LEBAR }, (_, i) => (i === l ? '.' : 'G')).join(''));
  return { papan: [...p.slice(k), ...baru], habis };
}

/** Papan terlihat (20 baris teratas dibuang yang tersembunyi) sebagai 200 karakter untuk laporan ke server. */
export function teksPapan(p: Papan): string {
  return p.slice(ATAS).join('');
}

/** Detik per baris turun: kecepatan awal × 0,85 setiap 30 detik (paling cepat 0,05 detik). */
export function jedaGravitasi(awal: number, detik: number): number {
  return Math.max(0.05, awal * Math.pow(0.85, Math.floor(detik / 30)));
}

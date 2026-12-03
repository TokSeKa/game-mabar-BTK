/**
 * Susun (Angka & Kata): papan 15×15. Ketuk keping di rak lalu ketuk petak (bisa juga ketik dengan keyboard setelah
 * memilih petak). Sebelum dikirim, setiap deret yang terbentuk dicek di sini: mode Angka dihitung persis seperti server
 * (pecahan tepat), mode Kata hanya ditampilkan (kamus dicek server).
 */
import { useEffect, useMemo, useRef, useState } from 'react';
import { seatColor } from '../hubApi';
import { NameChip, ScoreBoard, TurnNote, idxOf, touchScreen, type RenderProps } from './common';

type Tile = { id: number; f: string; p: number };
type Cell = { s: string; f: string; p: number; o: number; n: number } | null;
type Placed = { r: number; c: number; id: number; s: string; f: string; p: number };
type Deret = { teks: string; skor: number; ok: boolean | null; alasan?: string; nilai?: string };

const KALI = '×';
const BAGI = '÷';
const OPS = ['+', '-', KALI, BAGI];
const PILIHAN: Record<string, string[]> = { '+/-': ['+', '-'], '×/÷': [KALI, BAGI] };

/* ------------------------------------------------------------------ tampilan simbol */
function simbol(s: string, mode: string): string {
  if (mode === 'kata') return s.toUpperCase();
  return s === '-' ? '−' : s;
}
function muka(f: string, mode: string): string {
  if (f === '?') return '';
  if (f === '+/-') return '±';
  if (f === '×/÷') return '×÷';
  return simbol(f, mode);
}
const perluPilih = (f: string) => f === '?' || f in PILIHAN;

/* ------------------------------------------------------------------ pecahan & persamaan (sama dengan server) */
type Frac = { n: bigint; d: bigint };
const gcd = (a: bigint, b: bigint): bigint => {
  a = a < 0n ? -a : a;
  b = b < 0n ? -b : b;
  while (b) [a, b] = [b, a % b];
  return a;
};
const fr = (n: bigint, d: bigint = 1n): Frac => {
  if (d < 0n) [n, d] = [-n, -d];
  const g = gcd(n, d) || 1n;
  return { n: n / g, d: d / g };
};
const add = (a: Frac, b: Frac) => fr(a.n * b.d + b.n * a.d, a.d * b.d);
const mul = (a: Frac, b: Frac) => fr(a.n * b.n, a.d * b.d);
const eq = (a: Frac, b: Frac) => a.n === b.n && a.d === b.d;
const fstr = (a: Frac) => (a.d === 1n ? `${a.n}` : `${a.n}/${a.d}`);

export function cekPersamaan(syms: string[], bulat: boolean): { ok: boolean; alasan?: string; nilai?: string } {
  if (syms.some((x) => MAHIR.includes(x))) return cekMahir(syms, bulat);
  const toks: [string, string][] = [];
  let i = 0;
  const isNum = (x: string) => /^\d+$/.test(x);
  while (i < syms.length) {
    const x = syms[i];
    if (isNum(x)) {
      let j = i;
      while (j < syms.length && isNum(syms[j])) j++;
      const run = syms.slice(i, j);
      if (run.length > 1 && run.some((d) => d.length > 1)) return { ok: false, alasan: 'keping 10–20 tidak bisa digabung dengan angka lain' };
      const a = run.join('');
      if (run.length > 3) return { ok: false, alasan: 'paling banyak 3 angka yang digabung' };
      if (a.length > 1 && a[0] === '0') return { ok: false, alasan: `bilangan ${a} tidak boleh diawali 0` };
      toks.push(['n', a]);
      i = j;
    } else if (x === '=') {
      toks.push(['=', x]);
      i++;
    } else if (OPS.includes(x)) {
      toks.push(['o', x]);
      i++;
    } else return { ok: false, alasan: `keping '${x}' tidak dikenal` };
  }
  const ruas: [string, string][][] = [[]];
  for (const t of toks) {
    if (t[0] === '=') ruas.push([]);
    else ruas[ruas.length - 1].push(t);
  }
  if (ruas.length < 2) return { ok: false, alasan: 'bukan persamaan (tidak ada tanda =)' };
  if (ruas.some((r) => !r.length)) return { ok: false, alasan: 'tanda = tidak boleh di ujung atau berdampingan' };
  const nilai: Frac[] = [];
  for (const r of ruas) {
    let k = 0;
    let neg = false;
    if (r[0][0] === 'o') {
      if (r[0][1] !== '-') return { ok: false, alasan: `tidak boleh diawali tanda ${r[0][1]}` };
      neg = true;
      k = 1;
    }
    if (k >= r.length || r[k][0] !== 'n') return { ok: false, alasan: k < r.length ? 'dua tanda operasi berdampingan' : 'tanda − tanpa bilangan' };
    let pertama = fr(BigInt(r[k][1]));
    if (neg) {
      if (pertama.n === 0n) return { ok: false, alasan: 'tanda − tidak boleh di depan 0' };
      pertama = fr(-pertama.n, pertama.d);
    }
    let acc = fr(0n);
    let tanda = 1n;
    let suku = pertama;
    k++;
    while (k < r.length) {
      const op = r[k];
      if (op[0] !== 'o') return { ok: false, alasan: 'dua bilangan berdampingan' };
      if (k + 1 >= r.length) return { ok: false, alasan: `tidak boleh diakhiri tanda ${op[1] === '-' ? '−' : op[1]}` };
      const nx = r[k + 1];
      if (nx[0] !== 'n') return { ok: false, alasan: 'dua tanda operasi tidak boleh berdampingan' };
      const v = fr(BigInt(nx[1]));
      if (op[1] === KALI) suku = mul(suku, v);
      else if (op[1] === BAGI) {
        if (v.n === 0n) return { ok: false, alasan: 'tidak boleh dibagi 0' };
        suku = mul(suku, fr(1n, v.n));
        if (bulat && suku.d !== 1n) return { ok: false, alasan: 'hasil bagi harus bilangan bulat' };
      } else {
        acc = add(acc, fr(tanda * suku.n, suku.d));
        tanda = op[1] === '+' ? 1n : -1n;
        suku = v;
      }
      k += 2;
    }
    nilai.push(add(acc, fr(tanda * suku.n, suku.d)));
  }
  if (nilai.some((v) => !eq(v, nilai[0]))) return { ok: false, alasan: `tidak sama (${nilai.map(fstr).join(' ≠ ')})` };
  return { ok: true, nilai: fstr(nilai[0]) };
}

/* ------------------------------------------------------------------ cek pemasangan (pratinjau) */
type Cek = { error?: string; deret: Deret[]; skor: number; bingo: boolean };

/* ------------------------------------------------------------------ Mahir+ (sama persis dengan cek_mahir di server) */
const MAHIR = ['^', '√', '(', ')'];
const BATAS = 10n ** 15n;
class Salah extends Error {}
const absB = (x: bigint) => (x < 0n ? -x : x);
const bitLen = (x: bigint) => (x === 0n ? 0 : absB(x).toString(2).length);
const isqrt = (x: bigint): bigint => {
  if (x < 2n) return x;
  let r = BigInt(Math.floor(Math.sqrt(Number(x))));
  while (r * r > x) r--;
  while ((r + 1n) * (r + 1n) <= x) r++;
  return r;
};

export function cekMahir(syms: string[], bulat: boolean): { ok: boolean; alasan?: string; nilai?: string } {
  const toks: [string, string][] = [];
  const isNum = (x: string) => /^\d+$/.test(x);
  let i = 0;
  while (i < syms.length) {
    const x = syms[i];
    if (isNum(x)) {
      let j = i;
      while (j < syms.length && isNum(syms[j])) j++;
      const run = syms.slice(i, j);
      if (run.length > 1 && run.some((d) => d.length > 1)) return { ok: false, alasan: 'keping 10–20 tidak bisa digabung dengan angka lain' };
      const a = run.join('');
      if (run.length > 3) return { ok: false, alasan: 'paling banyak 3 angka yang digabung' };
      if (a.length > 1 && a[0] === '0') return { ok: false, alasan: `bilangan ${a} tidak boleh diawali 0` };
      toks.push(['n', a]);
      i = j;
      continue;
    }
    if (x === '=') toks.push(['=', x]);
    else if (OPS.includes(x) || x === '^') toks.push(['o', x]);
    else if (x === '√') toks.push(['r', x]);
    else if (x === '(' || x === ')') toks.push([x, x]);
    else return { ok: false, alasan: `keping '${x}' tidak dikenal` };
    i++;
  }
  const ruas: [string, string][][] = [[]];
  for (const t of toks) {
    if (t[0] === '=') ruas.push([]);
    else ruas[ruas.length - 1].push(t);
  }
  if (ruas.length < 2) return { ok: false, alasan: 'bukan persamaan (tidak ada tanda =)' };
  if (ruas.some((r) => !r.length)) return { ok: false, alasan: 'tanda = tidak boleh di ujung atau berdampingan' };
  const besar = (v: Frac): Frac => {
    if (absB(v.n) > BATAS || v.d > BATAS) throw new Salah('bilangan terlalu besar');
    return v;
  };
  const nilai: Frac[] = [];
  try {
    for (const r of ruas) {
      let k = 0;
      const lihat = (): [string, string] | null => (k < r.length ? r[k] : null);
      const atom = (sebelum: string | null): Frac => {
        const t = lihat();
        if (t == null) {
          if (sebelum === '√') throw new Salah('akar tanpa bilangan');
          throw new Salah(`tidak boleh diakhiri tanda ${simbol(sebelum ?? '', 'angka')}`);
        }
        if (t[0] === 'n') {
          k++;
          return fr(BigInt(t[1]));
        }
        if (t[0] === 'r') {
          k++;
          const v = atom('√');
          if (v.n < 0n) throw new Salah('tidak bisa mengakar bilangan negatif');
          const a = isqrt(v.n);
          const b = isqrt(v.d);
          if (a * a !== v.n || b * b !== v.d) throw new Salah(`√${fstr(v)} tidak menghasilkan bilangan tepat`);
          return fr(a, b);
        }
        if (t[0] === '(') {
          k++;
          let nx = lihat();
          if (nx == null) throw new Salah('kurung tidak ditutup');
          if (nx[0] === ')') throw new Salah('kurung kosong');
          const v = ekspresi();
          nx = lihat();
          if (nx == null) throw new Salah('kurung tidak ditutup');
          if (nx[0] !== ')') throw new Salah('perlu tanda operasi di antara bilangan, kurung, dan akar');
          k++;
          return v;
        }
        if (t[0] === ')') throw new Salah('kurung tutup tanpa isi');
        throw new Salah('dua tanda operasi tidak boleh berdampingan');
      };
      const pangkat = (sebelum: string | null): Frac => {
        const a = atom(sebelum);
        const t = lihat();
        if (!(t && t[0] === 'o' && t[1] === '^')) return a;
        k++;
        const e = pangkat('^');
        if (e.d !== 1n) throw new Salah('pangkat harus bilangan bulat');
        if (absB(e.n) > 40n) throw new Salah('pangkat terlalu besar');
        if (a.n === 0n && e.n <= 0n) throw new Salah('0 tidak boleh dipangkatkan 0 atau bilangan negatif');
        const m = absB(a.n) > a.d ? absB(a.n) : a.d;
        if (a.n !== 0n && Number(absB(e.n)) * bitLen(m) > 60) throw new Salah('bilangan terlalu besar');
        const v = besar(e.n >= 0n ? fr(a.n ** e.n, a.d ** e.n) : fr(a.d ** -e.n, a.n ** -e.n));
        if (bulat && v.d !== 1n) throw new Salah('hasil pangkat harus bilangan bulat');
        return v;
      };
      const suku = (sebelum: string | null): Frac => {
        let v = pangkat(sebelum);
        for (;;) {
          const t = lihat();
          if (!(t && t[0] === 'o' && (t[1] === KALI || t[1] === BAGI))) return v;
          k++;
          const w = pangkat(t[1]);
          if (t[1] === KALI) v = besar(mul(v, w));
          else {
            if (w.n === 0n) throw new Salah('tidak boleh dibagi 0');
            v = besar(mul(v, fr(w.d, w.n)));
            if (bulat && v.d !== 1n) throw new Salah('hasil bagi harus bilangan bulat');
          }
        }
      };
      const ekspresi = (): Frac => {
        const t = lihat();
        let neg = false;
        if (t && t[0] === 'o') {
          if (t[1] !== '-') throw new Salah(`tidak boleh diawali tanda ${simbol(t[1], 'angka')}`);
          k++;
          const nx = lihat();
          if (nx == null) throw new Salah('tanda − tanpa bilangan');
          if (nx[0] === 'o') throw new Salah('dua tanda operasi berdampingan');
          if (nx[0] === 'n' && nx[1] === '0') throw new Salah('tanda − tidak boleh di depan 0');
          neg = true;
        }
        let v = suku(null);
        if (neg) v = fr(-v.n, v.d);
        for (;;) {
          const t2 = lihat();
          if (!(t2 && t2[0] === 'o' && (t2[1] === '+' || t2[1] === '-'))) return v;
          k++;
          const w = suku(t2[1]);
          v = besar(t2[1] === '+' ? add(v, w) : add(v, fr(-w.n, w.d)));
        }
      };
      const v = ekspresi();
      const sisa = lihat();
      if (sisa != null) throw new Salah(sisa[0] === ')' ? 'kurung tidak seimbang' : 'perlu tanda operasi di antara bilangan, kurung, dan akar');
      nilai.push(v);
    }
  } catch (e) {
    if (e instanceof Salah) return { ok: false, alasan: e.message };
    throw e;
  }
  if (nilai.some((v) => !eq(v, nilai[0]))) return { ok: false, alasan: `tidak sama (${nilai.map(fstr).join(' ≠ ')})` };
  return { ok: true, nilai: fstr(nilai[0]) };
}

function cekPasang(v: any, placed: Placed[]): Cek | null {
  if (!placed.length) return null;
  const N: number = v.N;
  const papan: Cell[][] = v.papan;
  const baru = new Map(placed.map((x) => [`${x.r},${x.c}`, x]));
  const isi = (r: number, c: number): { s: string; p: number } | null => {
    if (r < 0 || c < 0 || r >= N || c >= N) return null;
    return baru.get(`${r},${c}`) ?? papan[r][c];
  };
  const rows = new Set(placed.map((x) => x.r));
  const cols = new Set(placed.map((x) => x.c));
  const out: Cek = { deret: [], skor: 0, bingo: false };
  if (rows.size > 1 && cols.size > 1) return { ...out, error: 'Keping harus dalam satu baris atau satu kolom.' };
  if (placed.length > 1) {
    if (rows.size === 1) {
      const r = placed[0].r;
      for (let c = Math.min(...cols); c <= Math.max(...cols); c++) if (!isi(r, c)) return { ...out, error: 'Ada celah di antara keping.' };
    } else {
      const c = placed[0].c;
      for (let r = Math.min(...rows); r <= Math.max(...rows); r++) if (!isi(r, c)) return { ...out, error: 'Ada celah di antara keping.' };
    }
  }
  const kosong = papan.every((row) => row.every((x) => !x));
  const [tr, tc] = v.tengah;
  if (kosong && !baru.has(`${tr},${tc}`)) return { ...out, error: 'Langkah pertama harus menutupi bintang di tengah.' };
  if (!kosong && !placed.some((x) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dr, dc]) => papan[x.r + dr]?.[x.c + dc]))) {
    return { ...out, error: 'Keping harus menempel keping yang sudah ada.' };
  }
  const deret = (r: number, c: number, dr: number, dc: number) => {
    while (isi(r - dr, c - dc)) [r, c] = [r - dr, c - dc];
    const sel: [number, number][] = [];
    while (isi(r, c)) {
      sel.push([r, c]);
      [r, c] = [r + dr, c + dc];
    }
    return sel;
  };
  let semua: [number, number][][];
  if (placed.length > 1) {
    const utama: [number, number] = rows.size === 1 ? [0, 1] : [1, 0];
    const lain: [number, number] = rows.size === 1 ? [1, 0] : [0, 1];
    semua = [deret(placed[0].r, placed[0].c, ...utama), ...placed.map((x) => deret(x.r, x.c, ...lain))];
  } else semua = [deret(placed[0].r, placed[0].c, 0, 1), deret(placed[0].r, placed[0].c, 1, 0)];
  semua = semua.filter((d) => d.length >= 2);
  if (!semua.length) return { ...out, error: kosong ? 'Pasang minimal 2 keping.' : 'Keping harus membentuk deret dengan keping lain.' };
  for (const d of semua) {
    const syms = d.map(([r, c]) => isi(r, c)!.s);
    let dasar = 0;
    let kali = 1;
    for (const [r, c] of d) {
      let pt = isi(r, c)!.p;
      if (baru.has(`${r},${c}`)) {
        const k = v.premi[r][c];
        if (k === 'K3') pt *= 3;
        else if (k === 'K2') pt *= 2;
        else if (k === 'E3') kali *= 3;
        else if (k === 'E2') kali *= 2;
      }
      dasar += pt;
    }
    if (v.mode === 'angka') {
      const h = cekPersamaan(syms, !v.pecahan);
      out.deret.push({ teks: syms.map((s) => simbol(s, 'angka')).join(''), skor: dasar * kali, ok: h.ok, alasan: h.alasan, nilai: h.nilai });
    } else out.deret.push({ teks: syms.join('').toUpperCase(), skor: dasar * kali, ok: null });
  }
  out.bingo = placed.length === v.rak_isi;
  out.skor = out.deret.reduce((t, d) => t + d.skor, 0) + (out.bingo ? v.bingo_bonus : 0);
  return out;
}

/* ------------------------------------------------------------------ label petak */
function labelPetak(k: string, mode: string): string {
  if (!k) return '';
  const deret = mode === 'angka' ? 'P' : 'K';
  const keping = mode === 'angka' ? 'K' : 'H';
  return `${k[1]}${k[0] === 'E' ? deret : keping}`;
}

function Legenda({ mode }: { mode: string }) {
  const d = mode === 'angka' ? 'persamaan' : 'kata';
  const k = mode === 'angka' ? 'keping' : 'huruf';
  return (
    <div className="sn-legend">
      <span><i className="p-E3" />×3 {d}</span><span><i className="p-E2" />×2 {d}</span>
      <span><i className="p-K3" />×3 {k}</span><span><i className="p-K2" />×2 {k}</span>
    </div>
  );
}

function TileView({ f, s, p, mode, kecil }: { f: string; s?: string; p: number; mode: string; kecil?: boolean }) {
  const kosong = f === '?';
  const teks = s != null ? simbol(s, mode) : muka(f, mode);
  return (
    <span className={`sn-tile ${kosong ? 'blank' : ''} ${f in PILIHAN ? 'pilih' : ''} ${kecil ? 'kecil' : ''}`}>
      <b className={teks.length > 1 ? 'dua' : ''}>{teks || (kosong ? '' : '')}</b>
      {!kosong && <small>{p}</small>}
    </span>
  );
}

/* ------------------------------------------------------------------ komponen utama */
/** Jam catur: sisa bank waktu (atau lama lewat waktu) seorang pemain. Hitung mundur giliran aktif ada di timer room. */
function jamTeks(v: any, n: string): string {
  if (!v.jam) return '';
  const mmss = (d: number) => `${Math.floor(d / 60)}:${String(Math.floor(d % 60)).padStart(2, '0')}`;
  const lewat = v.lewat?.[n] ?? 0;
  if (lewat > 0) return ` · ⏱ lewat ${mmss(lewat)} (${-10 * Math.ceil(lewat / 60 - 1e-9)})`;
  return ` · ⏱ ${mmss(v.jam[n] ?? 0)}`;
}

export function RSusun({ view: v, names, me, canAct, act, draft, replay }: RenderProps) {
  const mode: string = v.mode;
  const rak: Tile[] = v.rak ?? [];
  const [placed, setPlaced] = useState<Placed[]>([]);
  const [pilih, setPilih] = useState<number | null>(null);          // id keping terpilih di rak
  const [tanya, setTanya] = useState<{ r: number; c: number; id: number } | null>(null);   // pemilih simbol
  const [kursor, setKursor] = useState<{ r: number; c: number; dr: number; dc: number } | null>(null);
  const [tukar, setTukar] = useState<Set<number> | null>(null);
  const [urut, setUrut] = useState<number[]>([]);
  const [zoom, setZoom] = useState(false);
  const boardRef = useRef<HTMLDivElement>(null);
  const wrapRef = useRef<HTMLDivElement>(null);
  const bisa = canAct && !replay && me != null;
  const tunggu = !!v.tunggu_tantang;

  // urutan rak lokal (bisa diacak) mengikuti isi rak dari server
  const rakIds = rak.map((t) => t.id).join(',');
  useEffect(() => {
    setUrut((u) => {
      const ada = new Set(rak.map((t) => t.id));
      const tetap = u.filter((id) => ada.has(id));
      return [...tetap, ...rak.map((t) => t.id).filter((id) => !tetap.includes(id))];
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [rakIds]);
  // langkah berganti: bersihkan pemasangan sementara
  useEffect(() => {
    setPlaced([]);
    setPilih(null);
    setTanya(null);
    setTukar(null);
    setKursor(null);
  }, [v.langkah, rakIds]);

  const rakMap = useMemo(() => new Map(rak.map((t) => [t.id, t])), [rak]);
  const terpakai = new Set(placed.map((x) => x.id));
  const rakTampil = urut.map((id) => rakMap.get(id)).filter((t): t is Tile => !!t);
  const cek = useMemo(() => cekPasang(v, placed), [v, placed]);
  const terakhir = new Set<string>((v.terakhir?.sel ?? []).map(([r, c]: number[]) => `${r},${c}`));
  const N: number = v.N;

  // kirim pilihan sementara supaya dipakai otomatis kalau waktu habis (kalau sah)
  useEffect(() => {
    if (!bisa || !draft || !placed.length) return;
    draft({ pasang: placed.map((x) => [x.r, x.c, x.id, x.s]) });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [placed]);

  const letakkan = (r: number, c: number, t: Tile, s?: string) => {
    if (perluPilih(t.f) && s == null) {
      setTanya({ r, c, id: t.id });
      return false;
    }
    setPlaced((xs) => [...xs, { r, c, id: t.id, s: s ?? t.f, f: t.f, p: t.p }]);
    setPilih(null);
    return true;
  };

  const ketukPetak = (r: number, c: number) => {
    if (!bisa || tunggu) return;
    const ada = placed.find((x) => x.r === r && x.c === c);
    if (ada) {
      setPlaced((xs) => xs.filter((x) => x !== ada));
      return;
    }
    if (v.papan[r][c]) return;
    if (pilih != null) {
      const t = rakMap.get(pilih);
      if (t) letakkan(r, c, t);
      return;
    }
    // tanpa keping terpilih: atur kursor untuk mengetik (ketuk lagi = ganti arah)
    setKursor((k) => (k && k.r === r && k.c === c ? { r, c, dr: k.dc, dc: k.dr } : { r, c, dr: 0, dc: 1 }));
  };

  const ketukRak = (t: Tile) => {
    if (!bisa) return;
    if (tukar) {
      const s = new Set(tukar);
      if (s.has(t.id)) s.delete(t.id);
      else s.add(t.id);
      setTukar(s);
      return;
    }
    if (terpakai.has(t.id)) {
      setPlaced((xs) => xs.filter((x) => x.id !== t.id));
      return;
    }
    setPilih((p) => (p === t.id ? null : t.id));
  };

  const kirim = () => {
    if (!placed.length) return;
    act({ pasang: placed.map((x) => [x.r, x.c, x.id, x.s]) });
  };

  // keyboard: ketik keping di kursor
  const actRef = useRef(act);
  actRef.current = act;
  const kursorRef = useRef(kursor);
  kursorRef.current = kursor;
  const stateRef = useRef({ placed, rakTampil, bisa, tunggu, mode, cek });
  stateRef.current = { placed, rakTampil, bisa, tunggu, mode, cek };
  useEffect(() => {
    if (touchScreen) return;
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null;
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
      const st = stateRef.current;
      if (!st.bisa || st.tunggu || e.ctrlKey || e.metaKey || e.altKey) return;
      const k = kursorRef.current;
      if (e.key === 'Enter') {
        if (st.placed.length) {
          e.preventDefault();
          actRef.current({ pasang: st.placed.map((x) => [x.r, x.c, x.id, x.s]) });
        }
        return;
      }
      if (e.key === 'Escape') {
        setPlaced([]);
        setKursor(null);
        return;
      }
      if (e.key === 'Backspace') {
        const last = st.placed[st.placed.length - 1];
        if (!last) return;
        e.preventDefault();
        setPlaced(st.placed.slice(0, -1));
        if (k) setKursor({ ...k, r: last.r, c: last.c });
        return;
      }
      if (!k) return;
      let key = e.key;
      if (st.mode === 'kata') {
        if (!/^[a-zA-Z]$/.test(key)) return;
        key = key.toLowerCase();
      } else {
        key = ({ '*': KALI, x: KALI, X: KALI, '/': BAGI, ':': BAGI, '−': '-', v: '√', V: '√', r: '√', R: '√' } as Record<string, string>)[key] ?? key;
        const mahir = (v.pilihan_kosong ?? []).includes('^') ? MAHIR : [];
        if (!/^[0-9]$/.test(key) && !['+', '-', KALI, BAGI, '=', ...mahir].includes(key)) return;
      }
      e.preventDefault();
      // cari petak kosong berikutnya mulai dari kursor
      let { r, c } = k;
      const ada = (rr: number, cc: number) => v.papan[rr]?.[cc] || st.placed.some((x) => x.r === rr && x.c === cc);
      while (r < N && c < N && ada(r, c)) [r, c] = [r + k.dr, c + k.dc];
      if (r >= N || c >= N) return;
      const sisa = st.rakTampil.filter((t) => !st.placed.some((x) => x.id === t.id));
      const cocok = sisa.find((t) => t.f === key)
        ?? sisa.find((t) => PILIHAN[t.f]?.includes(key))
        ?? sisa.find((t) => t.f === '?');
      if (!cocok) return;
      setPlaced([...st.placed, { r, c, id: cocok.id, s: key, f: cocok.f, p: cocok.p }]);
      setKursor({ ...k, r: r + k.dr, c: c + k.dc });
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [v.papan, N]);

  // ukuran petak mengikuti lebar papan
  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const ukur = () => {
      const w = el.clientWidth;
      // lebar papan = N petak + (N-1) celah 1px + bingkai 6px
      let cell = Math.floor((Math.min(w, 660) - 6 - (N - 1)) / N);
      // layar lebar: jaga supaya papan + rak muat di layar tanpa banyak menggulir
      if (!touchScreen) cell = Math.min(cell, Math.max(30, Math.floor((window.innerHeight - 400) / N)));
      if (zoom) cell = Math.max(34, Math.floor(w / 10));
      el.style.setProperty('--sn-cell', `${Math.max(18, cell)}px`);
    };
    const ro = new ResizeObserver(ukur);
    ro.observe(el);
    window.addEventListener('resize', ukur);
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', ukur);
    };
  }, [zoom, N]);

  // perbesar: langsung geser ke langkah terakhir (atau bintang tengah)
  useEffect(() => {
    const el = wrapRef.current;
    if (!zoom || !el) return;
    const id = window.requestAnimationFrame(() => {
      const [r, c] = (v.terakhir?.sel?.[0] as number[] | undefined) ?? v.tengah;
      const cell = el.scrollWidth / N;
      el.scrollTo({ left: c * cell - el.clientWidth / 2 + cell / 2, top: r * cell - el.clientHeight / 2 + cell / 2 });
    });
    return () => window.cancelAnimationFrame(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [zoom]);

  const giliranSaya = me != null && v.giliran === names[me];
  const misi = v.misi;
  const tracker: [string, number, number][] = v.isi_set ?? [];

  return (
    <div className="game-grid sn">
      <div className="panel sn-main">
        <div className="row wrap">
          <b>{mode === 'angka' ? '🔢 Susun Angka' : '🔤 Susun Kata'}</b>
          <span className="tag-mini">kantong {v.kantong}</span>
          {v.tantang && <span className="tag-mini">mode tantang</span>}
          {!v.pecahan && mode === 'angka' && <span className="tag-mini">bilangan bulat</span>}
          <span className="spacer" />
          {v.giliran && <span className="hint">giliran <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} /></span>}
        </div>
        <TurnNote canAct={bisa} acted={false} replay={replay} me={me}>
          {tunggu ? 'Pemain sebelumnya menghabiskan kepingnya: tantang atau terima.'
            : touchScreen ? 'Ketuk keping di rak, lalu ketuk petak.' : `Klik keping lalu petak, atau klik petak lalu ketik. Enter = kirim.${(v.pilihan_kosong ?? []).includes('^') ? ' Mahir+: ketik ^ ( ) dan v untuk √.' : ''}`}
        </TurnNote>
        {misi && !v.akhir && <div className="sn-misi">🎯 Misi giliran: <b>{misi.teks}</b> → +{misi.bonus}</div>}
        <div ref={wrapRef} className={`sn-wrap ${zoom ? 'zoom' : ''}`}>
          <div ref={boardRef} className="sn-board" style={{ gridTemplateColumns: `repeat(${N}, var(--sn-cell))` }}>
            {Array.from({ length: N * N }, (_, i) => {
              const r = Math.floor(i / N);
              const c = i % N;
              const cell: Cell = v.papan[r][c];
              const pl = placed.find((x) => x.r === r && x.c === c);
              const k = v.premi[r][c];
              const tengah = r === v.tengah[0] && c === v.tengah[1];
              const isK = kursor && kursor.r === r && kursor.c === c;
              return (
                <button type="button" key={i}
                  className={`sn-cell p-${k || 'x'} ${tengah ? 'star' : ''} ${terakhir.has(`${r},${c}`) ? 'last' : ''} ${pl ? 'new' : ''} ${isK ? `kursor ${kursor!.dr ? 'turun' : 'kanan'}` : ''}`}
                  onClick={() => ketukPetak(r, c)} aria-label={`baris ${r + 1} kolom ${c + 1}`}>
                  {cell ? (
                    <span className="sn-own" style={{ ['--c' as string]: seatColor(cell.o) }}><TileView f={cell.f} s={cell.s} p={cell.p} mode={mode} /></span>
                  ) : pl ? <TileView f={pl.f} s={pl.s} p={pl.p} mode={mode} />
                    : <span className="sn-lbl">{tengah ? '★' : labelPetak(k, mode)}</span>}
                </button>
              );
            })}
          </div>
        </div>
        <Legenda mode={mode} />

        {tanya && (
          <div className="sn-picker" role="dialog" aria-label="Pilih simbol keping">
            <div className="row"><b>Keping ini jadi apa?</b><span className="spacer" /><button type="button" className="btn small" onClick={() => setTanya(null)}>Batal</button></div>
            <div className="sn-pick-grid">
              {(PILIHAN[rakMap.get(tanya.id)?.f ?? ''] ?? v.pilihan_kosong ?? []).map((x: string) => (
                <button type="button" key={x} className="btn" onClick={() => {
                  const t = rakMap.get(tanya.id);
                  if (t) letakkan(tanya.r, tanya.c, t, x);
                  setTanya(null);
                }}>{simbol(x, mode)}</button>
              ))}
            </div>
          </div>
        )}

        {cek && (
          <div className={`sn-preview ${cek.error || cek.deret.some((d) => d.ok === false) ? 'bad' : ''}`}>
            {cek.error ? <span>⚠️ {cek.error}</span> : (
              <>
                {cek.deret.map((d, k) => (
                  <span key={k} className={`sn-deret ${d.ok === false ? 'bad' : d.ok ? 'ok' : ''}`} title={d.alasan}>
                    {d.ok === false ? '✗' : d.ok ? '✓' : '•'} {d.teks}{d.alasan ? ` (${d.alasan})` : ''} <small>{d.skor}</small>
                  </span>
                ))}
                <b className="sn-total">{cek.bingo ? `+${v.bingo_bonus} semua keping! ` : ''}= {cek.skor} poin{mode === 'kata' ? ' (kata dicek saat dikirim)' : ''}</b>
              </>
            )}
          </div>
        )}

        {me != null && !replay && (
          <>
            <div className="sn-rack" aria-label="Rak keping">
              {rakTampil.map((t) => (
                <button type="button" key={t.id} disabled={!bisa}
                  className={`sn-rt ${pilih === t.id ? 'sel' : ''} ${terpakai.has(t.id) ? 'used' : ''} ${tukar?.has(t.id) ? 'tukar' : ''}`}
                  onClick={() => ketukRak(t)} aria-pressed={pilih === t.id}>
                  <TileView f={t.f} p={t.p} mode={mode} />
                </button>
              ))}
              {!rakTampil.length && <span className="hint">Rakmu kosong.</span>}
            </div>
            <div className="row wrap sn-actions">
              {tunggu && giliranSaya ? (
                <>
                  {v.bisa_tantang && <button type="button" className="btn primary" onClick={() => act({ tantang: true })}>⚖️ Tantang</button>}
                  <button type="button" className="btn" onClick={() => act('terima')}>✅ Terima</button>
                </>
              ) : tukar ? (
                <>
                  <button type="button" className="btn primary" disabled={!bisa || !tukar.size || v.kantong < v.tukar_min}
                    onClick={() => act({ tukar: [...tukar] })}>🔁 Tukar {tukar.size} keping</button>
                  <button type="button" className="btn" onClick={() => setTukar(null)}>Batal</button>
                  {v.kantong < v.tukar_min && <span className="hint">Isi kantong kurang dari {v.tukar_min}.</span>}
                </>
              ) : (
                <>
                  <button type="button" className="btn primary" disabled={!bisa || !placed.length || !!cek?.error || cek?.deret.some((d) => d.ok === false)}
                    onClick={kirim}>📤 Kirim{cek && !cek.error ? ` (${cek.skor})` : ''}</button>
                  <button type="button" className="btn" disabled={!placed.length} onClick={() => setPlaced([])}>↩ Tarik</button>
                  <button type="button" className="btn" onClick={() => setUrut((u) => [...u].sort(() => Math.random() - 0.5))}>🔀 Acak</button>
                  <button type="button" className="btn" disabled={!bisa} onClick={() => { setPlaced([]); setTukar(new Set()); }}>🔁 Tukar</button>
                  <button type="button" className="btn" disabled={!bisa} onClick={() => act('lewat')}>⏭ Lewat</button>
                  {v.bisa_tantang && <button type="button" className="btn" onClick={() => act({ tantang: true })}>⚖️ Tantang</button>}
                </>
              )}
              <span className="spacer" />
              <button type="button" className="btn small" onClick={() => setZoom((z) => !z)} aria-pressed={zoom}>{zoom ? '🔍 Kecilkan' : '🔍 Perbesar'}</button>
            </div>
          </>
        )}
        {replay && v.rak_semua && (
          <div className="sn-semua">
            {names.map((n, i) => (
              <div key={n} className="row wrap"><NameChip name={n} idx={i} />
                {(v.rak_semua[n] ?? []).map((t: Tile) => <TileView key={t.id} f={t.f} p={t.p} mode={mode} kecil />)}
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="sn-side">
        <ScoreBoard me={me} title={v.tim ? 'Poin (tim)' : 'Poin'}
          rows={names.map((n, i) => ({ name: n, idx: i, value: v.skor?.[n] ?? 0,
            sub: `${v.tim ? `sendiri ${v.skor_sendiri?.[n] ?? 0} · ` : ''}${v.rak_jumlah?.[n] ?? 0} keping${v.bingo?.[n] ? ` · ${v.bingo[n]}× semua` : ''}${jamTeks(v, n)}`,
            tag: [v.tim ? `Tim ${i % 2 === 0 ? 'A' : 'B'}` : '', v.giliran === n ? '▶' : ''].filter(Boolean).join(' ') || undefined }))
            .sort((a, b) => Number(b.value) - Number(a.value))} />
        {v.terakhir && (
          <div className="panel">
            <h3>Langkah terakhir</h3>
            <p><NameChip name={v.terakhir.pemain} idx={idxOf(names, v.terakhir.pemain)} /> +{v.terakhir.skor}{v.terakhir.bingo ? ' (semua keping!)' : ''}</p>
            <ul className="hist small">
              {(v.terakhir.deret ?? []).map((d: any, k: number) => (
                <li key={k}>{mode === 'kata' ? d.teks.toUpperCase() : d.teks}{d.nilai != null ? ` (= ${d.nilai})` : ''} · {d.skor}
                  {v.terakhir.salah?.includes(d.teks) && <b className="bad"> ✗ tidak sah</b>}</li>
              ))}
            </ul>
          </div>
        )}
        {v.akhir && (
          <div className="panel">
            <h3>Selesai</h3>
            <p className="hint">{v.akhir.cara === 'habis' ? `${v.akhir.oleh} menghabiskan kepingnya.` : 'Semua pemain lewat/tukar 3 kali berturut-turut.'}</p>
            <ul className="hist small">
              {names.map((n) => <li key={n}>{n}: sisa {v.akhir.sisa?.[n] ?? 0} → {(v.akhir.ubah?.[n] ?? 0) >= 0 ? '+' : ''}{v.akhir.ubah?.[n] ?? 0}
                {v.akhir.denda_waktu?.[n] ? ` (termasuk ${v.akhir.denda_waktu[n]} lewat waktu)` : ''}</li>)}
            </ul>
          </div>
        )}
        <div className="panel">
          <h3>Sisa keping {me != null && !replay ? '(belum terlihat olehmu)' : ''}</h3>
          <div className="sn-track">
            {tracker.map(([f, jml]) => {
              const sisa = v.sisa?.[f] ?? 0;
              return (
                <span key={f} className={sisa <= 0 ? 'habis' : ''} title={`${sisa} dari ${jml}`}>
                  <b>{f === '?' ? '□' : muka(f, mode)}</b><small>{sisa}</small>
                </span>
              );
            })}
          </div>
        </div>
        {(v.riwayat ?? []).length > 0 && (
          <div className="panel">
            <h3>Riwayat</h3>
            <ol className="hist small sn-hist">
              {[...v.riwayat].reverse().slice(0, 40).map((h: any) => (
                <li key={h.no}>
                  <NameChip name={h.pemain} idx={idxOf(names, h.pemain)} />{' '}
                  {h.jenis === 'pasang' ? <>{(h.deret ?? []).map((d: string) => (mode === 'kata' ? d.toUpperCase() : d)).join(', ')} <b>+{h.skor}</b>{h.misi ? ` (misi +${h.misi})` : ''}</>
                    : h.jenis === 'tukar' ? `menukar ${h.jumlah} keping`
                      : h.jenis === 'tantang' ? (h.hasil === 'batal' ? `menantang ${h.target}: ${(h.deret ?? []).join(', ').toUpperCase()} tidak sah, langkah dibatalkan (${h.skor})` : `menantang ${h.target} tapi kata sah: kehilangan giliran`)
                        : h.jenis === 'terima' ? 'menerima langkah terakhir' : 'lewat'}
                </li>
              ))}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}

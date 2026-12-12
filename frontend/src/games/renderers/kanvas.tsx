/** Kanvas bersama untuk game menggambar (Coret Berantai, Tebak Coretan).
 *
 * Gambar disimpan sebagai daftar operasi (sama dengan backend/app/games/kanvas.py):
 *   {t:'g', w, s, p:[x0,y0,x1,y1,…]} garis · {t:'i', w, x, y} ember isi · {t:'h'} hapus semua.
 * Resolusi internal 800×600 (rasio 4:3), ditampilkan selebar wadah. Render = putar ulang semua op; hasil semua op kecuali
 * yang terakhir di-cache di kanvas offscreen, jadi coretan yang sedang berjalan (op terakhir) tidak memaksa gambar ulang. */
import { useCallback, useEffect, useRef, useState } from 'react';

export const KW = 800;
export const KH = 600;
export const PALET = ['#1b1b1b', '#ffffff', '#9e9e9e', '#e53935', '#fb8c00', '#fdd835', '#43a047', '#1b5e20', '#4fc3f7',
  '#1e88e5', '#8e24aa', '#f06292', '#795548', '#f5deb3'];
export const NAMA_WARNA = ['hitam', 'putih', 'abu', 'merah', 'oranye', 'kuning', 'hijau', 'hijau tua', 'biru muda', 'biru', 'ungu',
  'pink', 'coklat', 'krem'];
export const TEBAL = [4, 10, 24];
const TOLERANSI = 48;

export type Op = { t: 'g'; w: number; s: number; p: number[] } | { t: 'i'; w: number; x: number; y: number } | { t: 'h' };

function hexRgb(h: string): [number, number, number] {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

/** Ember isi: flood fill scanline dengan toleransi warna (tepi garis yang anti-alias ikut terisi). */
function isi(ctx: CanvasRenderingContext2D, x0: number, y0: number, warna: string) {
  const x = Math.min(KW - 1, Math.max(0, Math.round(x0)));
  const y = Math.min(KH - 1, Math.max(0, Math.round(y0)));
  const img = ctx.getImageData(0, 0, KW, KH);
  const d = img.data;
  const i0 = (y * KW + x) * 4;
  const tr = d[i0], tg = d[i0 + 1], tb = d[i0 + 2];
  const [fr, fg, fb] = hexRgb(warna);
  if (Math.abs(tr - fr) <= 2 && Math.abs(tg - fg) <= 2 && Math.abs(tb - fb) <= 2) return;
  const cocok = (i: number) => Math.abs(d[i] - tr) <= TOLERANSI && Math.abs(d[i + 1] - tg) <= TOLERANSI && Math.abs(d[i + 2] - tb) <= TOLERANSI;
  const seen = new Uint8Array(KW * KH);
  const stack: number[] = [x, y];
  while (stack.length) {
    const sy = stack.pop()!;
    let sx = stack.pop()!;
    let idx = sy * KW + sx;
    while (sx > 0 && !seen[idx - 1] && cocok((idx - 1) * 4)) { sx--; idx--; }
    let atas = false, bawah = false;
    while (sx < KW && !seen[idx] && cocok(idx * 4)) {
      seen[idx] = 1;
      const p = idx * 4;
      d[p] = fr; d[p + 1] = fg; d[p + 2] = fb; d[p + 3] = 255;
      if (sy > 0) {
        const u = idx - KW;
        if (!seen[u] && cocok(u * 4)) { if (!atas) { stack.push(sx, sy - 1); atas = true; } } else atas = false;
      }
      if (sy < KH - 1) {
        const b = idx + KW;
        if (!seen[b] && cocok(b * 4)) { if (!bawah) { stack.push(sx, sy + 1); bawah = true; } } else bawah = false;
      }
      sx++; idx++;
    }
  }
  ctx.putImageData(img, 0, 0);
}

function garis(ctx: CanvasRenderingContext2D, op: { w: number; s: number; p: number[] }) {
  const p = op.p;
  ctx.strokeStyle = ctx.fillStyle = PALET[op.w] ?? '#000';
  const lw = TEBAL[op.s] ?? 10;
  if (p.length <= 2 || (p.length === 4 && p[0] === p[2] && p[1] === p[3])) {
    ctx.beginPath();
    ctx.arc(p[0], p[1], lw / 2, 0, Math.PI * 2);
    ctx.fill();
    return;
  }
  ctx.lineWidth = lw;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(p[0], p[1]);
  for (let i = 2; i < p.length; i += 2) ctx.lineTo(p[i], p[i + 1]);
  ctx.stroke();
}

export function gambarOp(ctx: CanvasRenderingContext2D, op: Op) {
  if (op.t === 'h') {
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, KW, KH);
  } else if (op.t === 'g') garis(ctx, op);
  else if (op.t === 'i') isi(ctx, op.x, op.y, PALET[op.w] ?? '#000');
}

/** Ramer–Douglas–Peucker pada daftar koordinat datar [x0, y0, x1, y1, …]. */
export function sederhanakan(p: number[], eps = 1.5): number[] {
  const n = p.length / 2;
  if (n <= 2) return p.slice();
  const simpan = new Uint8Array(n);
  simpan[0] = simpan[n - 1] = 1;
  const stack: [number, number][] = [[0, n - 1]];
  while (stack.length) {
    const [a, b] = stack.pop()!;
    const ax = p[2 * a], ay = p[2 * a + 1], bx = p[2 * b], by = p[2 * b + 1];
    const dx = bx - ax, dy = by - ay;
    const len = Math.hypot(dx, dy);
    let maks = 0, k = -1;
    for (let i = a + 1; i < b; i++) {
      // ujung yang berimpit (garis tertutup, mis. lingkaran): pakai jarak ke titik ujung, bukan ke garis
      const jarak = len < 1e-6
        ? Math.hypot(p[2 * i] - ax, p[2 * i + 1] - ay)
        : Math.abs(dy * p[2 * i] - dx * p[2 * i + 1] + bx * ay - by * ax) / len;
      if (jarak > maks) { maks = jarak; k = i; }
    }
    if (k >= 0 && maks > eps) {
      simpan[k] = 1;
      stack.push([a, k], [k, b]);
    }
  }
  const out: number[] = [];
  for (let i = 0; i < n; i++) if (simpan[i]) out.push(p[2 * i], p[2 * i + 1]);
  return out;
}

const kunci = (op: Op | undefined) => (op ? JSON.stringify(op) : '');

/** Hook render: cache semua op kecuali yang terakhir, lalu tempel op terakhir di atasnya. */
function useRender(canvas: React.RefObject<HTMLCanvasElement | null>, ops: Op[]) {
  const cache = useRef<{ c: HTMLCanvasElement; n: number; last: string } | null>(null);
  useEffect(() => {
    const el = canvas.current;
    if (!el) return;
    if (!cache.current) {
      const c = document.createElement('canvas');
      c.width = KW;
      c.height = KH;
      cache.current = { c, n: 0, last: '' };
      const cx = c.getContext('2d', { willReadFrequently: true })!;
      cx.fillStyle = '#fff';
      cx.fillRect(0, 0, KW, KH);
    }
    const ch = cache.current;
    const cx = ch.c.getContext('2d', { willReadFrequently: true })!;
    const stabil = Math.max(0, ops.length - 1);
    const sama = ch.n <= stabil && (ch.n === 0 || kunci(ops[ch.n - 1]) === ch.last);
    if (!sama) {
      cx.fillStyle = '#fff';
      cx.fillRect(0, 0, KW, KH);
      ch.n = 0;
    }
    for (let i = ch.n; i < stabil; i++) gambarOp(cx, ops[i]);
    ch.n = stabil;
    ch.last = kunci(ops[stabil - 1]);
    const ctx = el.getContext('2d', { willReadFrequently: true })!;
    ctx.drawImage(ch.c, 0, 0);
    if (ops.length) gambarOp(ctx, ops[ops.length - 1]);
  }, [canvas, ops]);
}

export function Kanvas({ ops, bisaGambar = false, onUbah, onSementara, kecil, label = 'Kanvas gambar' }: {
  ops: Op[];
  bisaGambar?: boolean;
  /** dipanggil setelah satu op selesai (garis diangkat, isi, undo, hapus) */
  onUbah?: (ops: Op[]) => void;
  /** dipanggil tiap ±150 ms selama menggambar garis panjang: ops + garis yang sedang berjalan */
  onSementara?: (ops: Op[]) => void;
  kecil?: boolean;
  label?: string;
}) {
  const ref = useRef<HTMLCanvasElement | null>(null);
  const [alat, setAlat] = useState<'pena' | 'hapus' | 'isi'>('pena');
  const [warna, setWarna] = useState(0);
  const [tebal, setTebal] = useState(1);
  const [coret, setCoret] = useState<number[] | null>(null);
  const coretRef = useRef<number[] | null>(null);
  const kirimSementara = useRef(0);
  const opsRef = useRef(ops);
  opsRef.current = ops;
  const sekarang = coret && coret.length ? [...ops, { t: 'g', w: alat === 'hapus' ? 1 : warna, s: tebal, p: coret } as Op] : ops;
  useRender(ref, sekarang);

  const titik = (e: React.PointerEvent): [number, number] => {
    const r = ref.current!.getBoundingClientRect();
    return [
      Math.min(KW, Math.max(0, Math.round(((e.clientX - r.left) / r.width) * KW))),
      Math.min(KH, Math.max(0, Math.round(((e.clientY - r.top) / r.height) * KH))),
    ];
  };
  const ubah = useCallback((baru: Op[]) => onUbah?.(baru), [onUbah]);

  const turun = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!bisaGambar || (e.pointerType === 'mouse' && e.button !== 0)) return;
    e.preventDefault();
    const [x, y] = titik(e);
    if (alat === 'isi') {
      ubah([...opsRef.current, { t: 'i', w: warna, x: Math.min(KW - 1, x), y: Math.min(KH - 1, y) }]);
      return;
    }
    try {
      e.currentTarget.setPointerCapture(e.pointerId);
    } catch {
      /* abaikan */
    }
    coretRef.current = [x, y];
    setCoret([x, y]);
  };
  const gerak = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const c = coretRef.current;
    if (!c) return;
    const [x, y] = titik(e);
    const lx = c[c.length - 2], ly = c[c.length - 1];
    if (Math.abs(x - lx) + Math.abs(y - ly) < 2) return;
    const baru = [...c, x, y];
    coretRef.current = baru;
    setCoret(baru);
    const now = Date.now();
    if (onSementara && now - kirimSementara.current > 150 && baru.length < 4000) {
      kirimSementara.current = now;
      onSementara([...opsRef.current, { t: 'g', w: alat === 'hapus' ? 1 : warna, s: tebal, p: baru }]);
    }
  };
  const naik = () => {
    const c = coretRef.current;
    if (!c) return;
    coretRef.current = null;
    setCoret(null);
    const p = sederhanakan(c).slice(0, 4000);
    ubah([...opsRef.current, { t: 'g', w: alat === 'hapus' ? 1 : warna, s: tebal, p }]);
  };
  const undo = () => opsRef.current.length && ubah(opsRef.current.slice(0, -1));

  useEffect(() => {
    if (!bisaGambar) return;
    const k = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z' && !(e.target instanceof HTMLInputElement)) {
        e.preventDefault();
        undo();
      }
    };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [bisaGambar]);

  return (
    <div className={`kv ${kecil ? 'kv-kecil' : ''} ${bisaGambar ? 'kv-aktif' : ''}`}>
      <canvas ref={ref} width={KW} height={KH} className={`kv-kanvas alat-${alat}`} aria-label={label} role="img"
        onPointerDown={turun} onPointerMove={gerak} onPointerUp={naik} onPointerCancel={naik} onLostPointerCapture={naik} />
      {bisaGambar && !kecil && (
        <div className="kv-alat" role="toolbar" aria-label="Alat gambar">
          <div className="kv-palet">
            {PALET.map((c, i) => (
              <button key={c} type="button" className={`kv-warna ${warna === i && alat !== 'hapus' ? 'on' : ''}`} style={{ background: c }}
                aria-label={`Warna ${NAMA_WARNA[i]}`} aria-pressed={warna === i} onClick={() => { setWarna(i); if (alat === 'hapus') setAlat('pena'); }} />
            ))}
          </div>
          <div className="kv-baris">
            {TEBAL.map((t, i) => (
              <button key={t} type="button" className={`kv-tebal ${tebal === i ? 'on' : ''}`} aria-label={`Tebal ${['kecil', 'sedang', 'besar'][i]}`}
                aria-pressed={tebal === i} onClick={() => setTebal(i)}><i style={{ width: 4 + i * 6, height: 4 + i * 6 }} /></button>
            ))}
            <span className="kv-sela" />
            <button type="button" className={`btn small ${alat === 'pena' ? 'primary' : ''}`} aria-pressed={alat === 'pena'} onClick={() => setAlat('pena')} title="Pena">✏️</button>
            <button type="button" className={`btn small ${alat === 'hapus' ? 'primary' : ''}`} aria-pressed={alat === 'hapus'} onClick={() => setAlat('hapus')} title="Penghapus">🧽</button>
            <button type="button" className={`btn small ${alat === 'isi' ? 'primary' : ''}`} aria-pressed={alat === 'isi'} onClick={() => setAlat('isi')} title="Ember isi">🪣</button>
            <button type="button" className="btn small" onClick={undo} disabled={!ops.length} title="Batalkan (Ctrl+Z)">↶</button>
            <button type="button" className="btn small" onClick={() => ops.length && ubah([...ops, { t: 'h' }])} disabled={!ops.length} title="Hapus semua">🗑️</button>
          </div>
        </div>
      )}
    </div>
  );
}

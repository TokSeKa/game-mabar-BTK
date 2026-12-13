/** Peta SVG yang bisa diperbesar & digeser: roda mouse, cubit dua jari, seret, dan tombol + − ⟲.
 * Ketukan (tanpa geser) dilaporkan lewat onTap dalam koordinat SVG. Dipakai Tebak Titik dan Rel Nusantara. */
import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';

type VB = { x: number; y: number; w: number; h: number };

export function PetaZoom({ lebar, tinggi, maks = 8, onTap, children, label, kelas = '' }: {
  lebar: number; tinggi: number; maks?: number; onTap?: (x: number, y: number) => void;
  /** skala = ukuran 1 piksel layar dalam satuan SVG (untuk pin/garis yang tetap sama besar saat diperbesar) */
  children: (skala: number) => ReactNode; label: string; kelas?: string;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const [vb, setVb] = useState<VB>({ x: 0, y: 0, w: lebar, h: tinggi });
  const vbRef = useRef(vb);
  vbRef.current = vb;
  const jari = useRef(new Map<number, { x: number; y: number }>());
  const awal = useRef<{ x: number; y: number; geser: boolean; jarak?: number } | null>(null);
  const [lebarLayar, setLebarLayar] = useState(lebar);

  const batasi = useCallback((v: VB): VB => {
    const w = Math.min(lebar, Math.max(lebar / maks, v.w));
    const h = w * tinggi / lebar;
    return { w, h, x: Math.min(lebar - w, Math.max(0, v.x)), y: Math.min(tinggi - h, Math.max(0, v.y)) };
  }, [lebar, tinggi, maks]);

  const keSvg = (cx: number, cy: number) => {
    const el = svg.current;
    if (!el) return { x: 0, y: 0 };
    const m = el.getScreenCTM();
    if (!m) return { x: 0, y: 0 };
    const p = el.createSVGPoint();
    p.x = cx; p.y = cy;
    const q = p.matrixTransform(m.inverse());
    return { x: q.x, y: q.y };
  };

  const zoom = useCallback((f: number, px?: number, py?: number) => {
    const v = vbRef.current;
    const x0 = px ?? v.x + v.w / 2;
    const y0 = py ?? v.y + v.h / 2;
    const w = v.w / f;
    setVb(batasi({ w, h: w * tinggi / lebar, x: x0 - (x0 - v.x) / f, y: y0 - (y0 - v.y) / f }));
  }, [batasi, lebar, tinggi]);

  useEffect(() => {
    const el = svg.current;
    if (!el) return undefined;
    const roda = (e: WheelEvent) => {
      e.preventDefault();
      const p = keSvg(e.clientX, e.clientY);
      zoom(e.deltaY < 0 ? 1.25 : 0.8, p.x, p.y);
    };
    el.addEventListener('wheel', roda, { passive: false });
    const ro = new ResizeObserver(() => setLebarLayar(el.getBoundingClientRect().width || lebar));
    ro.observe(el);
    return () => { el.removeEventListener('wheel', roda); ro.disconnect(); };
  }, [zoom, lebar]);

  const down = (e: React.PointerEvent) => {
    (e.target as Element).setPointerCapture?.(e.pointerId);
    jari.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (jari.current.size === 1) awal.current = { x: e.clientX, y: e.clientY, geser: false };
    else if (jari.current.size === 2) {
      const [a, b] = [...jari.current.values()];
      awal.current = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, geser: true, jarak: Math.hypot(a.x - b.x, a.y - b.y) };
    }
  };
  const move = (e: React.PointerEvent) => {
    const lama = jari.current.get(e.pointerId);
    if (!lama || !awal.current) return;
    const rect = svg.current!.getBoundingClientRect();
    const per = vbRef.current.w / (rect.width || 1);
    if (jari.current.size === 1) {
      const dx = e.clientX - lama.x;
      const dy = e.clientY - lama.y;
      if (Math.hypot(e.clientX - awal.current.x, e.clientY - awal.current.y) > 6) awal.current.geser = true;
      if (awal.current.geser) setVb((v) => batasi({ ...v, x: v.x - dx * per, y: v.y - dy * per }));
    } else if (jari.current.size === 2) {
      jari.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
      const [a, b] = [...jari.current.values()];
      const jarak = Math.hypot(a.x - b.x, a.y - b.y);
      if (awal.current.jarak && jarak > 0) {
        const tengah = keSvg((a.x + b.x) / 2, (a.y + b.y) / 2);
        zoom(jarak / awal.current.jarak, tengah.x, tengah.y);
        awal.current.jarak = jarak;
      }
      return;
    }
    jari.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
  };
  const up = (e: React.PointerEvent) => {
    const satu = jari.current.size === 1;
    jari.current.delete(e.pointerId);
    if (satu && awal.current && !awal.current.geser && onTap) {
      const p = keSvg(e.clientX, e.clientY);
      onTap(p.x, p.y);
    }
    if (jari.current.size === 0) awal.current = null;
    else awal.current = { ...[...jari.current.values()][0], geser: true };
  };

  const skala = vb.w / Math.max(1, lebarLayar);
  return (
    <div className={`peta-zoom ${kelas}`}>
      <svg ref={svg} viewBox={`${vb.x} ${vb.y} ${vb.w} ${vb.h}`} role="application" aria-label={label}
        onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up}
        style={{ touchAction: 'none', aspectRatio: `${lebar} / ${tinggi}` }}>
        {children(skala)}
      </svg>
      <div className="pz-tombol">
        <button type="button" className="btn small" aria-label="perbesar peta" onClick={() => zoom(1.5)}>+</button>
        <button type="button" className="btn small" aria-label="perkecil peta" onClick={() => zoom(1 / 1.5)}>−</button>
        <button type="button" className="btn small" aria-label="peta semula" onClick={() => setVb({ x: 0, y: 0, w: lebar, h: tinggi })}>⟲</button>
      </div>
    </div>
  );
}

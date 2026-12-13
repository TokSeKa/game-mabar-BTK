/** Satu Frekuensi (gaya Wavelength): busur skala, jarum bersama yang bisa diseret, petunjuk. */
import { useEffect, useRef, useState } from 'react';
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';

const CX = 100, CY = 104, R = 92;
const titik = (x: number, r = R) => {
  const a = Math.PI * (1 - x / 100);
  return [CX + r * Math.cos(a), CY - r * Math.sin(a)];
};
function irisan(a: number, b: number) {
  const lo = Math.max(0, a), hi = Math.min(100, b);
  if (hi <= lo) return '';
  const [x1, y1] = titik(lo), [x2, y2] = titik(hi);
  return `M${CX},${CY} L${x1.toFixed(1)},${y1.toFixed(1)} A${R},${R} 0 0 1 ${x2.toFixed(1)},${y2.toFixed(1)} Z`;
}

export function Busur({ jarum, target, kiri, kanan, onGeser, kecil }: {
  jarum: number; target?: number | null; kiri: string; kanan: string; onGeser?: (x: number, selesai: boolean) => void; kecil?: boolean;
}) {
  const ref = useRef<SVGSVGElement>(null);
  const tarik = useRef(false);
  const nilaiDari = (e: React.PointerEvent) => {
    const r = ref.current!.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * 200, y = ((e.clientY - r.top) / r.height) * 120;
    let a = Math.atan2(CY - y, x - CX);
    if (a < 0) a = x < CX ? Math.PI : 0;
    return Math.round(Math.min(100, Math.max(0, 100 * (1 - a / Math.PI))));
  };
  const [jx, jy] = titik(jarum, R - 6);
  return (
    <div className={`fq-busur ${kecil ? 'kecil' : ''}`}>
      <svg ref={ref} viewBox="0 0 200 120" role="slider" aria-label="jarum" aria-valuemin={0} aria-valuemax={100} aria-valuenow={jarum}
        className={onGeser ? 'bisa' : ''}
        onPointerDown={onGeser ? (e) => { tarik.current = true; (e.target as Element).setPointerCapture?.(e.pointerId); onGeser(nilaiDari(e), false); } : undefined}
        onPointerMove={onGeser ? (e) => { if (tarik.current) onGeser(nilaiDari(e), false); } : undefined}
        onPointerUp={onGeser ? (e) => { if (tarik.current) { tarik.current = false; onGeser(nilaiDari(e), true); } } : undefined}
        onPointerCancel={() => { tarik.current = false; }}>
        <path d={irisan(0, 100)} className="fq-latar" />
        {target != null && <>
          <path d={irisan(target - 20, target + 20)} className="fq-z2" />
          <path d={irisan(target - 12, target + 12)} className="fq-z3" />
          <path d={irisan(target - 4, target + 4)} className="fq-z4" />
        </>}
        <line x1={CX} y1={CY} x2={jx} y2={jy} className="fq-jarum" />
        <circle cx={CX} cy={CY} r={7} className="fq-poros" />
        {target != null && !kecil && <>
          <text {...xy(target - 16)} className="fq-angka">2</text><text {...xy(target - 8)} className="fq-angka">3</text>
          <text {...xy(target)} className="fq-angka">4</text><text {...xy(target + 8)} className="fq-angka">3</text>
          <text {...xy(target + 16)} className="fq-angka">2</text>
        </>}
      </svg>
      <div className="fq-label"><span>⬅ {kiri}</span><span>{kanan} ➡</span></div>
    </div>
  );
}
function xy(x: number) {
  if (x < 1 || x > 99) return { x: -50, y: -50 };
  const [a, b] = titik(x, R - 14);
  return { x: a, y: b + 3, textAnchor: 'middle' as const };
}

export function RFrekuensi({ view: v, names, me, canAct, acted, act, replay, pending, jeda }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  // menyeret jarum tetap aktif walau balasan aksi 'geser' sebelumnya belum tiba (canAct sesaat false)
  const bisaGeser = !replay && me != null && !jeda && pending.includes(me);
  const [teks, setTeks] = useResetState<string>('', v.kunci_giliran);
  const [lokal, setLokal] = useState<number | null>(null);
  const kirim = useRef({ menunggu: -1, antre: null as number | null, terakhir: 0 });
  const tim: number[][] = v.tim;
  const t: number = v.giliran_tim;
  const timSaya = me == null ? -1 : tim.findIndex((x) => x.includes(me));
  const peran = me == null ? 'penonton' : me === v.pemberi ? 'pemberi' : timSaya === t ? 'penebak' : 'lawan';
  const r = v.riwayat?.[v.riwayat.length - 1];

  const kirimGeser = (x: number) => {
    const k = kirim.current;
    if ((v.aksi_saya ?? 0) > k.menunggu) { k.menunggu = v.aksi_saya ?? 0; k.antre = null; k.terakhir = Date.now(); act({ geser: x }); } else k.antre = x;
  };
  useEffect(() => {      // aksi geser sebelumnya sudah diterima server → kirim posisi terbaru yang tertunda
    const k = kirim.current;
    if (k.antre != null && (v.aksi_saya ?? 0) > k.menunggu && bisaGeser && v.fase === 'tebak') { const x = k.antre; k.antre = null; k.menunggu = v.aksi_saya; act({ geser: x }); }
  }, [v.aksi_saya]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { setLokal(null); }, [v.jarum, v.kunci_giliran]);
  const onGeser = bisaGeser && v.fase === 'tebak' ? (x: number, selesai: boolean) => {
    setLokal(x);
    if (selesai || Date.now() - kirim.current.terakhir > 150) kirimGeser(x);
    else kirim.current.antre = x;
  } : undefined;

  return (
    <div className="game-grid fq">
      <div className="panel fq-main">
        <div className="row"><b>📻 Ronde {v.ronde}{v.mode === 'koop' ? `/${v.ronde_koop}` : ''}</b>
          <span className="tag-mini">{v.mode === 'koop' ? 'Kerja sama' : `Giliran Tim ${t + 1}`}</span>
          <span className="tag-mini">Pemberi: <b style={{ color: seatColor(v.pemberi) }}>{names[v.pemberi]}</b></span></div>
        <div className="fq-petunjuk">{v.petunjuk ? <>“{v.petunjuk}”</> : <span className="hint">menunggu petunjuk…</span>}</div>
        <Busur jarum={lokal ?? v.jarum} target={v.target} kiri={v.skala[0]} kanan={v.skala[1]} onGeser={onGeser} />
        {v.penggeser != null && v.fase === 'tebak' && <div className="hint">Jarum terakhir digeser {names[v.penggeser]}</div>}

        {peran === 'pemberi' && v.fase === 'petunjuk' && (
          <div className="fq-aksi">
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Kamu pemberi petunjuk. Target ada di zona 4 poin.</TurnNote>
            <form className="row" onSubmit={(e) => { e.preventDefault(); if (teks.trim()) act({ petunjuk: teks }); }}>
              <input className="input" aria-label="Petunjuk" maxLength={40} value={teks} onChange={(e) => setTeks(e.target.value)} placeholder="satu petunjuk, maks 40 huruf" />
              <button type="submit" className="btn primary" disabled={!bisa || !teks.trim()}>Kirim</button>
            </form>
          </div>
        )}
        {peran === 'penebak' && v.fase === 'tebak' && (
          <div className="fq-aksi">
            <TurnNote canAct={bisa} acted={false} replay={replay} me={me}>Seret jarum bersama timmu, lalu Kunci.</TurnNote>
            <button type="button" className="btn primary fq-besar" disabled={!bisa} onClick={() => act({ kunci: true })}>🔒 Kunci di {lokal ?? v.jarum}</button>
          </div>
        )}
        {peran === 'lawan' && v.fase === 'arah' && (
          <div className="fq-aksi">
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Target ada di kiri atau kanan jarum?</TurnNote>
            <div className="row">
              <button type="button" className="btn primary" disabled={!bisa} onClick={() => act({ arah: 'kiri' })}>⬅ Kiri</button>
              <button type="button" className="btn primary" disabled={!bisa} onClick={() => act({ arah: 'kanan' })}>Kanan ➡</button>
              <button type="button" className="btn" disabled={!bisa} onClick={() => act({ arah: null })}>Tidak menebak</button>
            </div>
          </div>
        )}
        {!bisa && !v.selesai && <div className="hint">{v.fase === 'petunjuk' ? `${names[v.pemberi]} sedang memikirkan petunjuk…` : v.fase === 'tebak' ? 'Tim penebak sedang menggeser jarum…' : v.fase === 'arah' ? `Tim lawan menebak arah (${v.sudah_arah.length}/${tim[1 - t]?.length ?? 0})` : ''}</div>}
      </div>

      <div className="side-stack">
        <div className="panel">
          <h3>{v.mode === 'koop' ? 'Skor bersama' : `Skor (menang ${v.target_poin})`}</h3>
          {tim.map((anggota, i) => (
            <div key={i} className={`fq-tim ${i === t ? 'giliran' : ''}`}>
              <div className="row"><b>{v.mode === 'koop' ? 'Tim' : `Tim ${i + 1}`}</b><span className="fq-skor">{v.skor_tim[i]}</span></div>
              <div className="fq-anggota">{anggota.map((p) => <span key={p} className={`chip ${p === me ? 'on' : ''}`} style={{ ['--c' as string]: seatColor(p) }}>{p === v.pemberi ? '🎙️ ' : ''}{names[p]}</span>)}</div>
            </div>
          ))}
        </div>
        {r && (
          <div className="panel fq-lalu">
            <h3>Ronde {r.ronde}: +{r.poin}{r.arah_benar ? ' · lawan +1' : ''}</h3>
            <div className="hint">{r.pemberi}: “{r.petunjuk}” · target {r.target}, jarum {r.jarum}</div>
            <Busur jarum={r.jarum} target={r.target} kiri={r.skala[0]} kanan={r.skala[1]} kecil />
          </div>
        )}
      </div>
    </div>
  );
}

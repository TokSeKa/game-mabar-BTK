/** Congklak: papan 2 × 7 lubang + 2 lumbung; baris bawah selalu milikmu. */
import { useEffect, useState } from 'react';
import { seatColor } from '../hubApi';
import { TurnNote, type RenderProps } from './common';


const milik = (p: number) => (p === 0 ? [0, 1, 2, 3, 4, 5, 6] : [8, 9, 10, 11, 12, 13, 14]);
const lumbung = (p: number) => (p === 0 ? 7 : 15);

function Biji({ n, besar }: { n: number; besar?: boolean }) {
  const titik = Math.min(n, besar ? 24 : 12);
  return (
    <span className="ck-biji">
      <span className="ck-titik">{Array.from({ length: titik }, (_, i) => <i key={i} />)}</span>
      <b>{n}</b>
    </span>
  );
}

/** Jejak sebar langkah terakhir: kursor menyala berpindah ±120 ms per lubang (dipercepat kalau jejaknya panjang). */
function useJejak(t: any): number | null {
  const [pos, setPos] = useState<number | null>(null);
  const kunci = t ? `${t.langkah}:${t.p}` : '';
  useEffect(() => {
    const jejak: number[] = t?.jejak ?? [];
    const diam = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (!jejak.length || diam) { setPos(null); return; }
    const jeda = Math.max(25, Math.min(120, 3000 / jejak.length));
    let k = 0;
    setPos(jejak[0]);
    const id = window.setInterval(() => {
      k += 1;
      if (k >= jejak.length) { window.clearInterval(id); window.setTimeout(() => setPos(null), 250); return; }
      setPos(jejak[k]);
    }, jeda);
    return () => window.clearInterval(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [kunci]);
  return pos;
}

export function RCongklak({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const jalan = useJejak(v.terakhir);
  const bisa = canAct && !replay && me != null;
  const sisi = me ?? 0;
  const lawan = 1 - sisi;
  const bawah = milik(sisi);
  const atas = [...milik(lawan)].reverse();
  const sah: number[] = v.sah ?? [];
  const t = v.terakhir;
  const akhirTeks: Record<string, string> = { lumbung: 'masuk lumbung, main lagi', tembak: 'menembak!', mati: 'berhenti' };
  return (
    <div className="game-grid ck">
      <div className="panel ck-main">
        <div className="row"><b>🛶 Congklak</b>{v.ronde_maks > 1 && <span className="tag-mini">Ronde {v.ronde}/{v.ronde_maks}</span>}{!bisa && !v.selesai && <span className="hint">Giliran <b style={{ color: seatColor(v.giliran) }}>{names[v.giliran]}</b></span>}</div>
        <div className="ck-papan" role="group" aria-label="papan congklak">
          <div className={`ck-lumbung kiri ${jalan === lumbung(lawan) ? 'lewat' : ''}`} style={{ ['--c' as string]: seatColor(lawan) }} aria-label={`lumbung ${names[lawan]}`}><Biji n={v.papan[lumbung(lawan)]} besar /><small>{names[lawan]}</small></div>
          <div className="ck-baris">
            {atas.map((i) => <div key={i} className={`ck-lubang lawan ${jalan === i ? 'lewat' : ''}`}><Biji n={v.papan[i]} /></div>)}
          </div>
          <div className="ck-baris">
            {bawah.map((i, k) => {
              const boleh = bisa && sah.includes(k);
              return (
                <button key={i} type="button" className={`ck-lubang saya ${boleh ? 'boleh' : ''} ${t && t.p === sisi && t.lubang === k ? 'terakhir' : ''} ${jalan === i ? 'lewat' : ''}`}
                  disabled={!boleh} onClick={() => act({ lubang: k })} aria-label={`lubang ${k + 1}, ${v.papan[i]} biji`}>
                  <Biji n={v.papan[i]} />
                </button>
              );
            })}
          </div>
          <div className={`ck-lumbung kanan ${jalan === lumbung(sisi) ? 'lewat' : ''}`} style={{ ['--c' as string]: seatColor(sisi) }} aria-label={`lumbung ${names[sisi]}`}><Biji n={v.papan[lumbung(sisi)]} besar /><small>{me != null ? 'kamu' : names[sisi]}</small></div>
        </div>
        <div className="hint ck-arah">Arah sebar: baris bawah ke kanan → lumbung kanan → baris atas ke kiri (lumbung kiri dilewati).</div>
        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Pilih lubang yang menyala di baris bawah.</TurnNote>
        {t && <div className="ck-terakhir">{names[t.p]}: lubang {t.lubang + 1}{t.berantai ? `, berantai ${t.berantai}×` : ''}, {akhirTeks[t.akhir]} <b>+{t.dapat}</b></div>}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Lumbung</h3>
          <ol className="board">
            {names.map((n, i) => ({ n, i, s: v.lumbung[i] })).sort((a, b) => b.s - a.s).map((r, k) => (
              <li key={r.n} className={`${r.i === me ? 'me' : ''} ${r.i === v.giliran ? 'turn' : ''}`}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span><span className="v">{r.s}</span></li>
            ))}
          </ol>
        </div>
        {v.ronde_maks > 1 && (v.riwayat ?? []).length > 0 && (
          <div className="panel">
            <h3>Total ronde</h3>
            <ol className="board">
              {names.map((n, i) => ({ n, i, s: v.total[i] })).sort((a, b) => b.s - a.s).map((r, k) => (
                <li key={r.n} className={r.i === me ? 'me' : ''}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span><span className="v">{r.s}</span></li>
              ))}
            </ol>
            {(v.riwayat ?? []).length > 0 && <div className="hint">{v.riwayat.map((r: any) => `R${r.ronde}: ${r.lumbung[0]}–${r.lumbung[1]}`).join(' · ')}</div>}
          </div>
        )}
        {(v.log ?? []).length > 0 && <div className="panel"><h3>Langkah terakhir</h3><ol className="hist small">{v.log.slice().reverse().map((x: string, i: number) => <li key={i}>{x}</li>)}</ol></div>}
      </div>
    </div>
  );
}

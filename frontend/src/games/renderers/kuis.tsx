/** Kuis Kilat (gaya Kahoot): soal pilihan ganda, makin cepat benar makin banyak poin. */
import { useEffect, useRef, useState } from 'react';
import { seatColor } from '../hubApi';
import { useResetState, type RenderProps } from './common';

const BENTUK = ['▲', '◆', '●', '■'];
const KAT: Record<string, string> = { umum: 'Umum', indonesia: 'Indonesia', sains: 'Sains', olahraga: 'Olahraga', hiburan: 'Hiburan', bahasa: 'Bahasa', host: 'Soal host' };

export function RKuis({ view: v, names, me, canAct, acted, act, replay, jeda }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [pilih, setPilih] = useResetState<number | null>(null, v.kunci_giliran);
  const mulai = useRef(performance.now());
  const [sisa, setSisa] = useState(v.waktu);
  useEffect(() => { if (!jeda) { mulai.current = performance.now(); setSisa(v.waktu); } }, [v.no, jeda, v.waktu]);
  useEffect(() => {
    if (jeda || v.selesai) return undefined;
    const id = window.setInterval(() => setSisa(Math.max(0, v.waktu - (performance.now() - mulai.current) / 1000)), 200);
    return () => window.clearInterval(id);
  }, [v.no, jeda, v.selesai, v.waktu]);
  const h = v.hasil;
  const tampilHasil = !!h && (jeda || v.selesai || replay);
  const jawab = (i: number) => {
    if (!bisa || pilih != null) return;
    setPilih(i);
    act({ jawab: i, ms: Math.round(performance.now() - mulai.current) });
  };

  return (
    <div className="game-grid kz">
      <div className="panel kz-main">
        {tampilHasil ? (
          <div className="kz-hasil">
            <div className="row"><b>Soal {h.no + 1}/{v.total}</b>{me != null && h.poin[me] > 0 && <span className="tag-mini kz-plus">+{h.poin[me]}</span>}
              {me != null && h.jawab[me] != null && h.jawab[me] !== h.benar && <span className="tag-mini kz-min">salah</span>}
              {me != null && h.jawab[me] == null && <span className="tag-mini">tidak menjawab</span>}</div>
            <div className="kz-soal kecil">{h.q}</div>
            <div className="kz-sebaran">
              {h.pilihan.map((t: string, i: number) => {
                const maks = Math.max(1, ...h.sebaran);
                return (
                  <div key={i} className={`kz-bar w${i} ${i === h.benar ? 'benar' : ''}`}>
                    <span className="kz-bentuk">{BENTUK[i]}</span><span className="kz-teks">{t}{i === h.benar ? ' ✓' : ''}</span>
                    <span className="kz-isi" style={{ width: `${(h.sebaran[i] / maks) * 100}%` }} /><b>{h.sebaran[i]}</b>
                  </div>
                );
              })}
            </div>
            <h3>5 teratas</h3>
            <ol className="board">{h.top.map(([q, sk]: [number, number], k: number) => (
              <li key={q} className={q === me ? 'me' : ''}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(q) }} /><span className="nm">{names[q]}{v.beruntun[q] >= 3 ? ' 🔥' : ''}</span><span className="v">{sk}</span></li>
            ))}</ol>
          </div>
        ) : v.soal ? (
          <>
            <div className="row"><b>Soal {v.no + 1}/{v.total}</b><span className="tag-mini">{KAT[v.soal.k] ?? v.soal.k}</span>
              {me != null && v.beruntun[me] >= 2 && <span className="tag-mini">🔥 {v.beruntun[me]} beruntun</span>}</div>
            <div className="kz-waktu"><i style={{ width: `${(sisa / v.waktu) * 100}%` }} /><span>{Math.ceil(sisa)}</span></div>
            <div className="kz-soal">{v.soal.q}</div>
            <div className="kz-pilihan">
              {v.soal.pilihan.map((t: string, i: number) => (
                <button key={i} type="button" className={`kz-opsi w${i} ${pilih === i ? 'dipilih' : ''} ${pilih != null && pilih !== i ? 'redup' : ''}`}
                  disabled={!bisa || pilih != null || acted} onClick={() => jawab(i)}>
                  <span className="kz-bentuk">{BENTUK[i]}</span><span>{t}</span>
                </button>
              ))}
            </div>
            {(pilih != null || acted) && <div className="hint">Jawaban terkirim. Tunggu yang lain…</div>}
          </>
        ) : null}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Papan skor</h3>
          <ol className="board">
            {names.map((n, i) => ({ n, i, s: v.skor[i] })).sort((a, b) => b.s - a.s).map((r, k) => (
              <li key={r.n} className={r.i === me ? 'me' : ''}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span><span className="v">{r.s}</span></li>
            ))}
          </ol>
        </div>
      </div>
    </div>
  );
}

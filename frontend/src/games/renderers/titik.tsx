/** Tebak Titik Nusantara: petunjuk teks, ketuk peta untuk menaruh pin, Kunci; hasil ronde = garis dari pin ke lokasi benar. */
import { useState } from 'react';
import { seatColor } from '../hubApi';
import { DARAT_INDONESIA, DARAT_LAIN, PETA } from '../aset/indonesia';
import { PetaZoom } from './petazoom';
import { TurnNote, useResetState, type RenderProps } from './common';

const IKON: Record<string, string> = { kota: '🏙️', gunung: '⛰️', wisata: '🏝️', kuliner: '🍲' };
const xy = (t: number[]) => [(t[1] - PETA.bujur0) * PETA.k, (PETA.lintang1 - t[0]) * PETA.k];
const fmt = (n: number) => n.toLocaleString('id-ID');

export function RTitik({ view: v, names, me, canAct, acted, act, draft, replay, jeda }: RenderProps) {
  const [pin, setPin] = useResetState<number[] | null>(null, v.kunci_giliran);
  const [, setUlang] = useState(0);
  const h = v.hasil;
  const tampilHasil = !!h && (jeda || v.selesai || replay);
  const bisa = canAct && !replay && me != null && !jeda && !v.selesai;
  const tap = (x: number, y: number) => {
    if (!bisa || acted) return;
    const lat = Math.round((PETA.lintang1 - y / PETA.k) * 100) / 100;
    const lon = Math.round((x / PETA.k + PETA.bujur0) * 100) / 100;
    if (lat < v.kotak.lintang[0] || lat > v.kotak.lintang[1] || lon < v.kotak.bujur[0] || lon > v.kotak.bujur[1]) return;
    setPin([lat, lon]);
    draft?.({ titik: [lat, lon] });
    setUlang((u) => u + 1);
  };
  const urut = names.map((n, i) => ({ n, i, s: v.skor[i] })).sort((a, b) => b.s - a.s || a.i - b.i);
  return (
    <div className="game-grid tt">
      <div className="panel tt-main">
        <div className="row"><b>📍 Tebak Titik</b><span className="tag-mini">Ronde {Math.min(v.no + (tampilHasil && !v.selesai ? 0 : 1), v.total)}/{v.total}</span></div>
        {tampilHasil ? (
          <div className="tt-petunjuk hasil">
            <small>{IKON[h.jenis]} Jawaban ronde {h.no + 1}</small>
            <b>{h.nama}</b>
            {h.asal && <span>Kota asal: <b>{h.asal}</b></span>}
          </div>
        ) : v.soal && (
          <div className="tt-petunjuk">
            <small>{IKON[v.soal.jenis]} {v.soal.jenis_teks}</small>
            <b>{v.soal.nama}</b>
            <span className="hint">{v.soal.ket}</span>
          </div>
        )}
        <PetaZoom key={tampilHasil ? `h${h.no}` : "main"} lebar={PETA.lebar} tinggi={PETA.tinggi} maks={10} onTap={tap} label="peta Indonesia" kelas="tt-peta">
          {(sk) => (
            <>
              <rect x={0} y={0} width={PETA.lebar} height={PETA.tinggi} className="tt-laut" />
              <path d={DARAT_LAIN} className="tt-darat-lain" />
              <path d={DARAT_INDONESIA} className="tt-darat" strokeWidth={0.6 * sk} />
              {!tampilHasil && pin && (() => {
                const [x, y] = xy(pin);
                return <g className="tt-pin saya"><circle cx={x} cy={y} r={6 * sk} fill={seatColor(me ?? 0)} stroke="#fff" strokeWidth={2 * sk} /></g>;
              })()}
              {tampilHasil && (() => {
                const [bx, by] = xy(h.lokasi);
                return (
                  <g>
                    {h.jawaban.map((t: number[] | null, i: number) => {
                      if (!t) return null;
                      const [x, y] = xy(t);
                      return (
                        <g key={i}>
                          <line x1={x} y1={y} x2={bx} y2={by} stroke={seatColor(i)} strokeWidth={2 * sk} strokeDasharray={`${5 * sk} ${3 * sk}`} />
                          <circle cx={x} cy={y} r={5.5 * sk} fill={seatColor(i)} stroke="#fff" strokeWidth={1.5 * sk} />
                          <text x={x + 8 * sk} y={y + 4 * sk} fontSize={12 * sk} className="tt-label">{names[i]}</text>
                        </g>
                      );
                    })}
                    <text x={bx} y={by + 7 * sk} fontSize={22 * sk} textAnchor="middle" className="tt-benar">★</text>
                  </g>
                );
              })()}
            </>
          )}
        </PetaZoom>
        {bisa && !acted && (
          <div className="row tt-aksi">
            {pin ? <span className="hint">Pin: {pin[0].toFixed(2)}, {pin[1].toFixed(2)}</span> : <span className="hint">Ketuk peta untuk menaruh pin (perbesar dulu supaya tepat).</span>}
            <button type="button" className="btn primary" disabled={!pin} onClick={() => pin && act({ titik: pin })}>📍 Kunci</button>
          </div>
        )}
        {!tampilHasil && <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Taruh pin, lalu tekan Kunci.</TurnNote>}
        {tampilHasil && (
          <ol className="tt-hasil">
            {names.map((n, i) => ({ n, i, d: h.jarak[i], p: h.poin[i] })).sort((a, b) => b.p - a.p || a.i - b.i).map((r) => (
              <li key={r.i} className={r.i === me ? 'me' : ''}>
                <span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span>
                <span className="hint">{r.d == null ? 'tidak menjawab' : `${fmt(Math.round(r.d))} km`}</span><b>+{fmt(r.p)}</b>
              </li>
            ))}
          </ol>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Poin</h3>
          <ol className="board">
            {urut.map((r, k) => (
              <li key={r.i} className={r.i === me ? 'me' : ''}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span><span className="v">{fmt(r.s)}</span></li>
            ))}
          </ol>
        </div>
        {(v.riwayat ?? []).length > 0 && (
          <div className="panel"><h3>Ronde</h3>
            <ol className="hist small">{v.riwayat.slice().reverse().map((r: any) => <li key={r.no}>{r.no + 1}. {r.nama}{me != null ? ` · +${fmt(r.poin[me])}` : ''}</li>)}</ol>
          </div>
        )}
      </div>
    </div>
  );
}

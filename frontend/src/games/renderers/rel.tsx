/** Rel Nusantara: peta Sumatra–Jawa–Bali (zoom/geser), ketuk jalur → dialog bayar, kartu terbuka & tumpukan, tiket. */
import { useMemo, useState } from 'react';
import { seatColor } from '../hubApi';
import { DARAT_INDONESIA } from '../aset/indonesia';
import { REL_JALUR, REL_KOTA, REL_KOTAK, REL_SKALA, type RelJalur } from '../aset/rel_peta';
import { PetaZoom } from './petazoom';
import { TurnNote, useResetState, type RenderProps } from './common';

const WARNA = ['merah', 'oranye', 'kuning', 'hijau', 'biru', 'ungu', 'hitam', 'putih'];
const HEX: Record<string, string> = {
  merah: '#e63946', oranye: '#f08c3a', kuning: '#e9c46a', hijau: '#2a9d8f', biru: '#4a7fc1', ungu: '#8e6bbf', hitam: '#2b2b33',
  putih: '#f1f1f1', abu: '#9aa0a6', loko: '#c9a0ff',
};
const POIN = [0, 1, 2, 4, 7, 10, 15];
const KOTA = Object.fromEntries(REL_KOTA.map((k) => [k.id, k]));
const [OX, OY, LBR, TGI] = REL_KOTAK;

function ujung(j: RelJalur) {
  const a = KOTA[j.a];
  const b = KOTA[j.b];
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const L = Math.hypot(dx, dy);
  const off = j.ganda == null ? 0 : (j.ganda > j.id ? -4.5 : 4.5);
  const nx = -dy / L;
  const ny = dx / L;
  const m = 9;
  return {
    x1: a.x + (dx / L) * m + nx * off, y1: a.y + (dy / L) * m + ny * off,
    x2: b.x - (dx / L) * m + nx * off, y2: b.y - (dy / L) * m + ny * off, L: L - 2 * m,
  };
}

function jarakGaris(px: number, py: number, u: ReturnType<typeof ujung>) {
  const dx = u.x2 - u.x1;
  const dy = u.y2 - u.y1;
  const t = Math.max(0, Math.min(1, ((px - u.x1) * dx + (py - u.y1) * dy) / (dx * dx + dy * dy)));
  return Math.hypot(px - (u.x1 + t * dx), py - (u.y1 + t * dy));
}

function Kartu({ w, n, onClick, label, kecil }: { w: string; n?: number; onClick?: () => void; label?: string; kecil?: boolean }) {
  const isi = <><span className={`rl-kartu-warna ${w}`} style={{ background: HEX[w] }} />{n != null && <b>{n}</b>}{label && <small>{label}</small>}</>;
  return onClick
    ? <button type="button" className={`rl-kartu ${kecil ? 'kecil' : ''}`} onClick={onClick} aria-label={`ambil kartu ${w}`}>{isi}</button>
    : <span className={`rl-kartu ${kecil ? 'kecil' : ''}`} aria-label={`${n ?? ''} kartu ${w}`}>{isi}</span>;
}

export function RRel({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null && !v.selesai;
  const [pilihJalur, setPilihJalur] = useResetState<number | null>(null, v.kunci_giliran);
  const [warnaBayar, setWarnaBayar] = useResetState<string | null>(null, `${v.kunci_giliran}:${pilihJalur}`);
  const [loko, setLoko] = useResetState<number>(0, `${v.kunci_giliran}:${pilihJalur}:${warnaBayar}`);
  const [simpan, setSimpan] = useResetState<number[]>([], v.kunci_giliran);
  const [sorot, setSorot] = useState<number | null>(null);
  const milik: Record<string, number> = v.milik ?? {};
  const kartu: Record<string, number> = v.kartu ?? {};
  const fase: string = v.fase;

  const bolehKlaim = (j: RelJalur): string | null => {
    if (String(j.id) in milik) return 'sudah diklaim';
    if (j.ganda != null && String(j.ganda) in milik) {
      if (!v.ganda_buka) return 'jalur ganda hanya untuk 4–5 pemain';
      if (milik[String(j.ganda)] === me) return 'kamu memiliki jalur kembarannya';
    }
    if (me != null && v.pemain[me].gerbong < j.panjang) return 'gerbong tidak cukup';
    return null;
  };

  const tap = (x: number, y: number) => {
    const px = x + OX;
    const py = y + OY;
    let best: number | null = null;
    let bd = 12;
    for (const j of REL_JALUR) {
      const d = jarakGaris(px, py, ujung(j));
      if (d < bd) { bd = d; best = j.id; }
    }
    if (best != null) setPilihJalur(best);
  };

  const jalur = pilihJalur != null ? REL_JALUR[pilihJalur] : null;
  const alasan = jalur ? bolehKlaim(jalur) : null;
  const warnaPilihan = jalur ? (jalur.warna === 'abu' ? WARNA.filter((w) => (kartu[w] ?? 0) + (kartu.loko ?? 0) >= jalur.panjang && (kartu[w] ?? 0) > 0) : [jalur.warna]) : [];
  const wb = jalur ? (jalur.warna === 'abu' ? (warnaBayar ?? warnaPilihan[0] ?? null) : jalur.warna) : null;
  const lokoMin = jalur && wb ? Math.max(0, jalur.panjang - (kartu[wb] ?? 0)) : jalur ? jalur.panjang : 0;
  const lokoPakai = jalur ? Math.min(Math.max(loko, lokoMin), Math.min(kartu.loko ?? 0, jalur.panjang)) : 0;
  const cukup = jalur ? lokoPakai >= lokoMin && lokoPakai <= (kartu.loko ?? 0) : false;
  const bayar = jalur ? (() => {
    const b: Record<string, number> = {};
    const warnaN = jalur.panjang - lokoPakai;
    if (warnaN > 0 && wb) b[wb] = warnaN;
    if (lokoPakai > 0) b.loko = lokoPakai;
    return b;
  })() : {};
  const bisaBayarSemuaLoko = jalur ? (kartu.loko ?? 0) >= jalur.panjang : false;

  const tiketSaya: any[] = v.tiket ?? [];
  const kotaSorot = useMemo(() => {
    const t = sorot != null ? tiketSaya.find((x) => x.id === sorot) : null;
    return t ? new Set([t.a, t.b]) : new Set<string>();
  }, [sorot, tiketSaya]);

  const urut = names.map((n, i) => ({ n, i, ...v.pemain[i] })).sort((a, b) => b.skor - a.skor || a.i - b.i);
  const tw: any[] | null = v.tawaran;
  return (
    <div className="game-grid rl">
      <div className="panel rl-main">
        <div className="row"><b>🚂 Rel Nusantara</b>
          {!v.selesai && v.giliran != null && <span className="hint">Giliran <b style={{ color: seatColor(v.giliran) }}>{names[v.giliran]}</b>{fase === 'ambil_kedua' ? ' (kartu kedua)' : fase === 'pilih_tiket' ? ' (memilih tiket)' : ''}</span>}
          {fase === 'awal' && <span className="hint">Semua memilih tiket awal…</span>}
          {v.sisa_terakhir != null && !v.selesai && <span className="tag-mini rl-akhir">Putaran terakhir: {v.sisa_terakhir} giliran</span>}
        </div>
        <PetaZoom lebar={LBR} tinggi={TGI} maks={5} onTap={tap} label="peta jalur kereta" kelas="rl-peta">
          {(sk) => (
            <g transform={`translate(${-OX} ${-OY})`}>
              <rect x={OX} y={OY} width={LBR} height={TGI} className="rl-laut" />
              <path d={DARAT_INDONESIA} transform={`scale(${REL_SKALA})`} className="rl-darat" />
              {REL_JALUR.map((j) => {
                const u = ujung(j);
                const p = milik[String(j.id)];
                const gap = 2.5;
                const car = Math.max(2, (u.L - gap * (j.panjang - 1)) / j.panjang);
                const warna = p != null ? seatColor(p) : HEX[j.warna];
                const tutup = p == null && j.ganda != null && String(j.ganda) in milik && !v.ganda_buka;
                return (
                  <g key={j.id} className={`rl-jalur ${pilihJalur === j.id ? 'pilih' : ''} ${tutup ? 'tutup' : ''}`}>
                    <line x1={u.x1} y1={u.y1} x2={u.x2} y2={u.y2} stroke="#0009" strokeWidth={p != null ? 8.5 : 7.5} strokeLinecap="butt"
                      strokeDasharray={`${car} ${gap}`} />
                    <line x1={u.x1} y1={u.y1} x2={u.x2} y2={u.y2} stroke={warna} strokeWidth={p != null ? 6.5 : 5.5} strokeLinecap="butt"
                      strokeDasharray={`${car} ${gap}`} opacity={tutup ? 0.25 : 1} />
                    {pilihJalur === j.id && <line x1={u.x1} y1={u.y1} x2={u.x2} y2={u.y2} stroke="#fff" strokeWidth={Math.max(1.5, 2.5 * sk)} strokeDasharray={`${4 * sk} ${3 * sk}`} />}
                  </g>
                );
              })}
              {REL_KOTA.map((k) => (
                <g key={k.id} className={`rl-kota ${kotaSorot.has(k.id) ? 'sorot' : ''}`}>
                  <circle cx={k.x} cy={k.y} r={kotaSorot.has(k.id) ? 8 : 6} />
                  <text x={k.x + k.lx} y={k.y + k.ly} textAnchor={k.la} fontSize={12}>{k.nama}</text>
                </g>
              ))}
            </g>
          )}
        </PetaZoom>
        {jalur && (
          <div className="rl-dialog" role="dialog" aria-label="klaim jalur">
            <div className="row">
              <b>{KOTA[jalur.a].nama} – {KOTA[jalur.b].nama}</b>
              <Kartu w={jalur.warna} n={jalur.panjang} kecil label={`${jalur.warna} · +${POIN[jalur.panjang]} poin`} />
              {jalur.ket && <span className="hint">{jalur.ket}</span>}
              {String(jalur.id) in milik && <span className="hint">milik <b style={{ color: seatColor(milik[String(jalur.id)]) }}>{names[milik[String(jalur.id)]]}</b></span>}
              <span className="spacer" />
              <button type="button" className="btn small" onClick={() => setPilihJalur(null)}>Tutup</button>
            </div>
            {bisa && fase === 'main' && !alasan && (
              <div className="rl-bayar">
                {jalur.warna === 'abu' && (
                  <div className="row">
                    <span className="hint">Warna:</span>
                    {warnaPilihan.map((w) => <button key={w} type="button" className={`btn small ${wb === w ? 'primary' : ''}`} onClick={() => setWarnaBayar(w)}><Kartu w={w} n={kartu[w]} kecil /></button>)}
                    {!warnaPilihan.length && bisaBayarSemuaLoko && <span className="hint">hanya lokomotif</span>}
                  </div>
                )}
                {(cukup || bisaBayarSemuaLoko) ? (
                  <div className="row">
                    <span className="hint">Bayar:</span>
                    {Object.entries(bayar).map(([w, n]) => <Kartu key={w} w={w} n={n} kecil />)}
                    {(kartu.loko ?? 0) > lokoMin && (
                      <>
                        <button type="button" className="btn small" aria-label="kurangi lokomotif" disabled={lokoPakai <= lokoMin} onClick={() => setLoko(lokoPakai - 1)}>− loko</button>
                        <button type="button" className="btn small" aria-label="tambah lokomotif" disabled={lokoPakai >= Math.min(kartu.loko ?? 0, jalur.panjang)} onClick={() => setLoko(lokoPakai + 1)}>+ loko</button>
                      </>
                    )}
                    <button type="button" className="btn primary" disabled={!cukup} onClick={() => act({ klaim: jalur.id, bayar })}>🚂 Klaim</button>
                  </div>
                ) : <div className="hint">Kartumu belum cukup untuk jalur ini.</div>}
              </div>
            )}
            {bisa && alasan && <div className="hint">Tidak bisa diklaim: {alasan}.</div>}
          </div>
        )}
        {me != null && !v.selesai && tw && (
          <div className="rl-dialog" role="dialog" aria-label="pilih tiket">
            <b>Pilih tiket tujuan (minimal {v.simpan_min})</b>
            <div className="rl-tiket-pilih">
              {tw.map((t: any, i: number) => (
                <label key={t.id} className={`rl-tiket ${simpan.includes(i) ? 'pilih' : ''}`}>
                  <input type="checkbox" checked={simpan.includes(i)} onChange={() => setSimpan(simpan.includes(i) ? simpan.filter((x) => x !== i) : [...simpan, i])} disabled={!bisa} />
                  {KOTA[t.a].nama} → {KOTA[t.b].nama} <b>{t.nilai}</b>
                </label>
              ))}
            </div>
            {bisa && <button type="button" className="btn primary" disabled={simpan.length < v.simpan_min} onClick={() => act({ simpan: [...simpan].sort() })}>Simpan tiket</button>}
          </div>
        )}
        {me != null && !v.selesai && fase !== 'awal' && (
          <div className="rl-ambil">
            <span className="hint">Kartu terbuka:</span>
            {v.terbuka.map((w: string, i: number) => (bisa && (fase === 'main' || (fase === 'ambil_kedua' && w !== 'loko'))
              ? <Kartu key={i} w={w} onClick={() => act({ ambil: i })} label={w === 'loko' ? 'loko' : undefined} />
              : <Kartu key={i} w={w} label={w === 'loko' ? 'loko' : undefined} />))}
            <button type="button" className="btn small" disabled={!bisa || !(fase === 'main' || fase === 'ambil_kedua') || v.dek + v.buang === 0} onClick={() => act({ ambil: 'tumpukan' })}>🂠 Tumpukan ({v.dek})</button>
            <button type="button" className="btn small" disabled={!bisa || fase !== 'main' || v.tiket_dek === 0} onClick={() => act({ tiket: true })}>🎫 Tiket ({v.tiket_dek})</button>
          </div>
        )}
        {me != null && !v.selesai && (
          <div className="rl-tangan">
            <span className="hint">Kartumu:</span>
            {[...WARNA, 'loko'].filter((w) => (kartu[w] ?? 0) > 0).map((w) => <Kartu key={w} w={w} n={kartu[w]} label={w === 'loko' ? 'loko' : undefined} />)}
            <span className="hint">· 🚃 {v.pemain[me].gerbong} gerbong</span>
          </div>
        )}
        {me != null && !v.selesai && <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
          {fase === 'ambil_kedua' ? 'Ambil kartu kedua.' : tw ? 'Pilih tiket.' : 'Ambil 2 kartu, ketuk jalur di peta untuk klaim, atau ambil tiket.'}
        </TurnNote>}
        {v.selesai && v.hasil && (
          <div className="rl-hasil">
            <table>
              <thead><tr><th>Pemain</th><th>Jalur</th><th>Tiket +</th><th>Tiket −</th><th>Terpanjang</th><th>Total</th></tr></thead>
              <tbody>
                {v.hasil.map((r: any, i: number) => (
                  <tr key={i}><td style={{ color: seatColor(i) }}>{names[i]}</td><td>{r.jalur}</td><td>+{r.tiket_plus}</td><td>−{r.tiket_minus}</td>
                    <td>{r.terpanjang}{r.bonus ? ' (+10)' : ''}</td><td><b>{r.total}</b></td></tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Pemain</h3>
          <ol className="board">
            {urut.map((r, k) => (
              <li key={r.i} className={`${r.i === me ? 'me' : ''} ${r.i === v.giliran ? 'turn' : ''}`}>
                <span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} />
                <span className="nm">{r.n} <small className="rl-stat">🚃{r.gerbong} 🂠{r.kartu} 🎫{r.tiket}{r.memilih ? ' · memilih tiket' : ''}</small></span><span className="v">{r.skor}</span>
              </li>
            ))}
          </ol>
        </div>
        {me != null && tiketSaya.length > 0 && (
          <div className="panel">
            <h3>Tiketmu</h3>
            <ul className="rl-tiket-daftar">
              {tiketSaya.map((t) => (
                <li key={t.id} className={t.selesai ? 'selesai' : ''} onMouseEnter={() => setSorot(t.id)} onMouseLeave={() => setSorot(null)}
                  onClick={() => setSorot(sorot === t.id ? null : t.id)}>
                  {t.selesai ? '✅' : '🎫'} {KOTA[t.a].nama} → {KOTA[t.b].nama} <b>{t.nilai}</b>
                </li>
              ))}
            </ul>
          </div>
        )}
        {v.selesai && v.hasil && (
          <div className="panel"><h3>Semua tiket</h3>
            {v.hasil.map((r: any) => r.tiket as any[]).map((ts: any[], i: number) => (
              <div key={i} className="hint"><b style={{ color: seatColor(i) }}>{names[i]}</b>: {ts.map((t) => `${t.selesai ? '✅' : '❌'} ${KOTA[t.a].nama}–${KOTA[t.b].nama} (${t.nilai})`).join(' · ')}</div>
            ))}
          </div>
        )}
        {(v.log ?? []).length > 0 && <div className="panel"><h3>Kejadian</h3><ol className="hist small">{v.log.slice().reverse().map((x: string, i: number) => <li key={i}>{x}</li>)}</ol></div>}
      </div>
    </div>
  );
}

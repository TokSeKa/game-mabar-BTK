/** Pulau Rempah (ala Catan): papan heksagon SVG, bangun jalan/desa/kota, tukar bank & pemain, kartu pembangunan. */
import { seatColor } from '../hubApi';
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

const BAHAN = ['kayu', 'bata', 'rempah', 'padi', 'bijih'];
const EMO: Record<string, string> = { kayu: '🌲', bata: '🧱', rempah: '🌿', padi: '🌾', bijih: '⛰️', gurun: '🏜️' };
const WARNA: Record<string, string> = { kayu: '#3f7d3a', bata: '#b5562f', rempah: '#8fc45a', padi: '#e3c04f', bijih: '#8a8f99', gurun: '#e6d3a1' };
const NAMA_KARTU: Record<string, string> = { ksatria: '⚔️ Ksatria', poin: '⭐ Poin', jalan: '🛣️ Bangun 2 jalan', panen: '🌾 Panen raya', monopoli: '💰 Monopoli' };
const S = 40;

export function RRempah({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const fase: string = v.fase;
  const [mode, setMode] = useResetState<string | null>(null, `${v.langkah}`);
  const [heksRampok, setHeksRampok] = useResetState<number | null>(null, `${v.langkah}`);
  const [beri, setBeri] = useResetState<Record<string, number>>({}, `${v.langkah}`);
  const [minta, setMinta] = useResetState<Record<string, number>>({}, `${v.langkah}`);
  const [bankBeri, setBankBeri] = useResetState('kayu', `${v.langkah}`);
  const [bankMinta, setBankMinta] = useResetState('bata', `${v.langkah}`);
  const [pilihPanen, setPilihPanen] = useResetState<string[]>([], `${v.langkah}`);
  const bahan: Record<string, number> = v.bahan ?? {};
  const sah = v.sah ?? {};
  const mampu = (b: Record<string, number>) => Object.entries(b).every(([k, x]) => (bahan[k] ?? 0) >= x);
  const target = fase === 'setup_desa' ? 'desa' : fase === 'setup_jalan' ? 'jalan' : fase === 'perampok' ? 'heks' : mode;
  const daftarSah = new Set<number>(bisa && target ? sah[target] ?? [] : []);
  const xs = (v.simpul ?? []).map((p: any) => p.x);
  const ys = (v.simpul ?? []).map((p: any) => p.y);
  const kotak = `${(Math.min(...xs) - 0.9) * S} ${(Math.min(...ys) - 0.9) * S} ${(Math.max(...xs) - Math.min(...xs) + 1.8) * S} ${(Math.max(...ys) - Math.min(...ys) + 1.8) * S}`;
  const warnaP = (n: string) => seatColor(idxOf(names, n));
  const kartuMain = (v.kartu_saya ?? []).filter((k: any) => !k.baru && k.k !== 'poin');

  const klikSimpul = (i: number) => {
    if (!daftarSah.has(i)) return;
    if (fase === 'setup_desa') act({ desa: i });
    else if (mode === 'desa' || mode === 'kota') act({ bangun: mode, di: i });
  };
  const klikSisi = (i: number) => {
    if (!daftarSah.has(i)) return;
    if (fase === 'setup_jalan') act({ jalan: i });
    else if (mode === 'jalan') act({ bangun: 'jalan', di: i });
  };
  const klikHeks = (h: number) => {
    if (!(bisa && fase === 'perampok' && daftarSah.has(h))) return;
    const korban: string[] = v.korban?.[String(h)] ?? [];
    if (korban.length === 0) act({ rampok: h, korban: null });
    else if (korban.length === 1) act({ rampok: h, korban: idxOf(names, korban[0]) });
    else setHeksRampok(h);
  };
  const ubah = (obj: Record<string, number>, set: (x: Record<string, number>) => void, b: string, d: number) =>
    set({ ...obj, [b]: Math.max(0, (obj[b] ?? 0) + d) });

  return (
    <div className="game-grid pr">
      <div className="panel">
        <div className="row">
          <span className="hint">giliran <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} /></span>
          {v.dadu && <span className="tag-mini">🎲 {v.dadu[0]} + {v.dadu[1]} = {v.dadu[0] + v.dadu[1]}</span>}
          <span className="spacer" />
          {me != null && <b>⭐ {v.poin_saya}/{v.target}</b>}
        </div>
        {me != null && (
          <div className="pr-bahan">{BAHAN.map((b) => <span key={b}>{EMO[b]} <b>{bahan[b] ?? 0}</b></span>)}
            {(v.kartu_saya ?? []).length > 0 && <span className="hint">kartu: {(v.kartu_saya as any[]).map((k) => NAMA_KARTU[k.k] + (k.baru ? ' (baru)' : '')).join(', ')}</span>}
          </div>
        )}
        <svg className="pr-papan" viewBox={kotak}>
          {(v.heks ?? []).map((h: any, i: number) => {
            const pts = Array.from({ length: 6 }, (_, k) => {
              const a = ((60 * k - 30) * Math.PI) / 180;
              return `${(h.x + Math.cos(a) * 0.97) * S},${(h.y + Math.sin(a) * 0.97) * S}`;
            }).join(' ');
            const pilih = bisa && fase === 'perampok' && daftarSah.has(i);
            return (
              <g key={i} onClick={() => klikHeks(i)} className={pilih ? 'pr-klik' : ''}>
                <polygon points={pts} fill={WARNA[h.bahan]} stroke={pilih ? '#ffd34d' : '#2b2418'} strokeWidth={pilih ? 3 : 1.5} />
                <text x={h.x * S} y={(h.y - 0.42) * S} textAnchor="middle" fontSize={15}>{EMO[h.bahan]}</text>
                {h.angka && <>
                  <circle cx={h.x * S} cy={(h.y + 0.12) * S} r={12} fill="#f6ecd2" />
                  <text x={h.x * S} y={(h.y + 0.12) * S + 5} textAnchor="middle" fontSize={14} fontWeight={800} fill={h.angka === 6 || h.angka === 8 ? '#c0392b' : '#2b2418'}>{h.angka}</text>
                </>}
                {v.perampok === i && <text x={h.x * S} y={(h.y + 0.62) * S} textAnchor="middle" fontSize={16}>🦹</text>}
              </g>
            );
          })}
          {Object.entries(v.pelabuhan ?? {}).map(([e, j]: [string, any]) => {
            const [a, b] = v.sisi[Number(e)];
            const p1 = v.simpul[a];
            const p2 = v.simpul[b];
            const mx = (p1.x + p2.x) / 2;
            const my = (p1.y + p2.y) / 2;
            const d = Math.hypot(mx, my) || 1;
            return <text key={e} x={(mx + (mx / d) * 0.45) * S} y={(my + (my / d) * 0.45) * S + 4} textAnchor="middle" fontSize={10} fontWeight={800} fill="#fff">{j === '3:1' ? '3:1' : `2:1${EMO[j]}`}</text>;
          })}
          {(v.sisi ?? []).map(([a, b]: number[], i: number) => {
            const p1 = v.simpul[a];
            const p2 = v.simpul[b];
            const milik = v.jalan?.[i];
            const sahIni = daftarSah.has(i) && (target === 'jalan');
            if (!milik && !sahIni) return null;
            return <line key={i} x1={p1.x * S} y1={p1.y * S} x2={p2.x * S} y2={p2.y * S} className={sahIni ? 'pr-klik' : ''}
              stroke={milik ? warnaP(milik) : '#ffffffaa'} strokeWidth={milik ? 7 : 9} strokeLinecap="round" strokeDasharray={milik ? undefined : '4 4'}
              onClick={() => klikSisi(i)} />;
          })}
          {(v.simpul ?? []).map((p: any, i: number) => {
            const bg = v.bangunan?.[i];
            const sahIni = daftarSah.has(i) && (target === 'desa' || target === 'kota');
            if (bg) {
              const w = bg.t === 'kota' ? 15 : 11;
              return <rect key={i} x={p.x * S - w / 2} y={p.y * S - w / 2} width={w} height={w} rx={bg.t === 'kota' ? 2 : 6}
                fill={warnaP(bg.p)} stroke={sahIni ? '#ffd34d' : '#111'} strokeWidth={sahIni ? 3 : 1.5} className={sahIni ? 'pr-klik' : ''} onClick={() => klikSimpul(i)} />;
            }
            return sahIni ? <circle key={i} cx={p.x * S} cy={p.y * S} r={7} fill="#ffffffcc" stroke="#ffd34d" strokeWidth={2} className="pr-klik" onClick={() => klikSimpul(i)} /> : null;
          })}
        </svg>

        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
          {fase === 'setup_desa' ? 'Pasang desa di titik putih.' : fase === 'setup_jalan' ? 'Pasang jalan menempel desamu.' : fase === 'awal' ? 'Lempar dadu.' : fase === 'perampok' ? 'Ketuk heksagon untuk memindahkan perampok.' : fase === 'tawaran' ? 'Ada tawaran tukar.' : 'Bangun, tukar, atau selesaikan giliran.'}
        </TurnNote>
        {bisa && fase === 'awal' && (
          <div className="row">
            <button type="button" className="btn big primary" onClick={() => act('lempar')}>🎲 Lempar dadu</button>
            {!v.sudah_kartu && kartuMain.some((k: any) => k.k === 'ksatria') && <button type="button" className="btn" onClick={() => act({ kartu: 'ksatria' })}>⚔️ Mainkan Ksatria dulu</button>}
          </div>
        )}
        {bisa && fase === 'perampok' && heksRampok != null && (
          <div className="row"><span>Curi dari:</span>{(v.korban?.[String(heksRampok)] ?? []).map((n: string) => (
            <button key={n} type="button" className="btn" onClick={() => act({ rampok: heksRampok, korban: idxOf(names, n) })}><NameChip name={n} idx={idxOf(names, n)} /></button>
          ))}</div>
        )}
        {fase === 'tawaran' && v.tawaran && (
          <div className="pr-tawar">
            <b>{v.tawaran.oleh}</b> menawarkan {Object.entries(v.tawaran.beri).map(([b, x]) => `${x}${EMO[b]}`).join(' ')} untuk {Object.entries(v.tawaran.minta).map(([b, x]) => `${x}${EMO[b]}`).join(' ')}
            {bisa && <div className="row"><button type="button" className="btn primary" disabled={!mampu(v.tawaran.minta)} onClick={() => act('terima')}>Terima</button><button type="button" className="btn" onClick={() => act('tolak')}>Tolak</button></div>}
          </div>
        )}
        {bisa && fase === 'utama' && (
          <div className="pr-aksi">
            <div className="row">
              {(['jalan', 'desa', 'kota'] as const).map((j) => (
                <button key={j} type="button" className={`btn small ${mode === j ? 'primary' : ''}`}
                  disabled={!((j === 'jalan' && v.gratis_jalan > 0) || mampu(v.biaya[j])) || !(sah[j] ?? []).length}
                  onClick={() => setMode(mode === j ? null : j)}>
                  {j === 'jalan' ? '🛣️' : j === 'desa' ? '🏠' : '🏙️'} {j}{j === 'jalan' && v.gratis_jalan > 0 ? ` (gratis ${v.gratis_jalan})` : ''}
                </button>
              ))}
              <button type="button" className="btn small" disabled={!mampu(v.biaya.kartu)} onClick={() => act({ bangun: 'kartu' })}>🃏 Beli kartu</button>
              <span className="spacer" />
              <button type="button" className="btn primary" onClick={() => act('selesai')}>Selesai giliran ➡️</button>
            </div>
            {mode && <p className="hint">Ketuk tanda kuning/putih di papan untuk membangun {mode}.</p>}
            <div className="row">
              <span className="hint">Bank:</span>
              <select className="input" value={bankBeri} onChange={(e) => setBankBeri(e.target.value)}>{BAHAN.map((b) => <option key={b} value={b}>{v.rasio?.[b]} {EMO[b]}</option>)}</select>
              <span>→</span>
              <select className="input" value={bankMinta} onChange={(e) => setBankMinta(e.target.value)}>{BAHAN.map((b) => <option key={b} value={b}>1 {EMO[b]}</option>)}</select>
              <button type="button" className="btn small" disabled={bankBeri === bankMinta || (bahan[bankBeri] ?? 0) < (v.rasio?.[bankBeri] ?? 4)} onClick={() => act({ bank: { beri: bankBeri, minta: bankMinta } })}>Tukar</button>
            </div>
            <div className="pr-tawar">
              <span className="hint">Tawarkan ke pemain lain (sepakati dulu di Discord):</span>
              {[['Beri', beri, setBeri], ['Minta', minta, setMinta]].map(([label, obj, set]: any) => (
                <div key={label} className="row"><span className="pr-lbl">{label}</span>{BAHAN.map((b) => (
                  <span key={b} className="pr-hitung"><button type="button" onClick={() => ubah(obj, set, b, -1)}>−</button>{EMO[b]}{obj[b] ?? 0}<button type="button" onClick={() => ubah(obj, set, b, 1)}>+</button></span>
                ))}</div>
              ))}
              <button type="button" className="btn small" disabled={!Object.values(beri).some(Boolean) || !Object.values(minta).some(Boolean) || !mampu(beri)} onClick={() => act({ tawar: { beri, minta } })}>Kirim tawaran</button>
            </div>
            {!v.sudah_kartu && kartuMain.length > 0 && (
              <div className="row">
                {kartuMain.some((k: any) => k.k === 'ksatria') && <button type="button" className="btn small" onClick={() => act({ kartu: 'ksatria' })}>⚔️ Ksatria</button>}
                {kartuMain.some((k: any) => k.k === 'jalan') && <button type="button" className="btn small" onClick={() => act({ kartu: 'jalan' })}>🛣️ 2 jalan gratis</button>}
                {kartuMain.some((k: any) => k.k === 'monopoli') && BAHAN.map((b) => <button key={b} type="button" className="btn small" onClick={() => act({ kartu: 'monopoli', bahan: b })}>💰 Monopoli {EMO[b]}</button>)}
                {kartuMain.some((k: any) => k.k === 'panen') && (
                  <span className="row">{BAHAN.map((b) => <button key={b} type="button" className="btn small" onClick={() => {
                    const x = [...pilihPanen, b];
                    if (x.length === 2) act({ kartu: 'panen', ambil: x }); else setPilihPanen(x);
                  }}>🌾+{EMO[b]}</button>)}{pilihPanen.length === 1 && <span className="hint">pilih 1 lagi</span>}</span>
                )}
              </div>
            )}
          </div>
        )}
        {v.pemenang && <h2>🏆 {v.pemenang} menang!</h2>}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Pemain</h3>
          {(v.pemain ?? []).map((p: any, i: number) => (
            <div key={p.nama} className={`row pr-p ${v.giliran === p.nama ? 'turn' : ''}`}>
              <NameChip name={p.nama} idx={i} /><b>⭐{p.poin}</b>
              <span className="hint">🂠{p.kartu} · 🃏{p.kartu_dev} · ⚔️{p.ksatria} · 🛣️{p.jalan_panjang}{p.jalan_terpanjang ? ' (terpanjang)' : ''}{p.pasukan_terbesar ? ' · pasukan terbesar' : ''}</span>
            </div>
          ))}
          <p className="hint">Biaya: 🛣️ 🌲🧱 · 🏠 🌲🧱🌿🌾 · 🏙️ 🌾🌾⛰️⛰️⛰️ · 🃏 🌿🌾⛰️</p>
        </div>
        <div className="panel">
          <h3>Kejadian</h3>
          <ul className="hist small">{[...(v.riwayat ?? [])].reverse().map((t: string, k: number) => <li key={k}>{t}</li>)}</ul>
        </div>
      </div>
    </div>
  );
}

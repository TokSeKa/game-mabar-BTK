/** Ubin Keraton (gaya Azul) dengan lima motif batik buatan sendiri. */
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';

const NAMA = ['Kawung', 'Parang', 'Truntum', 'Mega Mendung', 'Sidomukti'];
const LANTAI = [-1, -1, -2, -2, -2, -3, -3];
const kolom = (r: number, w: number) => (w + r) % 5;

export function Ubin({ w, samar, kecil }: { w: number | 'token'; samar?: boolean; kecil?: boolean }) {
  if (w === 'token') return <span className={`ub-ubin token ${kecil ? 'kecil' : ''}`} aria-label="token pembuka">1</span>;
  return (
    <svg className={`ub-ubin m${w} ${samar ? 'samar' : ''} ${kecil ? 'kecil' : ''}`} viewBox="0 0 24 24" aria-label={NAMA[w]}>
      <rect width="24" height="24" rx="3" className="ub-dasar" />
      {w === 0 && <g className="ub-gambar">{[[12, 6], [12, 18], [6, 12], [18, 12]].map(([x, y]) => <ellipse key={`${x}${y}`} cx={x} cy={y} rx={x === 12 ? 3 : 5} ry={x === 12 ? 5 : 3} />)}<circle cx="12" cy="12" r="1.3" /></g>}
      {w === 1 && <g className="ub-garis">{[-12, -4, 4, 12].map((d) => <path key={d} d={`M${d},24 Q${d + 8},14 ${d + 6},12 T${d + 14},0`} />)}</g>}
      {w === 2 && <g className="ub-gambar">{[[6, 6], [18, 6], [6, 18], [18, 18], [12, 12]].map(([x, y]) => <g key={`${x}${y}`}><circle cx={x} cy={y} r="1.6" /><circle cx={x - 3} cy={y} r=".9" /><circle cx={x + 3} cy={y} r=".9" /><circle cx={x} cy={y - 3} r=".9" /><circle cx={x} cy={y + 3} r=".9" /></g>)}</g>}
      {w === 3 && <g className="ub-garis tebal"><path d="M2,17 q4,-6 8,0 q4,-8 9,-1 q3,-3 4,2" /><path d="M4,11 q3,-4 6,0 q3,-5 7,-1" /></g>}
      {w === 4 && <g className="ub-garis"><path d="M12,2 L22,12 L12,22 L2,12 Z" /><path d="M12,7 L17,12 L12,17 L7,12 Z" /><circle cx="12" cy="12" r="1.5" className="ub-isi" /></g>}
    </svg>
  );
}

function Papan({ pp, me, kecil, pilihW, bisa, onBaris }: { pp: any; me?: boolean; kecil?: boolean; pilihW: number | null; bisa: boolean; onBaris?: (r: number | 'lantai') => void }) {
  const sah = (r: number) => pilihW != null && (pp.pola[r][0] == null || pp.pola[r][0] === pilihW) && pp.pola[r][1] < r + 1 && !pp.dinding[r][kolom(r, pilihW)];
  return (
    <div className={`ub-papan ${kecil ? 'kecil' : ''} ${me ? 'saya' : ''}`}>
      <div className="ub-atas">
        <div className="ub-pola">
          {[0, 1, 2, 3, 4].map((r) => {
            const [w, j] = pp.pola[r];
            const nyala = bisa && sah(r);
            return (
              <button key={r} type="button" className={`ub-baris ${nyala ? 'nyala' : ''}`} disabled={!nyala} onClick={() => onBaris?.(r)} aria-label={`baris ${r + 1}`}>
                {Array.from({ length: r + 1 }, (_, i) => r - i).map((i) => (
                  <span key={i} className="ub-slot">{i < j && w != null ? <Ubin w={w} kecil={kecil} /> : null}</span>
                ))}
              </button>
            );
          })}
        </div>
        <div className="ub-dinding">
          {[0, 1, 2, 3, 4].map((r) => [0, 1, 2, 3, 4].map((c) => (
            <span key={`${r}${c}`} className="ub-slot"><Ubin w={(c - r + 5) % 5} samar={!pp.dinding[r][c]} kecil={kecil} /></span>
          )))}
        </div>
      </div>
      <button type="button" className={`ub-lantai ${bisa && pilihW != null ? 'nyala' : ''}`} disabled={!(bisa && pilihW != null)} onClick={() => onBaris?.('lantai')} aria-label="lantai">
        {LANTAI.map((m, i) => <span key={i} className="ub-slot"><small>{m}</small>{pp.lantai[i] != null && <Ubin w={pp.lantai[i]} kecil={kecil} />}</span>)}
      </button>
    </div>
  );
}

export function RUbin({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [pilih, setPilih] = useResetState<{ dari: number | 'tengah'; warna: number } | null>(null, v.kunci_giliran);
  const ambil = (dari: number | 'tengah', warna: number) => { if (bisa) setPilih(pilih && pilih.dari === dari && pilih.warna === warna ? null : { dari, warna }); };
  const g: number = v.giliran;
  const kelompok = (isi: number[]) => [0, 1, 2, 3, 4].filter((w) => isi.includes(w));
  return (
    <div className="game-grid ub">
      <div className="panel ub-main">
        <div className="row"><b>🏯 Ronde {v.ronde}</b><span className="tag-mini">kantong {v.kantong} · kotak {v.kotak}</span>
          {!bisa && <span className="hint">Giliran <b style={{ color: seatColor(g) }}>{names[g]}</b></span>}</div>
        <div className="ub-pabrik-list">
          {v.pabrik.map((f: number[], i: number) => (
            <div key={i} className={`ub-pabrik ${f.length ? '' : 'kosong'}`} aria-label={`pabrik ${i + 1}`}>
              {f.map((w, k) => (
                <button key={k} type="button" className={`ub-ambil ${pilih?.dari === i && pilih.warna === w ? 'on' : ''}`} disabled={!bisa} onClick={() => ambil(i, w)}><Ubin w={w} /></button>
              ))}
            </div>
          ))}
          <div className="ub-tengah" aria-label="tengah">
            {v.token_di_tengah && <Ubin w="token" />}
            {kelompok(v.tengah).map((w) => (
              <button key={w} type="button" className={`ub-ambil grup ${pilih?.dari === 'tengah' && pilih.warna === w ? 'on' : ''}`} disabled={!bisa} onClick={() => ambil('tengah', w)}>
                <Ubin w={w} /><b>×{v.tengah.filter((x: number) => x === w).length}</b>
              </button>
            ))}
            {!v.tengah.length && !v.token_di_tengah && <span className="hint">tengah kosong</span>}
          </div>
        </div>
        {me != null && (
          <>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
              {pilih ? `${NAMA[pilih.warna]} dipilih: ketuk baris pola yang menyala, atau lantai.` : 'Ketuk ubin di pabrik atau tengah.'}
            </TurnNote>
            <div className="row"><b>{names[me]}</b><span className="ub-skor">{v.papan[me].skor} poin</span></div>
            <Papan pp={v.papan[me]} me pilihW={pilih?.warna ?? null} bisa={bisa}
              onBaris={(r) => pilih && act({ dari: pilih.dari, warna: pilih.warna, ke: r })} />
          </>
        )}
      </div>
      <div className="side-stack">
        {names.map((n, i) => (i === me ? null : (
          <div key={n} className={`panel ub-lawan ${i === g ? 'giliran' : ''}`}>
            <div className="row"><span className="dot" style={{ ['--c' as string]: seatColor(i) }} /><b>{n}</b><span className="ub-skor">{v.papan[i].skor}</span></div>
            <Papan pp={v.papan[i]} kecil pilihW={null} bisa={false} />
          </div>
        )))}
        {(v.log ?? []).length > 0 && (
          <div className="panel"><h3>Langkah terakhir</h3><ol className="hist small">{v.log.slice(-4).reverse().map((t: string, i: number) => <li key={i}>{t}</li>)}</ol></div>
        )}
      </div>
    </div>
  );
}

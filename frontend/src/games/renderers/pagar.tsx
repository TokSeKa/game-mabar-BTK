/** Adu Pagar (ala Quoridor): papan 9×9 dengan alur pagar. Ketuk kotak hijau untuk melangkah, atau pilih mode pagar,
 * ketuk kotak (titik kiri-atas pagar) untuk pratinjau, ketuk lagi untuk memasang. */
import { seatColor } from '../hubApi';
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

const PANAH: Record<string, string> = { atas: '⬆️', bawah: '⬇️', kiri: '⬅️', kanan: '➡️' };

export function RPagar({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const N: number = v.N ?? 9;
  const bisa = canAct && !replay && me != null;
  const saya = me != null ? names[me] : null;
  const [mode, setMode] = useResetState<'jalan' | 'h' | 'v'>('jalan', `${v.langkah}`);
  const [calon, setCalon] = useResetState<[number, number] | null>(null, `${v.langkah}`);
  const sah = new Set<string>((v.langkah_sah ?? []).map(([r, c]: number[]) => `${r},${c}`));
  const pos: Record<string, number[]> = v.pos ?? {};
  const siapa: Record<string, string> = Object.fromEntries(Object.entries(pos).map(([n, [r, c]]) => [`${r},${c}`, n]));
  const track = Array.from({ length: 2 * N - 1 }, (_, i) => (i % 2 === 0 ? 'var(--pg-c)' : 'var(--pg-g)')).join(' ');
  const terakhirPagar = v.terakhir?.pagar ? `${v.terakhir.pagar.join(',')}` : '';

  const klik = (r: number, c: number) => {
    if (!bisa) return;
    if (mode === 'jalan') {
      if (sah.has(`${r},${c}`)) act({ jalan: [r, c] });
      return;
    }
    const a: [number, number] = [Math.min(r, N - 2), Math.min(c, N - 2)];
    if (calon && calon[0] === a[0] && calon[1] === a[1]) act({ pagar: [a[0], a[1], mode] });
    else setCalon(a);
  };
  const gayaPagar = (r: number, c: number, o: string) =>
    o === 'h' ? { gridRow: 2 * r + 2, gridColumn: `${2 * c + 1} / span 3` } : { gridColumn: 2 * c + 2, gridRow: `${2 * r + 1} / span 3` };

  return (
    <div className="game-grid pg">
      <div className="panel">
        <div className="row">
          {v.pemenang ? <h2>🏆 {v.pemenang} sampai duluan!</h2> : <span className="hint">giliran {v.giliran && <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} />}</span>}
          <span className="spacer" />
          {saya && <span className="tag-mini">pagarmu: {v.sisa?.[saya]}</span>}
        </div>
        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Melangkah atau pasang pagar.</TurnNote>
        {bisa && (
          <div className="row">
            <button type="button" className={`btn small ${mode === 'jalan' ? 'primary' : ''}`} onClick={() => { setMode('jalan'); setCalon(null); }}>🚶 Jalan</button>
            <button type="button" className={`btn small ${mode === 'h' ? 'primary' : ''}`} disabled={!v.sisa?.[saya!]} onClick={() => { setMode('h'); setCalon(null); }}>━ Pagar mendatar</button>
            <button type="button" className={`btn small ${mode === 'v' ? 'primary' : ''}`} disabled={!v.sisa?.[saya!]} onClick={() => { setMode('v'); setCalon(null); }}>┃ Pagar tegak</button>
            {calon && mode !== 'jalan' && <button type="button" className="btn small primary" onClick={() => act({ pagar: [calon[0], calon[1], mode] })}>Pasang di sini</button>}
          </div>
        )}
        {bisa && mode !== 'jalan' && <p className="hint">Ketuk kotak untuk pratinjau pagar (mulai dari kotak itu ke kanan/bawah), ketuk lagi untuk memasang.</p>}
        <div className="pg-wadah">
          <div className="pg-papan" style={{ gridTemplateColumns: track, gridTemplateRows: track }}>
            {Array.from({ length: N * N }, (_, k) => {
              const r = Math.floor(k / N);
              const c = k % N;
              const n = siapa[`${r},${c}`];
              const bisaJalan = bisa && mode === 'jalan' && sah.has(`${r},${c}`);
              return (
                <button key={k} type="button" className={`pg-sel ${bisaJalan ? 'sah' : ''}`} style={{ gridRow: 2 * r + 1, gridColumn: 2 * c + 1 }}
                  onClick={() => klik(r, c)}>
                  {n && <span className="pg-bidak" style={{ background: seatColor(idxOf(names, n)) }}>{n.slice(0, 1).toUpperCase()}</span>}
                </button>
              );
            })}
            {(v.pagar ?? []).map(([r, c, o]: [number, number, string], k: number) => (
              <div key={`p${k}`} className={`pg-pagar ${o} ${`${r},${c},${o}` === terakhirPagar ? 'baru' : ''}`} style={gayaPagar(r, c, o)} />
            ))}
            {calon && mode !== 'jalan' && <div className={`pg-pagar ${mode} calon`} style={gayaPagar(calon[0], calon[1], mode)} />}
          </div>
        </div>
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Pemain</h3>
          {names.map((n, i) => (
            <div key={n} className={`row pg-info ${v.giliran === n ? 'turn' : ''}`}>
              <span className="pg-bidak kecil" style={{ background: seatColor(i) }}>{n.slice(0, 1).toUpperCase()}</span>
              <NameChip name={n} idx={i} />
              <span className="hint">ke {PANAH[v.tujuan?.[n]] ?? ''} · {v.jarak?.[n]} langkah lagi · pagar {v.sisa?.[n]}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

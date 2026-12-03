/** Rebutan Lauk: ambil satu kartu dari tangan, oper sisanya. Meja semua pemain terlihat. */
import { NameChip, ScoreBoard, TurnNote, idxOf, scoreRows, type RenderProps } from './common';

function Kartu({ t, kartu, onClick, kecil }: { t: string; kartu: any; onClick?: () => void; kecil?: boolean }) {
  const k = kartu?.[t] ?? { nama: t, emoji: '?' };
  if (kecil) return <span className={`lk-mini lk-${t.replace(/\d/, '')}`} title={`${k.nama}: ${k.ket}`}>{k.emoji}{k.ikon ? <sub>{k.ikon}</sub> : null}</span>;
  return (
    <button type="button" className={`lk-kartu lk-${t.replace(/\d/, '')}`} disabled={!onClick} onClick={onClick}>
      <span className="lk-emo">{k.emoji}</span><b>{k.nama}{k.ikon ? ` ×${k.ikon}` : ''}</b><small>{k.ket}</small>
    </button>
  );
}

export function RLauk({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const lalu = (v.riwayat ?? []).at(-1);
  const urut = ['lauk', 'tempe', 'sate', 'bakwan', 'kerupuk'];

  return (
    <div className="game-grid lk">
      <div className="panel">
        <div className="row">
          <b>Ronde {v.ronde}/{v.ronde_total}</b>
          <span className="tag-mini">tangan dioper {v.arah > 0 ? 'ke kanan ➡️' : 'ke kiri ⬅️'}</span>
        </div>
        {me != null && !v.selesai && (
          <>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Ambil satu kartu.</TurnNote>
            <div className="lk-tangan">
              {(v.tangan_saya ?? []).map((t: string, i: number) => (
                <Kartu key={i} t={t} kartu={v.kartu} onClick={bisa ? () => act({ ambil: i }) : undefined} />
              ))}
            </div>
            {v.tangan_datang && (
              <p className="hint">Tangan berikutnya (dari {v.tangan_datang.dari}): {v.tangan_datang.kartu.map((t: string, i: number) => <Kartu key={i} t={t} kartu={v.kartu} kecil />)}</p>
            )}
          </>
        )}
        <h3>Meja</h3>
        <div className="lk-meja">
          {names.map((n, i) => (
            <div key={n} className="lk-baris">
              <NameChip name={n} idx={i} />
              <span className="lk-isi">{(v.meja?.[n] ?? []).map((t: string, k: number) => <Kartu key={k} t={t} kartu={v.kartu} kecil />)}</span>
              <span className="hint">🍧 {v.es?.[n] ?? 0}</span>
            </div>
          ))}
        </div>
        {lalu && (
          <div className="lk-hasil">
            <h3>Hasil ronde {lalu.ronde}</h3>
            <table className="lk-tabel">
              <thead><tr><th /> {urut.map((k) => <th key={k}>{k}</th>)}{lalu.es && <th>es</th>}<th>total</th></tr></thead>
              <tbody>
                {names.map((n) => (
                  <tr key={n}><td><NameChip name={n} idx={idxOf(names, n)} /></td>
                    {urut.map((k) => <td key={k}>{lalu.hasil?.[n]?.[k] ?? 0}</td>)}
                    {lalu.es && <td>{lalu.es[n]}</td>}
                    <td><b>{(lalu.hasil?.[n]?.total ?? 0) + (lalu.es?.[n] ?? 0)}</b></td></tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <div className="side-stack">
        <ScoreBoard rows={scoreRows(names, v.skor ?? {}, 0)} me={me} title="Poin" />
        <div className="panel">
          <h3>Nilai kartu</h3>
          <ul className="hist small">
            {Object.entries(v.kartu ?? {}).filter(([t]) => t !== 'kerupuk1' && t !== 'kerupuk3').map(([t, k]: [string, any]) => (
              <li key={t}>{k.emoji} <b>{k.nama}</b> {t === 'kerupuk2' ? '×1–×3 (mayoritas: +6 / +3)' : k.ket}</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

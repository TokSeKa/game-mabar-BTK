/** Panjat Pinang (gaya Can't Stop): 11 tiang, 4 dadu, berani berhenti sebelum jatuh. */
import { seatColor } from '../hubApi';
import { TurnNote, type RenderProps } from './common';

const KOLOM = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
const MATA = ['', '⚀', '⚁', '⚂', '⚃', '⚄', '⚅'];

export function RPinang({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const g: number = v.giliran;
  const sem: Record<string, number> = v.sementara ?? {};
  return (
    <div className="game-grid pp">
      <div className="panel pp-main">
        <div className="pp-tiang-wrap" role="img" aria-label="Tiang pinang">
          {KOLOM.map((t) => {
            const k = String(t);
            const h: number = v.tinggi[k];
            const pemilik = v.milik[k];
            return (
              <div key={t} className={`pp-tiang ${pemilik != null ? 'dikuasai' : ''}`} style={pemilik != null ? { ['--c' as string]: seatColor(pemilik) } : undefined}>
                <div className="pp-hadiah" title={pemilik != null ? `milik ${names[pemilik]}` : 'hadiah'}>{v.hadiah[k]}</div>
                {Array.from({ length: h }, (_, i) => h - i).map((lv) => (
                  <div key={lv} className="pp-sel">
                    {names.map((_, q) => (v.posisi[q][k] === lv ? <span key={q} className="pp-bidak" style={{ ['--c' as string]: seatColor(q) }} /> : null))}
                    {sem[k] === lv && <span className="pp-bendera" style={{ ['--c' as string]: seatColor(g) }}>⚑</span>}
                  </div>
                ))}
                <div className="pp-no">{t}</div>
              </div>
            );
          })}
        </div>

        <div className="pp-kontrol">
          <div className="pp-dadu">{(v.dadu ?? []).map((d: number, i: number) => <span key={i} aria-label={`dadu ${d}`}>{MATA[d]}</span>)}</div>
          <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
            {v.fase === 'lempar' ? 'Giliranmu: lempar 4 dadu.' : v.fase === 'pilih' ? 'Pilih pasangan jumlah.' : `Lanjut melempar atau berhenti? (${v.n_lempar} lemparan sukses)`}
          </TurnNote>
          {!bisa && <div className="hint">Giliran <b style={{ color: seatColor(g) }}>{names[g]}</b>{v.n_lempar ? ` · ${v.n_lempar} lemparan sukses` : ''}</div>}
          {bisa && v.fase === 'lempar' && <button type="button" className="btn primary pp-besar" onClick={() => act({ lempar: true })}>🎲 Lempar</button>}
          {bisa && v.fase === 'pilih' && (
            <div className="pp-pilihan">{v.pilihan.map((c: number[]) => (
              <button key={c.join('-')} type="button" className="btn primary" onClick={() => act({ pilih: c })}>{c.join(' + ')}</button>
            ))}</div>
          )}
          {bisa && v.fase === 'lanjut' && (
            <div className="row">
              <button type="button" className="btn primary pp-besar" onClick={() => act({ lanjut: true })}>🎲 Lanjut</button>
              <button type="button" className="btn good pp-besar" onClick={() => act({ berhenti: true })}>✋ Berhenti</button>
            </div>
          )}
        </div>
      </div>

      <div className="side-stack">
        <div className="panel">
          <h3>Tiang dikuasai</h3>
          <ol className="board">
            {names.map((n, i) => ({ n, i, s: v.dikuasai[i] })).sort((a, b) => b.s - a.s).map((r, k) => (
              <li key={r.n} className={`${r.i === me ? 'me' : ''} ${r.i === g ? 'turn' : ''}`}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span>
                <span className="v">{KOLOM.filter((t) => v.milik[String(t)] === r.i).map((t) => v.hadiah[String(t)]).join('') || '0'}</span></li>
            ))}
          </ol>
        </div>
        {(v.log ?? []).length > 0 && (
          <div className="panel">
            <h3>Langkah terakhir</h3>
            <ol className="hist small">{v.log.slice().reverse().map((t: string, i: number) => <li key={i}>{t}</li>)}</ol>
          </div>
        )}
      </div>
    </div>
  );
}

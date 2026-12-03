/** Dadu Bohong: dadu rahasia, tawaran naik terus, lalu BOHONG! atau TEPAT! */
import { useState } from 'react';
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

const MUKA = ['', '⚀', '⚁', '⚂', '⚃', '⚄', '⚅'];

function Dadu({ d, nyala }: { d: number; nyala?: boolean }) {
  return <span className={`dd-dadu ${nyala ? 'nyala' : ''}`}>{MUKA[d]}</span>;
}

export function RDadu({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const akhir = (v.tawaran ?? []).at(-1);
  const saran = akhir ? (akhir.angka < 6 && akhir.angka !== 1 ? [akhir.jumlah, akhir.angka + 1] : [akhir.jumlah + 1, 2]) : [1, 2];
  const [jumlah, setJumlah] = useResetState<number>(saran[0], `${v.langkah}`);
  const [angka, setAngka] = useResetState<number>(saran[1], `${v.langkah}`);
  const [lihat, setLihat] = useState(0);
  const buka = (v.riwayat ?? []).at(-1 - lihat);
  const hitung = (d: number) => buka && (d === buka.angka || (v.joker && buka.angka !== 1 && d === 1));

  return (
    <div className="game-grid dd">
      <div className="panel">
        <div className="row">
          <b>Ronde {v.ronde}</b>
          <span className="tag-mini">🎲 {v.total} dadu di meja</span>
          {v.joker && <span className="tag-mini">⚀ = joker</span>}
          <span className="spacer" />
          {v.giliran && <span className="hint">giliran <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} /></span>}
        </div>
        {me != null && (
          <div className="dd-saya">
            <span className="hint">Dadumu</span>
            <div className="dd-baris">{(v.dadu_saya ?? []).map((d: number, i: number) => <Dadu key={i} d={d} />)}</div>
            {!v.jumlah_saya && <span className="hint">Dadumu habis. Kamu sudah keluar.</span>}
          </div>
        )}
        <div className="dd-pemain">
          {names.map((n, i) => (
            <div key={n} className={`dd-p ${v.giliran === n ? 'turn' : ''} ${(v.hidup ?? []).includes(n) ? '' : 'out'}`}>
              <NameChip name={n} idx={i} />
              <span>{v.jumlah ? `${v.jumlah[n]} 🎲` : (v.hidup ?? []).includes(n) ? '? 🎲' : 'keluar'}</span>
            </div>
          ))}
        </div>
        <div className="dd-tawaran">
          {akhir ? (
            <p>Tawaran terakhir: <NameChip name={akhir.pemain} idx={idxOf(names, akhir.pemain)} /> bilang ada minimal <b className="dd-besar">{akhir.jumlah}× <Dadu d={akhir.angka} /></b></p>
          ) : <p className="hint">Belum ada tawaran di ronde ini.</p>}
        </div>
        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>{akhir ? 'Naikkan tawaran, atau tuduh BOHONG.' : 'Buka dengan tawaran.'}</TurnNote>
        {bisa && (
          <div className="dd-aksi">
            <div className="row">
              <button type="button" className="btn" onClick={() => setJumlah(Math.max(1, jumlah - 1))}>−</button>
              <b className="dd-besar">{jumlah}×</b>
              <button type="button" className="btn" onClick={() => setJumlah(Math.min(v.total, jumlah + 1))}>+</button>
              <span className="spacer" />
              {[1, 2, 3, 4, 5, 6].map((f) => (
                <button key={f} type="button" className={`dd-pilih ${angka === f ? 'sel' : ''}`} onClick={() => setAngka(f)}><Dadu d={f} /></button>
              ))}
            </div>
            <div className="row">
              <button type="button" className="btn primary big" onClick={() => act({ tawar: [jumlah, angka] })}>Tawar {jumlah}× {MUKA[angka]}</button>
              {akhir && <button type="button" className="btn big bad" onClick={() => act('bohong')}>BOHONG!</button>}
              {akhir && v.tepat && <button type="button" className="btn big" onClick={() => act('tepat')}>TEPAT!</button>}
            </div>
          </div>
        )}
        {buka && (
          <div className="dd-buka">
            <div className="row">
              <h3>Buka dadu ronde {buka.ronde}</h3>
              <span className="spacer" />
              {(v.riwayat ?? []).length > 1 && (
                <>
                  <button type="button" className="btn small" disabled={lihat >= (v.riwayat ?? []).length - 1} onClick={() => setLihat(lihat + 1)}>◀</button>
                  <button type="button" className="btn small" disabled={lihat === 0} onClick={() => setLihat(lihat - 1)}>▶</button>
                </>
              )}
            </div>
            <p>{buka.oleh} {buka.cara === 'bohong' ? `menuduh ${buka.penawar} bohong` : 'bilang TEPAT'} atas {buka.jumlah}× {MUKA[buka.angka]} → ternyata ada <b>{buka.ada}</b>.
              {' '}{Object.entries(buka.ubah ?? {}).map(([n, d]) => `${n} ${Number(d) > 0 ? '+1' : Number(d) < 0 ? '−1' : '±0'} dadu`).join(', ')}</p>
            {Object.entries(buka.dadu ?? {}).map(([n, dd]: [string, any]) => (
              <div key={n} className="row"><NameChip name={n} idx={idxOf(names, n)} />
                <span className="dd-baris kecil">{(dd as number[]).map((d, i) => <Dadu key={i} d={d} nyala={!!hitung(d)} />)}</span></div>
            ))}
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Tawaran ronde ini</h3>
          <ul className="hist small">
            {[...(v.tawaran ?? [])].reverse().map((t: any, k: number) => (
              <li key={k}><NameChip name={t.pemain} idx={idxOf(names, t.pemain)} /> {t.jumlah}× <Dadu d={t.angka} /></li>
            ))}
          </ul>
        </div>
        {(v.keluar ?? []).length > 0 && <div className="panel"><h3>Keluar</h3><p>{(v.keluar as string[]).join(', ')}</p></div>}
      </div>
    </div>
  );
}

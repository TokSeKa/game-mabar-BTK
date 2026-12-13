/** Serigala Semalam (gaya One Night Ultimate Werewolf). */
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';

export const PERAN: Record<string, [string, string]> = {
  serigala: ['🐺', 'Serigala'], kaki: ['😈', 'Kaki Tangan'], peramal: ['🔮', 'Peramal'], pencuri: ['🦹', 'Pencuri'],
  onar: ['🌀', 'Pembuat Onar'], pemabuk: ['🍺', 'Pemabuk'], insomnia: ['😳', 'Insomnia'], badut: ['🤡', 'Badut'], warga: ['🧑‍🌾', 'Warga'],
};
const KET: Record<string, string> = {
  serigala: 'Jangan sampai ketahuan. Kalau sendirian, kamu boleh mengintip 1 kartu tengah.',
  kaki: 'Kamu tim serigala. Kamu tahu siapa serigalanya; bantu mereka lolos.',
  peramal: 'Lihat kartu 1 pemain, atau 2 kartu tengah.', pencuri: 'Tukar kartumu dengan kartu pemain lain, lalu lihat kartu barumu.',
  onar: 'Tukar kartu dua pemain lain tanpa melihatnya.', pemabuk: 'Tukar kartumu dengan 1 kartu tengah tanpa melihat.',
  insomnia: 'Di akhir malam kamu melihat kartumu lagi.', badut: 'Kamu menang kalau kamu yang mati!', warga: 'Cari serigalanya.',
};

export function KartuPeran({ r, kecil }: { r: string; kecil?: boolean }) {
  const [e, n] = PERAN[r] ?? ['❓', r];
  return <span className={`sg-kartu ${kecil ? 'kecil' : ''} r-${r}`}><span className="sg-emoji">{e}</span><b>{n}</b></span>;
}

function AwalAkhir({ a, b }: { a: string; b: string }) {
  return <span className="sg-aa"><KartuPeran r={a} kecil />{a !== b && <><span className="sg-panah">→</span><KartuPeran r={b} kecil /></>}</span>;
}

export function RSerigala({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [pilih, setPilih] = useResetState<number[]>([], v.kunci_giliran);
  const [mode, setMode] = useResetState<'pemain' | 'tengah'>('pemain', v.kunci_giliran);
  const lain = names.map((n, i) => ({ n, i })).filter((x) => x.i !== me);
  const toggle = (i: number, maks: number) => setPilih(pilih.includes(i) ? pilih.filter((x) => x !== i) : [...pilih, i].slice(-maks));
  const aksi = v.aksi_malam as string | undefined;
  const h = v.hasil;

  const tombolPemain = (maks: number) => (
    <div className="sg-pilihan">
      {lain.map((x) => (
        <button key={x.i} type="button" className={`chip ${pilih.includes(x.i) ? 'on' : ''}`} style={{ ['--c' as string]: seatColor(x.i) }}
          disabled={!bisa} onClick={() => toggle(x.i, maks)} aria-pressed={pilih.includes(x.i)}>{x.n}</button>
      ))}
    </div>
  );
  const tombolTengah = (maks: number) => (
    <div className="sg-pilihan">
      {[0, 1, 2].map((t) => (
        <button key={t} type="button" className={`sg-tengah ${pilih.includes(t) ? 'on' : ''}`} disabled={!bisa}
          onClick={() => toggle(t, maks)} aria-pressed={pilih.includes(t)}>🂠 Tengah {t + 1}</button>
      ))}
    </div>
  );

  return (
    <div className="game-grid sg">
      <div className="panel sg-main">
        <div className="row"><b>🌙 Malam {v.malam_ke}/{v.malam}</b><span className="tag-mini">{({ kartu: 'lihat kartu', malam: 'malam', siang: 'siang (diskusi)', vote: 'voting', hasil: 'hasil' } as Record<string, string>)[v.fase] ?? v.fase}</span></div>
        {me != null && v.peran_saya && v.fase !== 'hasil' && (
          <div className="sg-saya">
            <KartuPeran r={v.peran_saya} />
            <p className="hint">{KET[v.peran_saya]}</p>
          </div>
        )}
        {v.fase === 'kartu' && me != null && (
          <><TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Ingat kartumu, lalu tekan Siap.</TurnNote>
            <button type="button" className="btn primary" disabled={!bisa} onClick={() => act({ siap: true })}>Siap</button></>
        )}
        {v.fase === 'malam' && me != null && (
          <div className="sg-aksi">
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Semua menekan sesuatu malam ini supaya tidak ketahuan.</TurnNote>
            {aksi === 'tidur' && <button type="button" className="btn primary" disabled={!bisa} onClick={() => act({ tidur: true })}>😴 Tidur</button>}
            {aksi === 'intip' && <>{tombolTengah(1)}<button type="button" className="btn primary" disabled={!bisa || pilih.length !== 1} onClick={() => act({ intip: pilih[0] })}>Intip</button></>}
            {aksi === 'tengah' && <>{tombolTengah(1)}<button type="button" className="btn primary" disabled={!bisa || pilih.length !== 1} onClick={() => act({ tengah: pilih[0] })}>Tukar (tanpa melihat)</button></>}
            {aksi === 'lihat' && (
              <>
                <div className="row"><button type="button" className={`btn small ${mode === 'pemain' ? 'primary' : ''}`} onClick={() => { setMode('pemain'); setPilih([]); }}>1 pemain</button>
                  <button type="button" className={`btn small ${mode === 'tengah' ? 'primary' : ''}`} onClick={() => { setMode('tengah'); setPilih([]); }}>2 kartu tengah</button></div>
                {mode === 'pemain' ? tombolPemain(1) : tombolTengah(2)}
                <button type="button" className="btn primary" disabled={!bisa || pilih.length !== (mode === 'pemain' ? 1 : 2)}
                  onClick={() => act(mode === 'pemain' ? { lihat_pemain: pilih[0] } : { lihat_tengah: pilih })}>Lihat</button>
              </>
            )}
            {aksi === 'curi' && <>{tombolPemain(1)}<div className="row"><button type="button" className="btn primary" disabled={!bisa || pilih.length !== 1} onClick={() => act({ curi: pilih[0] })}>Curi</button>
              <button type="button" className="btn" disabled={!bisa} onClick={() => act({ curi: null })}>Tidak mencuri</button></div></>}
            {aksi === 'tukar' && <>{tombolPemain(2)}<div className="row"><button type="button" className="btn primary" disabled={!bisa || pilih.length !== 2} onClick={() => act({ tukar: pilih })}>Tukar</button>
              <button type="button" className="btn" disabled={!bisa} onClick={() => act({ tukar: null })}>Tidak menukar</button></div></>}
          </div>
        )}
        {(v.fase === 'siang' || v.fase === 'vote') && me != null && (v.info_saya ?? []).length > 0 && (
          <div className="sg-info"><b>🌙 Info malammu</b>{v.info_saya.map((t: string, i: number) => <div key={i}>{t}</div>)}</div>
        )}
        {v.fase === 'siang' && me != null && (
          <><TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Diskusi di Discord. Tekan Siap voting kalau sudah.</TurnNote>
            <button type="button" className="btn primary" disabled={!bisa} onClick={() => act({ siap: true })}>🗳️ Siap voting</button></>
        )}
        {v.fase === 'vote' && me != null && (
          <><TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Tunjuk siapa yang menurutmu serigala.</TurnNote>
            {tombolPemain(1)}
            <div className="row"><button type="button" className="btn bad" disabled={!bisa || pilih.length !== 1} onClick={() => act({ pilih: pilih[0] })}>Tunjuk</button>
              <button type="button" className="btn" disabled={!bisa} onClick={() => act({ pilih: null })}>Abstain</button></div></>
        )}
        {h && (
          <div className="sg-hasil">
            <h3>Hasil malam {h.malam}: {h.tim.length ? `menang ${h.tim.map((t: string) => ({ warga: 'Warga', serigala: 'Tim Serigala', badut: 'Badut', kaki: 'Kaki Tangan' } as Record<string, string>)[t]).join(' & ')}` : 'tidak ada yang menang'}</h3>
            <p>{h.mati.length ? <>💀 Mati: <b>{h.mati.map((q: number) => names[q]).join(', ')}</b></> : 'Tidak ada yang mati.'}</p>
            <div className="table-wrap">
              <table className="tbl">
                <thead><tr><th>Pemain</th><th>Kartu awal → akhir</th><th>Pilih</th></tr></thead>
                <tbody>
                  {names.map((n, i) => (
                    <tr key={n} className={h.menang.includes(i) ? 'sg-menang' : ''}>
                      <td>{n}{h.menang.includes(i) ? ' 🏅' : ''}</td><td><AwalAkhir a={h.kartu_awal[i]} b={h.kartu[i]} /></td>
                      <td>{h.suara[String(i)] != null ? names[h.suara[String(i)]] : '–'}</td>
                    </tr>
                  ))}
                  {[0, 1, 2].map((t) => (
                    <tr key={`t${t}`}><td className="hint">Tengah {t + 1}</td><td><AwalAkhir a={h.kartu_awal[names.length + t]} b={h.kartu[names.length + t]} /></td><td /></tr>
                  ))}
                </tbody>
              </table>
            </div>
            {h.tukar.length > 0 && <ol className="hist small">{h.tukar.map((t: string, i: number) => <li key={i}>{t}</li>)}</ol>}
            {v.fase === 'hasil' && me != null && <button type="button" className="btn primary" disabled={!bisa} onClick={() => act({ siap: true })}>🌙 Malam berikutnya</button>}
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Peran di permainan</h3>
          <div className="sg-peran-list">{(v.peran_main ?? []).map((r: string) => <KartuPeran key={r} r={r} kecil />)}</div>
        </div>
        <div className="panel">
          <h3>Poin</h3>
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

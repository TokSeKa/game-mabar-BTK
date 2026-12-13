/** Kartu Remi Nusantara: Capsa Banting, Remi 41, Cangkulan. */
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';
import { Card } from './poker';

const C_ANGKA = '3456789TJQKA2';
const C_JENIS = 'dchs';
const JENIS: Record<string, string> = { s: '♠', h: '♥', d: '♦', c: '♣' };
const MODE: Record<string, string> = { capsa: 'Capsa Banting', '41': 'Remi 41', cangkul: 'Cangkulan' };
const cv = (c: string) => C_ANGKA.indexOf(c[0]) * 4 + C_JENIS.indexOf(c[1]);
export const tulis = (c: string) => (c[0] === 'T' ? '10' : c[0]) + JENIS[c[1]];
const nilai41 = (c: string) => (c[0] === 'A' ? 11 : 'TJQK'.includes(c[0]) ? 10 : Number(c[0]));
function skor41(k: string[]) {
  const per: Record<string, number> = { s: 0, h: 0, d: 0, c: 0 };
  k.forEach((c) => { per[c[1]] += nilai41(c); });
  const tot = Object.values(per).reduce((a, b) => a + b, 0);
  return 2 * Math.max(...Object.values(per)) - tot;
}

export function RRemi({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [pilih, setPilih] = useResetState<string[]>([], v.kunci_giliran);
  const [ketuk, setKetuk] = useResetState<boolean>(false, v.kunci_giliran);
  const tangan: string[] = v.tangan ?? [];
  const mode: string = v.mode;
  const kunci = [...pilih].sort((a, b) => cv(a) - cv(b)).join(',');
  const label = mode === 'capsa' && pilih.length ? (v.sah?.[kunci] as string | undefined) : undefined;
  const sahCangkul: string[] = mode === 'cangkul' ? (v.sah ?? []) : [];
  const giliran: number = v.giliran;

  const ketukKartu = (c: string) => {
    if (!bisa) return;
    if (mode === 'cangkul') { if (sahCangkul.includes(c)) act({ main: c }); return; }
    if (mode === '41') { if (v.fase === 'buang') setPilih(pilih[0] === c ? [] : [c]); return; }
    setPilih(pilih.includes(c) ? pilih.filter((x) => x !== c) : [...pilih, c]);
  };

  const lawan = names.map((n, i) => ({ n, i })).filter((x) => x.i !== me);
  return (
    <div className="game-grid rm">
      <div className="panel rm-main">
        <div className="row"><b>🂡 {MODE[mode]}</b><span className="tag-mini">Ronde {v.ronde}/{v.ronde_maks}</span>
          {mode !== 'capsa' && <span className="tag-mini">Tumpukan {v.tumpukan}</span>}</div>

        <div className="rm-lawan">
          {lawan.map(({ n, i }) => (
            <div key={n} className={`rm-orang ${i === giliran && !v.selesai ? 'giliran' : ''}`} style={{ ['--c' as string]: seatColor(i) }}>
              <b>{n}</b>
              <span className="rm-jml">🂠 {v.jumlah_kartu[i]}</span>
              {mode === 'capsa' && v.lewat?.includes(i) && <span className="tag-mini">lewat</span>}
              {mode === 'cangkul' && v.habis?.includes(i) && <span className="tag-mini">🏁 #{v.habis.indexOf(i) + 1}</span>}
              {mode === '41' && (v.buang?.[i] ?? []).length > 0 && <span className="rm-buang-mini"><Card c={v.buang[i][v.buang[i].length - 1]} /></span>}
              {v.semua_tangan && <div className="rm-buka">{v.semua_tangan[i].map((c: string) => <Card key={c} c={c} />)}</div>}
            </div>
          ))}
        </div>

        <div className="rm-meja">
          {mode === 'capsa' && (v.meja ? (
            <><div className="rm-kartu-baris">{v.meja.kartu.map((c: string) => <Card key={c} c={c} big />)}</div>
              <div className="hint">{v.meja.label} — {names[v.meja.oleh]}</div></>
          ) : <div className="hint">{v.buka ? `Meja kosong. Pembuka wajib memakai ${tulis(v.buka)}.` : `Meja kosong: ${names[giliran]} bebas membuka.`}</div>)}
          {mode === '41' && (
            <div className="rm-kartu-baris">
              <div className="rm-tumpuk"><Card hidden big /><span>{v.tumpukan}</span></div>
              {v.buangan_ambil && <div className="rm-tumpuk"><Card c={v.buangan_ambil} big /><span>buangan</span></div>}
              {v.ketuk && <span className="tag-mini rm-ketuk">✊ {names[v.ketuk.oleh]} mengetuk · sisa {v.ketuk.sisa} giliran</span>}
            </div>
          )}
          {mode === 'cangkul' && (
            <>
              <div className="hint">{v.jenis_trik ? <>Jenis trik: <b className={'hd'.includes(v.jenis_trik) ? 'rm-merah' : ''}>{JENIS[v.jenis_trik]}</b></> : `${names[giliran]} membuka trik baru (kartu bebas)`}
                {v.jenis_trik && v.trik.length === 0 && <> · kartu buka <Card c={v.kartu_buka} /></>}</div>
              <div className="rm-kartu-baris">{v.trik.map(([q, c]: [number, string]) => (
                <div key={c} className="rm-trik"><Card c={c} big /><span style={{ color: seatColor(q) }}>{names[q]}</span></div>
              ))}</div>
            </>
          )}
        </div>

        {me != null && (
          <div className="rm-saya">
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
              {mode === 'capsa' ? 'Pilih kartu untuk kombinasi, lalu Keluarkan (atau Lewat).'
                : mode === '41' ? (v.fase === 'ambil' ? 'Ambil satu kartu.' : 'Pilih satu kartu untuk dibuang.')
                  : 'Ketuk kartu yang menyala untuk memainkannya.'}
            </TurnNote>
            <div className="rm-tangan">
              {tangan.map((c) => {
                const mati = mode === 'cangkul' && bisa && !sahCangkul.includes(c);
                return (
                  <button key={c} type="button" className={`rm-kartu ${pilih.includes(c) ? 'on' : ''} ${mati ? 'mati' : ''}`}
                    disabled={!bisa} onClick={() => ketukKartu(c)} aria-pressed={pilih.includes(c)} aria-label={tulis(c)}>
                    <Card c={c} big />
                  </button>
                );
              })}
            </div>
            {mode === 'capsa' && bisa && (
              <div className="row">
                <span className={`rm-label ${pilih.length && !label ? 'salah' : ''}`}>{pilih.length ? (label ?? 'Bukan kombinasi sah / kalah dari meja') : 'Belum ada kartu dipilih'}</span>
                <button type="button" className="btn primary" disabled={!label} onClick={() => act({ keluar: pilih })}>Keluarkan</button>
                {v.meja && <button type="button" className="btn" onClick={() => act({ lewat: true })}>Lewat</button>}
              </div>
            )}
            {mode === '41' && (
              <div className="row">
                <span className="rm-label">Skor tangan: <b>{skor41(tangan)}</b></span>
                {bisa && v.fase === 'ambil' && <>
                  <button type="button" className="btn primary" disabled={!v.tumpukan} onClick={() => act({ ambil: 'tumpukan' })}>Ambil tumpukan</button>
                  {v.buangan_ambil && <button type="button" className="btn" onClick={() => act({ ambil: 'buangan' })}>Ambil {tulis(v.buangan_ambil)}</button>}
                </>}
                {bisa && v.fase === 'buang' && <>
                  <label className="rm-cek"><input type="checkbox" checked={ketuk} disabled={!!v.ketuk} onChange={(e) => setKetuk(e.target.checked)} /> Ketuk</label>
                  <button type="button" className="btn primary" disabled={pilih.length !== 1} onClick={() => act({ buang: pilih[0], ketuk })}>Buang {pilih[0] ? tulis(pilih[0]) : ''}</button>
                </>}
              </div>
            )}
          </div>
        )}
      </div>

      <div className="side-stack">
        <div className="panel">
          <h3>{mode === 'capsa' ? 'Total (minus)' : 'Total poin'}</h3>
          <ol className="board">
            {names.map((n, i) => ({ n, i, s: v.total[i] })).sort((a, b) => b.s - a.s).map((r, k) => (
              <li key={r.n} className={r.i === me ? 'me' : ''}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} /><span className="nm">{r.n}</span><span className="v">{r.s}</span></li>
            ))}
          </ol>
        </div>
        {(v.riwayat ?? []).length > 0 && (
          <div className="panel">
            <h3>Ronde terakhir</h3>
            {(() => {
              const r = v.riwayat[v.riwayat.length - 1];
              return (
                <div className="rm-ronde">
                  <div>Ronde {r.ronde}: <b>{r.pemenang}</b> {mode === 'cangkul' ? 'habis duluan' : mode === 'capsa' ? 'habis kartu' : 'skor tertinggi'}</div>
                  {names.map((n, i) => (
                    <div key={n} className="rm-ronde-baris"><span>{n}</span><b>{r.poin[i] > 0 ? '+' : ''}{r.poin[i]}</b>
                      {r.tangan && <span className="rm-kartu-kecil">{r.tangan[i].map((c: string) => <Card key={c} c={c} />)}</span>}
                      {r.sisa && <span className="hint">sisa {r.sisa[i]}</span>}</div>
                  ))}
                </div>
              );
            })()}
          </div>
        )}
        {(v.log ?? []).length > 0 && (
          <div className="panel">
            <h3>Langkah terakhir</h3>
            <ol className="hist small">{v.log.slice(-4).reverse().map((t: string, i: number) => <li key={i}>{t}</li>)}</ol>
          </div>
        )}
      </div>
    </div>
  );
}

/** Jinakkan Bom (gaya Bomb Busters): game kerja sama memotong kabel. */
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';

function Kabel({ k, punyaku, dipilih, onClick, bisaInfo }: {
  k: any; punyaku: boolean; dipilih?: boolean; onClick?: () => void; bisaInfo?: boolean;
}) {
  const buka = k.nilai != null;
  const cls = `bm-kabel ${buka ? `w-${k.warna}` : 'tutup'} ${k.putus ? 'putus' : ''} ${dipilih ? 'pilih' : ''} ${onClick ? 'klik' : ''} ${bisaInfo ? 'info-ok' : ''}`;
  const isi = (
    <>
      <span className="bm-nilai">{buka ? k.label : '?'}</span>
      {k.info != null && <span className="bm-token" title="Token info">ℹ️{k.info === 'kuning' ? 'K' : k.info}</span>}
      {!buka && <small className="bm-pos">{k.i + 1}</small>}
      {k.putus && <span className="bm-gunting" aria-hidden="true">✂️</span>}
    </>
  );
  const lbl = `${punyaku ? 'Kabelku' : 'Kabel'} ke-${k.i + 1}${buka ? ` ${k.label}` : ''}${k.putus ? ' (terpotong)' : ''}`;
  const data = { 'data-i': k.i, 'data-label': buka ? k.label : '', 'data-warna': buka ? k.warna : '', 'data-putus': k.putus ? 1 : 0 };
  return onClick
    ? <button type="button" className={cls} onClick={onClick} aria-label={lbl} aria-pressed={dipilih} {...data}>{isi}</button>
    : <span className={cls} aria-label={lbl} {...data}>{isi}</span>;
}

export function RBom({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [sasaran, setSasaran] = useResetState<[number, number] | null>(null, v.kunci_giliran);
  const punya: any[] = v.punya ?? [];
  const giliranku = me != null && v.giliran === me && v.fase === 'main';
  return (
    <div className="game-grid bm">
      <div className="panel bm-main">
        <div className="row bm-head">
          <b>💣 Detonator</b>
          <div className="bm-detonator" aria-label={`Detonator ${v.detonator} dari ${v.batas}`}>
            {Array.from({ length: v.batas }, (_, i) => <i key={i} className={i < v.detonator ? 'on' : ''} />)}
          </div>
          <span className="tag-mini">{v.tingkat}</span>
          {v.kuning > 0 && <span className="tag-mini">🟨 {v.kuning}</span>}
          {v.merah > 0 && <span className="tag-mini">🟥 {v.merah}</span>}
        </div>
        {v.fase === 'info' && (
          <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Pasang 1 token info: ketuk salah satu kabel <b>biru</b> milikmu.</TurnNote>
        )}
        {v.fase === 'main' && (
          giliranku
            ? <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Giliranmu: ketuk kabel teman, lalu pilih nilai yang kamu punya.</TurnNote>
            : <p className="hint">Giliran <b>{names[v.giliran]}</b>.</p>
        )}
        {v.fase === 'selesai' && <h3 className={`koop-banner ${v.menang ? 'menang' : 'kalah'}`}>{v.menang ? 'Bom berhasil dijinakkan! 🎉' : 'BOOM! 💥'}</h3>}

        <div className="bm-rak-list">
          {(v.rak as any[][]).map((rak, p) => {
            const mine = p === me;
            return (
              <div key={p} data-p={p} className={`bm-rak ${mine ? 'me' : ''} ${v.giliran === p && v.fase === 'main' ? 'giliran' : ''}`}>
                <div className="bm-rak-nama" style={{ ['--c' as string]: seatColor(p) }}>{names[p]}{mine ? ' (kamu)' : ''}</div>
                <div className="bm-kabel-baris">
                  {rak.map((k) => {
                    let onClick: (() => void) | undefined;
                    if (bisa && v.fase === 'info' && mine && k.warna === 'biru') onClick = () => act({ info: k.i });
                    if (bisa && giliranku && !mine && !k.putus) onClick = () => setSasaran([p, k.i]);
                    return <Kabel key={k.i} k={k} punyaku={mine} onClick={onClick} bisaInfo={bisa && v.fase === 'info' && mine && k.warna === 'biru'}
                      dipilih={!!sasaran && sasaran[0] === p && sasaran[1] === k.i} />;
                  })}
                </div>
              </div>
            );
          })}
        </div>

        {bisa && giliranku && (
          <div className="bm-aksi">
            {sasaran ? (
              <>
                <span>Kabel {names[sasaran[0]]} ke-{sasaran[1] + 1} bernilai…</span>
                <div className="bm-nilai-pilih">
                  {punya.map((x) => (
                    <button key={String(x)} type="button" className={`btn ${x === 'kuning' ? 'bm-btn-kuning' : ''}`}
                      onClick={() => act({ potong: sasaran, nilai: x })}>{x === 'kuning' ? 'Kuning' : x}</button>
                  ))}
                  <button type="button" className="btn small" onClick={() => setSasaran(null)}>Batal</button>
                </div>
              </>
            ) : <span className="hint">Pilih kabel teman yang mau dipotong.</span>}
            <div className="row bm-lain">
              {(v.bisa_sendiri ?? []).map((x: any) => (
                <button key={String(x)} type="button" className="btn primary" onClick={() => act({ sendiri: x })}>✂️ Potong Sendiri {x === 'kuning' ? 'kuning' : x}</button>
              ))}
              {v.hanya_merah && <button type="button" className="btn bad" onClick={() => act({ merah: true })}>🟥 Buka Merah</button>}
            </div>
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Sisa kabel</h3>
          <div className="bm-sisa">
            {Array.from({ length: 12 }, (_, i) => String(i + 1)).map((x) => (
              <span key={x} className={`bm-sisa-k ${v.sisa[x] === 0 ? 'habis' : ''}`}><b>{x}</b><small>×{v.sisa[x]}</small></span>
            ))}
            {v.kuning > 0 && <span className={`bm-sisa-k kuning ${v.sisa.kuning === 0 ? 'habis' : ''}`}><b>K</b><small>×{v.sisa.kuning}</small></span>}
          </div>
          <p className="hint">Jangan sebut nilai kabelmu sendiri di Discord. Pakai token info ℹ️ dan tebakan.</p>
        </div>
        {(v.riwayat ?? []).length > 0 && (
          <div className="panel">
            <h3>Riwayat</h3>
            <ol className="hist small">
              {[...v.riwayat].reverse().map((r: any, i: number) => (
                <li key={i}>{r.aksi === 'potong' ? `${r.nama} → ${r.ke}: ${r.nilai} ${r.benar ? '✅' : '❌'}` : r.aksi === 'sendiri' ? `${r.nama} potong sendiri ${r.nilai}` : `${r.nama} buka merah`}</li>
              ))}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}

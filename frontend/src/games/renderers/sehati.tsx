/** Sehati (gaya The Mind): taruh kartu dalam urutan naik tanpa bicara. */
import { seatColor } from '../hubApi';
import { type RenderProps } from './common';

export function RSehati({ view: v, names, me, canAct, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const tangan: number[] = v.tangan ?? [];
  const terakhir = v.ditaruh?.[v.ditaruh.length - 1];
  const nUsul = (v.usul ?? []).length;
  const sudahUsul = me != null && (v.usul ?? []).includes(me);
  const punya = (v.jumlah_kartu ?? []).filter((x: number) => x > 0).length;
  return (
    <div className="game-grid sh">
      <div className="panel sh-main">
        <div className="sh-status">
          <span className="tag-mini">Level {v.level}/{v.target}</span>
          <span className="sh-ikon" aria-label={`${v.nyawa} nyawa`}>{'❤️'.repeat(Math.max(0, v.nyawa))}</span>
          <span className="sh-ikon" aria-label={`${v.bintang} bintang`}>{'⭐'.repeat(Math.max(0, v.bintang)) || '–'}</span>
        </div>

        <div className="sh-orang-list">
          {names.map((n, i) => (
            <div key={n} className={`sh-orang ${i === me ? 'me' : ''}`} style={{ ['--c' as string]: seatColor(i) }}>
              <b>{n}</b><span>🂠 {v.jumlah_kartu[i]}</span>
              {(v.fase === 'siap' || v.fase === 'jeda') && <span>{v.siap.includes(i) ? '✅' : '⏳'}</span>}
              {v.usul?.includes(i) && <span>⭐</span>}
              {v.semua_tangan && v.semua_tangan[i].length > 0 && <span className="hint">sisa {v.semua_tangan[i].join(', ')}</span>}
            </div>
          ))}
        </div>

        <div key={v.ditaruh?.length ?? 0} className={`sh-meja ${terakhir?.salah ? 'salah' : ''}`}>
          {v.meja != null ? <span className="sh-angka">{v.meja}</span> : <span className="hint">Meja kosong</span>}
          {terakhir && <span className="hint">{names[terakhir.p]}{terakhir.salah ? ' — salah urutan! 💥' : ''}</span>}
        </div>

        {(v.fase === 'siap' || v.fase === 'jeda') && !v.selesai && (
          <div className="sh-siap">
            <p>{v.fase === 'siap' ? `Level ${v.level}: tiap orang memegang ${v.level} kartu. Fokus, lalu tekan Siap.` : '✋ Permainan dihentikan. Tarik napas, lalu Siap.'}</p>
            {me != null && <button type="button" className="btn primary sh-besar" disabled={!bisa} onClick={() => act({ siap: true })}>{bisa ? '🙏 Siap' : '✅ Menunggu yang lain'}</button>}
          </div>
        )}

        {me != null && v.fase === 'main' && (
          <>
            <div className="sh-tangan">
              {tangan.length === 0 ? <span className="hint">Kartumu sudah habis. Tunggu yang lain.</span>
                : tangan.map((c, i) => <span key={c} className={`sh-kartu ${i === 0 ? 'kecil' : ''}`}>{c}</span>)}
            </div>
            <button type="button" className="btn primary sh-taruh" disabled={!bisa || !tangan.length} onClick={() => act({ taruh: true })}>
              TARUH {tangan[0] ?? ''}
            </button>
            <div className="row">
              <button type="button" className="btn" disabled={!bisa} onClick={() => act({ fokus: true })}>✋ Fokus</button>
              <button type="button" className="btn" disabled={!bisa || v.bintang <= 0 || sudahUsul} onClick={() => act({ bintang: true })}>
                ⭐ {nUsul ? `Setuju bintang (${nUsul}/${punya})` : 'Usul bintang'}
              </button>
              {nUsul > 0 && <button type="button" className="btn bad" disabled={!bisa} onClick={() => act({ bintang: false })}>Tolak</button>}
            </div>
          </>
        )}
      </div>

      <div className="side-stack">
        {(v.dibuang ?? []).length > 0 && (
          <div className="panel">
            <h3>Dibuang level ini</h3>
            <div className="sh-buang">{v.dibuang.map((x: any) => (
              <span key={x.kartu} className={`sh-kartu mini ${x.sebab}`} title={`${names[x.p]} (${x.sebab})`} style={{ ['--c' as string]: seatColor(x.p) }}>{x.kartu}</span>
            ))}</div>
          </div>
        )}
        {(v.ditaruh ?? []).length > 0 && <div className="panel">
          <h3>Urutan di meja</h3>
          <div className="sh-buang">{(v.ditaruh ?? []).map((x: any) => (
            <span key={x.kartu} className={`sh-kartu mini ${x.salah ? 'salah' : ''}`} style={{ ['--c' as string]: seatColor(x.p) }}>{x.kartu}</span>
          ))}</div>
        </div>}
        {(v.riwayat ?? []).length > 0 && (
          <div className="panel">
            <h3>Level selesai</h3>
            <ol className="hist small">{v.riwayat.map((r: any) => <li key={r.level}>Level {r.level}: {r.salah ? `${r.salah} salah` : 'sempurna'}{r.bonus === 'bintang' ? ' · +⭐' : r.bonus === 'nyawa' ? ' · +❤️' : ''}</li>)}</ol>
          </div>
        )}
      </div>
    </div>
  );
}

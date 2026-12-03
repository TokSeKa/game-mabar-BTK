/** Sandi Kata (ala Codenames): papan 5×5, pemberi sandi melihat semua warna, penebak memilih kata. */
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

const NAMA_TIM: Record<string, string> = { merah: 'Merah', biru: 'Biru' };

export function RSandi({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [kata, setKata] = useResetState('', `${v.langkah}`);
  const [jumlah, setJumlah] = useResetState(1, `${v.langkah}`);
  const timSaya: string | undefined = v.tim_saya;
  const anggota = (t: string) => names.filter((n) => v.tim?.[n] === t);
  const pemberi = v.saya_pemberi;

  return (
    <div className="game-grid sk">
      <div className="panel">
        <div className="row">
          <span className="sk-skor merah">Merah: {v.sisa?.merah} lagi</span>
          <span className="sk-skor biru">Biru: {v.sisa?.biru} lagi</span>
          <span className="spacer" />
          {!v.pemenang && <b className={`sk-giliran ${v.giliran}`}>Giliran Tim {NAMA_TIM[v.giliran]}</b>}
        </div>
        {v.pemenang && (
          <h2 className={`sk-menang ${v.pemenang}`}>🏆 Tim {NAMA_TIM[v.pemenang]} menang{v.sebab === 'bom' ? ' (lawan menyentuh BOM 💣)' : '!'}</h2>
        )}
        {v.petunjuk && !v.pemenang && (
          <div className={`sk-petunjuk ${v.petunjuk.tim}`}>
            Sandi: <b>{v.petunjuk.kata.toUpperCase()}</b> · {v.petunjuk.jumlah} <span className="hint">(sisa tebakan {v.sisa_tebak})</span>
          </div>
        )}
        {me != null && timSaya && <p className="hint">Kamu Tim {NAMA_TIM[timSaya]}{pemberi ? ' sebagai PEMBERI SANDI: kamu melihat warna semua kata.' : ' sebagai penebak.'}</p>}

        <div className="sk-papan">
          {(v.kata ?? []).map((w: string, i: number) => {
            const warna = v.warna?.[i];
            const terbuka = v.buka?.[i];
            const klik = bisa && v.fase === 'tebak' && !terbuka;
            return (
              <button key={i} type="button" disabled={!klik} onClick={() => act({ pilih: i })}
                className={`sk-kartu ${terbuka ? `buka ${warna}` : warna ? `intip ${warna}` : ''}`}>
                {warna === 'bom' && (terbuka || pemberi || v.pemenang) ? '💣 ' : ''}{w}
              </button>
            );
          })}
        </div>

        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
          {v.fase === 'sandi' ? 'Beri satu kata sandi dan angka.' : 'Ketuk kata yang kamu tebak (atau Cukup).'}
        </TurnNote>
        {bisa && v.fase === 'sandi' && (
          <form className="row" onSubmit={(e) => { e.preventDefault(); if (kata.trim()) act({ sandi: kata.trim(), jumlah }); }}>
            <input className="input" value={kata} maxLength={20} autoFocus placeholder="satu kata" onChange={(e) => setKata(e.target.value.replace(/\s/g, ''))} />
            <select className="input" value={jumlah} onChange={(e) => setJumlah(Number(e.target.value))}>
              {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((x) => <option key={x} value={x}>{x}</option>)}
            </select>
            <button type="submit" className="btn primary" disabled={!kata.trim()}>Kirim sandi</button>
          </form>
        )}
        {bisa && v.fase === 'tebak' && <button type="button" className="btn" onClick={() => act('cukup')}>✋ Cukup, ganti giliran</button>}
        {!bisa && !v.pemenang && me != null && (
          <p className="hint">{v.fase === 'sandi' ? `Menunggu pemberi sandi Tim ${NAMA_TIM[v.giliran]} (${v.pemberi?.[v.giliran]})…` : `Tim ${NAMA_TIM[v.giliran]} sedang menebak…`}</p>
        )}
      </div>
      <div className="side-stack">
        {(['merah', 'biru'] as const).map((t) => (
          <div key={t} className={`panel sk-tim ${t}`}>
            <h3>Tim {NAMA_TIM[t]}</h3>
            {anggota(t).map((n) => (
              <div key={n} className="row"><NameChip name={n} idx={idxOf(names, n)} />{v.pemberi?.[t] === n && <span className="tag-mini">pemberi sandi</span>}</div>
            ))}
          </div>
        ))}
        <div className="panel">
          <h3>Riwayat sandi</h3>
          <ul className="hist small">
            {[...(v.riwayat ?? [])].reverse().map((r: any, k: number) => (
              <li key={k} className={`sk-r ${r.tim}`}><b>{r.sandi} · {r.jumlah}</b>
                {(r.tebakan ?? []).map((x: any, j: number) => <span key={j} className={`sk-mini ${x.warna}`}>{x.kata}</span>)}</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

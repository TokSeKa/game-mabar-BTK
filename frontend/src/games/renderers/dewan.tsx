/** Dewan Rahasia (adaptasi Secret Hitler, CC BY-NC-SA 4.0): ketua, wakil, pemungutan suara, kebijakan & kuasa. */
import { NameChip, TurnNote, idxOf, type RenderProps } from './common';

const KARTU: Record<string, string> = { bersih: '🕊️ Bersih', korup: '💼 Korup' };

export function RDewan({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const saya = me != null ? names[me] : null;
  const fase: string = v.fase;
  const hidup: Record<string, boolean> = v.hidup ?? {};
  const pilihPemain = (daftar: string[], aksi: (i: number) => unknown) => (
    <div className="row">
      {daftar.map((n) => <button key={n} type="button" className="btn" onClick={() => act(aksi(idxOf(names, n)))}><NameChip name={n} idx={idxOf(names, n)} /></button>)}
    </div>
  );
  const lain = names.filter((n) => n !== saya && hidup[n]);

  return (
    <div className="game-grid dw">
      <div className="panel">
        {me != null && (
          <div className={`dw-peran ${v.peran_saya === 'Warga Jujur' ? 'jujur' : 'sindikat'}`}>
            <b>Kamu: {v.peran_saya}</b>
            {Object.keys(v.kenal ?? {}).length > 0 && <span>Rekanmu: {Object.entries(v.kenal).map(([n, r]) => `${n} (${r})`).join(', ')}</span>}
            {(v.rahasia ?? []).map((x: string, k: number) => <span key={k} className="hint">🔒 {x}</span>)}
          </div>
        )}
        <div className="dw-papan">
          <div className="dw-jalur bersih">{[0, 1, 2, 3, 4].map((i) => <span key={i} className={i < v.bersih ? 'isi' : ''}>{i < v.bersih ? '🕊️' : ''}</span>)}</div>
          <div className="dw-jalur korup">{[0, 1, 2, 3, 4, 5].map((i) => (
            <span key={i} className={i < v.korup ? 'isi' : ''} title={v.kuasa_papan?.[i] ?? ''}>{i < v.korup ? '💼' : (v.kuasa_papan?.[i] ? '⚡' : '')}</span>
          ))}</div>
          <div className="row"><span className="hint">Gagal pilih: {'●'.repeat(v.gagal)}{'○'.repeat(3 - v.gagal)}</span><span className="hint">Dek {v.dek} · buangan {v.buangan}</span></div>
        </div>
        <div className="dw-meja">
          {names.map((n, i) => (
            <div key={n} className={`dw-p ${hidup[n] ? '' : 'out'}`}>
              <NameChip name={n} idx={i} />
              {v.ketua === n && <span className="tag-mini">👑 ketua</span>}
              {v.wakil === n && <span className="tag-mini">🎖️ wakil</span>}
              {(v.batas ?? []).includes(n) && <span className="hint" title="tidak boleh jadi wakil">⛔</span>}
              {(v.sudah_pilih ?? []).includes(n) && <span className="hint">✔ memilih</span>}
              {v.peran && <span className="hint">{v.peran[n]}</span>}
              {!hidup[n] && <span className="hint">dipenjara</span>}
            </div>
          ))}
        </div>

        {v.pemenang && <h2>🏆 {v.pemenang === 'jujur' ? 'Warga Jujur' : 'Sindikat'} menang!</h2>}
        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me} />
        {bisa && fase === 'calon' && (<><p>Pilih calon wakil:</p>{pilihPemain(v.boleh_wakil ?? [], (i) => ({ wakil: i }))}</>)}
        {fase === 'pilih' && (
          <div>
            <p>Pasangan: ketua <b>{v.ketua}</b> & wakil <b>{v.wakil}</b>. Setuju?</p>
            {bisa && <div className="row"><button type="button" className="btn big primary" onClick={() => act('ya')}>👍 Ya</button><button type="button" className="btn big bad" onClick={() => act('tidak')}>👎 Tidak</button></div>}
          </div>
        )}
        {bisa && (fase === 'ketua_buang' || fase === 'wakil_buang') && (
          <div>
            <p>{fase === 'ketua_buang' ? 'Buang 1 kartu, 2 sisanya diserahkan ke wakil:' : 'Buang 1 kartu, sisanya disahkan:'}</p>
            <div className="row">{(v.tangan ?? []).map((k: string, i: number) => (
              <button key={i} type="button" className={`btn big dw-k ${k}`} onClick={() => act({ buang: i })}>Buang {KARTU[k]}</button>
            ))}</div>
            {fase === 'wakil_buang' && v.veto_bisa && <button type="button" className="btn" onClick={() => act({ veto: true })}>✋ Usulkan veto</button>}
          </div>
        )}
        {bisa && fase === 'veto' && <div className="row"><button type="button" className="btn primary" onClick={() => act('setuju')}>Setuju veto</button><button type="button" className="btn" onClick={() => act('tolak')}>Tolak</button></div>}
        {bisa && fase === 'kuasa' && (
          <div>
            {v.kuasa === 'intip' ? (
              <><p>3 kartu teratas: {(v.intip ?? []).map((k: string) => KARTU[k]).join(', ')}</p><button type="button" className="btn primary" onClick={() => act('ok')}>OK</button></>
            ) : (
              <><p>{({ selidik: 'Selidiki kesetiaan siapa?', tunjuk: 'Tunjuk ketua berikutnya:', penjara: 'Penjarakan siapa?' } as Record<string, string>)[v.kuasa]}</p>
                {pilihPemain(lain.filter((n) => !(v.kuasa === 'selidik' && (v.terselidik ?? []).includes(n))), (i) => ({ sasaran: i }))}</>
            )}
          </div>
        )}
        {!bisa && !v.pemenang && <p className="hint">Menunggu {fase === 'pilih' ? 'semua memilih' : fase === 'wakil_buang' ? `wakil ${v.wakil}` : `ketua ${v.ketua}`}…</p>}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Kejadian</h3>
          <ul className="hist small">{[...(v.riwayat ?? [])].reverse().map((t: string, k: number) => <li key={k}>{t}</li>)}</ul>
        </div>
        <p className="hint">Diadaptasi dari Secret Hitler (Goat, Wolf & Cabbage), CC BY-NC-SA 4.0.</p>
      </div>
    </div>
  );
}

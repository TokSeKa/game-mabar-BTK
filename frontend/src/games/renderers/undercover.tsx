/**
 * Undercover: kartu kata rahasia (Mr. White tidak dapat kata), giliran petunjuk, vote, dan tebakan Mr. White.
 */
import { NameChip, ScoreBoard, TurnNote, idxOf, scoreRows, useResetState, type RenderProps } from './common';

const PIHAK: Record<string, string> = {
  normal: '🎉 Normal menang! Semua Impostor dan Mr. White ketahuan.',
  penyusup: '🕵️ Impostor & Mr. White menang! Mereka bertahan sampai akhir.',
  white: '🎩 Mr. White menebak kata Normal dengan benar dan menang!',
};
const IKON: Record<string, string> = { Normal: '🙂', Impostor: '🕵️', 'Mr. White': '🎩' };

export function RUndercover({ view: v, names, me, canAct, acted, act, draft, replay }: RenderProps) {
  const [teks, setTeks] = useResetState('', `${v.langkah}`);
  const [pilih, setPilih] = useResetState<number | null>(null, `${v.langkah}`);
  const fase: string = v.fase;
  const saya = me != null ? names[me] : null;
  const bisa = canAct && !replay && me != null;
  const hidup: Record<string, boolean> = v.hidup ?? {};
  const keluar: Record<string, any> = Object.fromEntries((v.keluar ?? []).map((k: any) => [k.pemain, k]));
  const calon: string[] = fase === 'seri_vote' ? v.calon ?? [] : names.filter((n) => hidup[n]);
  const lisan = v.cara === 'lisan';
  const ronde: number[] = Array.from(new Set<number>((v.petunjuk ?? []).map((x: any) => x.ronde))).sort((a, b) => b - a);
  const tebakan = (v.tebakan ?? []).at(-1);
  const kom = v.komposisi ?? {};

  const kirimPetunjuk = (e: React.FormEvent) => {
    e.preventDefault();
    if (teks.trim()) act({ petunjuk: teks.trim() });
  };

  return (
    <div className="game-grid uc">
      <div className="panel">
        {/* kartu peran */}
        {me != null && (
          <div className={`uc-kartu ${v.kata_saya == null ? 'white' : ''} ${saya && !hidup[saya] ? 'keluar' : ''}`}>
            {v.kata_saya == null ? (
              <>
                <div className="uc-kata">🎩 Kamu Mr. White</div>
                <div className="hint">Kamu tidak dapat kata. Dengarkan petunjuk lain dan berbaurlah. Kalau ke-vote keluar, tebak kata Normal untuk menang!</div>
              </>
            ) : (
              <>
                <div className="hint">Kata rahasiamu</div>
                <div className="uc-kata">{v.kata_saya}</div>
                <div className="hint">{v.peran_saya ? `Peranmu: ${IKON[v.peran_saya] ?? ''} ${v.peran_saya}` : 'Peranmu dirahasiakan: bisa Normal, bisa Impostor. Tebak dari petunjuk orang lain!'}</div>
              </>
            )}
            {saya && !hidup[saya] && fase !== 'selesai' && <div className="uc-out">Kamu sudah keluar, tonton sampai selesai ya.</div>}
          </div>
        )}
        {v.kata && (
          <div className="row">
            <span className="tag-mini">Kata Normal: <b>{v.kata.normal}</b></span>
            <span className="tag-mini">Kata Impostor: <b>{v.kata.impostor}</b></span>
          </div>
        )}
        <div className="row">
          <b>Ronde {v.ronde}</b>
          <span className="tag-mini">🙂 Normal {kom.normal}</span>
          <span className="tag-mini">🕵️ Impostor {kom.impostor}</span>
          {kom.mr_white > 0 && <span className="tag-mini">🎩 Mr. White {kom.mr_white}</span>}
        </div>

        {/* pemain */}
        <div className="uc-pemain">
          {(fase === 'selesai' ? names : [...v.urutan, ...names.filter((n) => !v.urutan.includes(n))]).map((n: string) => {
            const k = keluar[n];
            const peran = v.peran?.[n] ?? k?.peran;
            return (
              <div key={n} className={`uc-p ${hidup[n] ? '' : 'out'} ${v.giliran === n ? 'turn' : ''} ${(v.menang ?? []).includes(n) ? 'win' : ''}`}>
                <NameChip name={n} idx={idxOf(names, n)} />{n === saya && <small> (kamu)</small>}
                {peran && <span className="uc-peran">{IKON[peran] ?? ''} {peran}</span>}
                {!hidup[n] && <span className="hint">keluar ronde {k?.ronde}</span>}
              </div>
            );
          })}
        </div>

        {/* aksi per fase */}
        {(fase === 'petunjuk' || fase === 'seri_petunjuk') && (
          <div className="uc-aksi">
            {fase === 'seri_petunjuk' && <p className="hint">Suara seri antara {(v.calon ?? []).join(' & ')}: mereka memberi 1 petunjuk tambahan, lalu vote ulang.</p>}
            <p>Giliran <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} /> memberi petunjuk{lisan ? ' (ucapkan lewat suara)' : ''}.</p>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>{lisan ? 'Ucapkan petunjukmu, lalu tekan Selesai.' : 'Tulis satu petunjuk tanpa menyebut katamu.'}</TurnNote>
            {bisa && (lisan ? (
              <button type="button" className="btn primary big" onClick={() => act('selesai')}>✅ Selesai bicara</button>
            ) : (
              <form className="row" onSubmit={kirimPetunjuk}>
                <input className="input" value={teks} maxLength={40} autoFocus placeholder="contoh: pahit, pagi, kafe" onChange={(e) => setTeks(e.target.value)} />
                <button type="submit" className="btn primary" disabled={!teks.trim()}>Kirim</button>
              </form>
            ))}
          </div>
        )}
        {(fase === 'vote' || fase === 'seri_vote') && (
          <div className="uc-aksi">
            <p><b>{fase === 'seri_vote' ? 'Vote ulang' : 'Vote'}:</b> siapa yang dikeluarkan?{fase === 'seri_vote' ? ' (hanya yang seri)' : ''}</p>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Pilih satu pemain, lalu kirim.</TurnNote>
            {bisa && (
              <>
                <div className="uc-vote">
                  {calon.filter((n) => n !== saya).map((n) => {
                    const i = idxOf(names, n);
                    return (
                      <button key={n} type="button" className={`btn ${pilih === i ? 'primary' : ''}`}
                        onClick={() => { setPilih(i); draft?.({ pilih: i }); }}>
                        <NameChip name={n} idx={i} />
                      </button>
                    );
                  })}
                </div>
                <div className="row">
                  <button type="button" className="btn primary" disabled={pilih == null} onClick={() => act({ pilih })}>Kirim suara</button>
                  <button type="button" className="btn" onClick={() => act('lewat')}>Tidak memilih</button>
                </div>
              </>
            )}
          </div>
        )}
        {fase === 'tebak' && (
          <div className="uc-aksi">
            <p>🎩 <b>{v.keluar.at(-1)?.pemain}</b> adalah Mr. White! Ia boleh menebak kata Normal. Benar = Mr. White menang.</p>
            {bisa ? (
              <form className="row" onSubmit={(e) => { e.preventDefault(); act({ tebak: teks.trim() }); }}>
                <input className="input" value={teks} maxLength={30} autoFocus placeholder="Kata Normal-nya adalah…" onChange={(e) => setTeks(e.target.value)} />
                <button type="submit" className="btn primary" disabled={!teks.trim()}>Tebak!</button>
              </form>
            ) : <p className="hint">Menunggu tebakan…</p>}
          </div>
        )}
        {tebakan && fase !== 'tebak' && (
          <p className="hint">Tebakan Mr. White {tebakan.pemain}: “{tebakan.teks || '—'}” → {tebakan.benar ? 'BENAR!' : 'salah'}</p>
        )}
        {fase === 'selesai' && (
          <div className="uc-akhir">
            <h2>{PIHAK[v.pemenang] ?? 'Game selesai'}</h2>
            {(v.menang ?? []).length > 0 && <p>Pemenang: {(v.menang as string[]).map((n) => <NameChip key={n} name={n} idx={idxOf(names, n)} />)}</p>}
          </div>
        )}
      </div>

      <div className="uc-side">
        {fase === 'selesai' && <ScoreBoard rows={scoreRows(names, v.skor ?? {}, 0)} me={me} title="Poin" />}
        <div className="panel">
          <h3>Petunjuk</h3>
          {ronde.length === 0 && <p className="hint">Belum ada petunjuk.</p>}
          {ronde.map((r) => (
            <div key={r}>
              <b className="hint">Ronde {r}</b>
              <ul className="hist">
                {(v.petunjuk as any[]).filter((x) => x.ronde === r).map((x, k) => (
                  <li key={k}><NameChip name={x.pemain} idx={idxOf(names, x.pemain)} />
                    {x.teks ? <span>“{x.teks}”</span> : <span className="hint">{lisan ? '🗣️ lewat suara' : '(tidak memberi petunjuk)'}</span>}
                    {x.tambahan && <span className="tag-mini">tambahan</span>}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
        {(v.vote ?? []).length > 0 && (
          <div className="panel">
            <h3>Hasil vote</h3>
            <ul className="hist small">
              {[...(v.vote as any[])].reverse().map((x, k) => (
                <li key={k}>
                  <b>R{x.ronde}{x.seri_ulang ? ' (ulang)' : ''}:</b>
                  {x.keluar ? <span>{x.keluar} keluar{keluar[x.keluar]?.peran ? ` (${keluar[x.keluar].peran})` : ''}</span>
                    : x.seri?.length ? <span>seri: {x.seri.join(', ')}</span> : <span>tidak ada yang keluar</span>}
                  <span className="hint">{Object.entries(x.suara ?? {}).map(([a, b]) => `${a}→${b ?? '–'}`).join(', ')}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

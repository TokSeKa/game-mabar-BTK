/** Ikut Arus (gaya Herd Mentality): jawab sama seperti kebanyakan orang; juri merapikan kelompok jawaban. */
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';

export function RArus({ view: v, names, me, canAct, acted, act, draft, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const [teks, setTeks] = useResetState('', `${v.ronde}`);
  const [pilih, setPilih] = useResetState<number | null>(null, v.kunci_giliran);
  const juriku = me != null && v.juri === me && v.fase === 'rapikan';
  const lalu = (v.riwayat ?? []).at(-1);
  const kelompok: any[] = v.kelompok ?? [];
  const terbesar = Math.max(0, ...kelompok.map((g) => g.anggota.length));
  return (
    <div className="game-grid ia">
      <div className="panel ia-main">
        <div className="row"><b>Ronde {v.ronde}</b><span className="tag-mini">juri: {names[v.juri]}</span><span className="tag-mini">target {v.target}</span></div>
        <h2 className="ia-soal">{v.soal}</h2>
        {v.fase === 'jawab' && me != null && (
          <>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Jawab sama seperti kebanyakan orang!</TurnNote>
            <div className="row ia-jawab">
              <input className="input" value={teks} maxLength={30} placeholder="Jawabanmu…" aria-label="Jawabanmu" disabled={!bisa}
                onChange={(e) => { setTeks(e.target.value); draft?.({ jawab: e.target.value }); }}
                onKeyDown={(e) => { if (e.key === 'Enter' && teks.trim() && bisa) act({ jawab: teks }); }} />
              <button type="button" className="btn primary" disabled={!bisa || !teks.trim()} onClick={() => act({ jawab: teks })}>Kirim</button>
            </div>
            {acted && v.jawaban?.[String(me)] && <p className="hint">Jawabanmu: <b>{v.jawaban[String(me)]}</b></p>}
          </>
        )}
        {v.fase === 'rapikan' && (
          <>
            {juriku
              ? <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Kamu juri: ketuk dua kelompok yang maknanya sama untuk digabung, ketuk nama untuk dipisah, lalu Selesai.</TurnNote>
              : <p className="hint"><b>{names[v.juri]}</b> (juri) sedang merapikan kelompok jawaban…</p>}
            <div className="ia-kelompok">
              {kelompok.map((g) => (
                <div key={g.id} className={`ia-grup ${pilih === g.id ? 'pilih' : ''} ${g.anggota.length === terbesar && terbesar >= 2 ? 'besar' : ''}`}>
                  <button type="button" className="ia-grup-label" disabled={!juriku || !bisa}
                    onClick={() => {
                      if (pilih == null) setPilih(g.id);
                      else if (pilih === g.id) setPilih(null);
                      else { act({ gabung: [pilih, g.id] }); setPilih(null); }
                    }}>
                    <b>{g.label}</b> <span className="ia-n">{g.anggota.length}</span>
                  </button>
                  <div className="ia-anggota">
                    {g.anggota.map((p: number) => (
                      <button key={p} type="button" className="chip" style={{ ['--c' as string]: seatColor(p) }}
                        disabled={!juriku || !bisa || g.anggota.length < 2} onClick={() => act({ pisah: [g.id, p] })}
                        title={juriku ? 'Pisahkan' : undefined}>
                        {names[p]}{juriku && g.anggota.length >= 2 ? ' ✂️' : ''}
                        {v.jawaban?.[String(p)] && v.jawaban[String(p)] !== g.label ? <small> “{v.jawaban[String(p)]}”</small> : null}
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
            {juriku && bisa && (
              <div className="row">
                {pilih != null && <span className="hint">Ketuk kelompok lain untuk menggabung.</span>}
                <span className="spacer" />
                <button type="button" className="btn primary" onClick={() => act({ selesai: true })}>✅ Selesai</button>
              </div>
            )}
          </>
        )}
        {lalu && v.fase === 'jawab' && (
          <div className="ia-lalu">
            <span className="hint">Ronde {lalu.ronde}: “{lalu.soal}”</span>
            <div>{lalu.menang ? <>Mayoritas: <b>{lalu.menang}</b> (+1 untuk {lalu.poin.join(', ')})</> : 'Tidak ada mayoritas tunggal, tidak ada poin.'}</div>
            {lalu.kambing && <div>🐐 Kambing dipegang <b>{lalu.kambing}</b></div>}
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Poin</h3>
          <ol className="board">
            {names.map((n, i) => ({ n, i, s: v.skor[i] })).sort((a, b) => b.s - a.s).map((r, k) => (
              <li key={r.n} className={r.i === me ? 'me' : ''}>
                <span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} />
                <span className="nm">{r.n}{v.kambing === r.i ? ' 🐐' : ''}</span><span className="v">{r.s}</span>
              </li>
            ))}
          </ol>
          <p className="hint">🐐 = Kambing Belang: tidak bisa menang selama memegangnya.</p>
        </div>
      </div>
    </div>
  );
}

/**
 * Buka Tirai: pilih tirai diam-diam, terima tawaran (amplop / kotak misteri / tetap), buka!, lalu Super Deal di akhir.
 * Nilai disimpan dalam ribu rupiah.
 */
import { NameChip, ScoreBoard, TurnNote, idxOf, useResetState, type RenderProps } from './common';

export function rupiah(ribu: number): string {
  const x = Math.round(ribu ?? 0);
  if (Math.abs(x) >= 1000) return `Rp ${(x / 1000).toLocaleString('id-ID', { maximumFractionDigits: 1 })} jt`;
  return `Rp ${x} rb`;
}

const KEPUTUSAN: Record<string, string> = { tetap: '🎭 tetap', amplop: '✉️ amplop', kotak: '📦 kotak' };

export function RTirai({ view: v, names, me, canAct, acted, act, draft, replay }: RenderProps) {
  const [pilih, setPilih] = useResetState<number | null>(null, `${v.langkah}`);
  const fase: string = v.fase;
  const saya = me != null ? names[me] : null;
  const bisa = canAct && !replay && me != null;
  const tirai: any[] = v.tirai ?? [];
  const lalu = (v.riwayat ?? []).at(-1);
  const skor: Record<string, number> = v.skor ?? {};
  const rows = names.map((n, i) => ({ name: n, idx: i, raw: skor[n] ?? 0 }))
    .sort((a, b) => b.raw - a.raw)
    .map((r) => ({ name: r.name, idx: r.idx, value: rupiah(r.raw) }));
  const mine = v.tirai_saya != null ? tirai[v.tirai_saya] : null;
  const super_ = v.super;

  return (
    <div className="game-grid tr">
      <div className="panel">
        <div className="row">
          <b>{fase === 'super' || (super_ && super_.isi) ? '⭐ SUPER DEAL' : `Ronde ${v.ronde}/${v.ronde_total}`}</b>
          <span className="spacer" />
          {saya && <span className="tag-mini">Hadiahmu: {rupiah(skor[saya] ?? 0)}</span>}
        </div>

        {fase !== 'super' && !(super_ && super_.isi) && (
          <>
            <div className="tr-panggung">
              {tirai.map((t, i) => {
                const pilihSaya = fase === 'pilih' ? pilih === i : v.tirai_saya === i;
                const bisaKlik = bisa && fase === 'pilih' && !t.isi;
                return (
                  <button key={t.huruf} type="button" disabled={!bisaKlik}
                    className={`tr-tirai ${t.isi ? `buka ${t.isi.jenis}` : ''} ${pilihSaya ? 'sel' : ''}`}
                    onClick={() => { setPilih(i); draft?.({ tirai: i }); }}>
                    <span className="tr-huruf">{t.huruf}</span>
                    {t.isi ? (
                      <span className="tr-isi"><span className="tr-emo">{t.isi.emoji}</span>{t.isi.nama}<b>{t.isi.jenis === 'zonk' ? 'ZONK!' : rupiah(t.isi.nilai)}</b></span>
                    ) : <span className="tr-tutup">🎭</span>}
                    {t.intip && <span className="tag-mini">dibuka host</span>}
                    {(t.pemilih ?? []).length > 0 && (
                      <span className="tr-pemilih">{t.pemilih.map((n: string) => <NameChip key={n} name={n} idx={idxOf(names, n)} />)}</span>
                    )}
                  </button>
                );
              })}
            </div>
            {fase === 'pilih' && (
              <>
                <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Pilih satu tirai. Tirai yang sama dibagi rata!</TurnNote>
                {bisa && <button type="button" className="btn primary big" disabled={pilih == null}
                  onClick={() => act({ tirai: pilih })}>Kunci tirai {pilih != null ? tirai[pilih]?.huruf : ''}</button>}
              </>
            )}
            {fase === 'tawar' && (
              <div className="tr-tawar">
                {mine && <p>Tirai pilihanmu: <b>{mine.huruf}</b>{mine.pemilih.length > 1 ? ` (dibagi dengan ${mine.pemilih.filter((n: string) => n !== saya).join(', ')})` : ''}</p>}
                <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Tetap di tirai, ambil amplop, atau tukar kotak misteri?</TurnNote>
                {bisa && (
                  <div className="row">
                    <button type="button" className="btn big" onClick={() => act({ pilih: 'tetap' })}>🎭 Tetap di tirai {mine?.huruf}</button>
                    <button type="button" className="btn big primary" onClick={() => act({ pilih: 'amplop' })}>✉️ Ambil amplop {rupiah(v.tawaran?.[saya!] ?? 0)}</button>
                    {v.kotak_aktif && <button type="button" className="btn big" onClick={() => act({ pilih: 'kotak' })}>📦 Kotak misteri</button>}
                  </div>
                )}
                <ul className="hist small">
                  {Object.entries(v.tawaran ?? {}).map(([n, x]) => (
                    <li key={n}><NameChip name={n} idx={idxOf(names, n)} /> ditawari amplop <b>{rupiah(x as number)}</b></li>
                  ))}
                </ul>
              </div>
            )}
          </>
        )}

        {fase === 'super' && (
          <div className="tr-super">
            <p><b>Super Deal!</b> Pertaruhkan <b>semua</b> hadiahmu ({rupiah(skor[saya ?? ''] ?? 0)}) di salah satu tirai: isinya <b>×2</b>, <b>tetap</b>, atau <b>hangus</b>. Atau simpan saja.</p>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Berani?</TurnNote>
            {bisa && (
              <div className="row">
                {[0, 1, 2].map((i) => <button key={i} type="button" className="btn big primary" onClick={() => act({ super: i })}>⭐ Tirai {i + 1}</button>)}
                <button type="button" className="btn big" onClick={() => act({ super: null })}>💰 Simpan hadiahku</button>
              </div>
            )}
          </div>
        )}
        {super_?.isi && (
          <div className="tr-super">
            <div className="tr-panggung">
              {super_.isi.map((k: number, i: number) => (
                <div key={i} className={`tr-tirai buka ${k === 2 ? 'besar' : k === 0 ? 'zonk' : 'kecil'}`}>
                  <span className="tr-huruf">{i + 1}</span>
                  <span className="tr-isi"><b>{k === 2 ? '×2 DOBEL!' : k === 1 ? 'Tetap' : 'HANGUS'}</b></span>
                  <span className="tr-pemilih">{Object.entries(super_.pilihan ?? {}).filter(([, t]) => t === i).map(([n]) => <NameChip key={n} name={n} idx={idxOf(names, n)} />)}</span>
                </div>
              ))}
            </div>
            <ul className="hist small">
              {Object.entries(super_.hasil ?? {}).map(([n, h]: [string, any]) => (
                <li key={n}><NameChip name={n} idx={idxOf(names, n)} /> {rupiah(h.sebelum)} → <b>{rupiah(h.sesudah)}</b></li>
              ))}
              {Object.keys(super_.hasil ?? {}).length === 0 && <li>Tidak ada yang berani bertaruh.</li>}
            </ul>
          </div>
        )}

        {lalu && (
          <div className="tr-hasil">
            <h3>Hasil ronde {lalu.ronde}</h3>
            <ul className="hist">
              {Object.entries(lalu.hasil).map(([n, h]: [string, any]) => (
                <li key={n} className={h.zonk ? 'zonk' : ''}>
                  <NameChip name={n} idx={idxOf(names, n)} /> tirai {h.tirai} · {KEPUTUSAN[h.keputusan] ?? h.keputusan}
                  <span>{h.label}</span><b>{h.zonk ? 'ZONK!' : `+${rupiah(h.nilai)}`}</b>
                </li>
              ))}
            </ul>
            <p className="hint">Isi tirai: {lalu.isi.map((t: any) => `${t.huruf} ${t.emoji} ${t.nama}`).join(' · ')}</p>
          </div>
        )}
      </div>

      <div className="tr-side">
        <ScoreBoard rows={rows} me={me} title="Total hadiah" />
        {v.daftar && fase !== 'super' && !(super_ && super_.isi) && (
          <div className="panel">
            <h3>Hadiah di balik tirai</h3>
            <ul className="hist small">
              {(v.daftar as any[]).map((h, k) => (
                <li key={k} className={h.jenis === 'zonk' ? 'zonk' : ''}>{h.emoji} {h.nama} <b>{h.jenis === 'zonk' ? 'ZONK' : rupiah(h.nilai)}</b></li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

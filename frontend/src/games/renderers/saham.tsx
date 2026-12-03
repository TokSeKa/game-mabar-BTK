/** Saham Gorengan (ala Acquire): papan 12×9, perusahaan, pencaplokan, jual/tukar saham, beli saham. */
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

const BARIS = 'ABCDEFGHI';
const LABEL: Record<string, string> = { biasa: 'petak lepas', dirikan: 'dirikan PT', besar: 'membesarkan', gabung: 'caplok!', tidak: 'belum bisa', mati: 'mati' };
const rp = (x: number) => `Rp${(x ?? 0).toLocaleString('id-ID')}`;

export function RSaham({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const pt: any[] = v.pt ?? [];
  const [pilih, setPilih] = useResetState<string | null>(null, `${v.langkah}`);
  const [dirikan, setDirikan] = useResetState<number | null>(null, `${v.langkah}`);
  const [bertahan, setBertahan] = useResetState<number | null>(null, `${v.langkah}`);
  const [beli, setBeli] = useResetState<Record<number, number>>({}, `${v.langkah}`);
  const [jual, setJual] = useResetState(0, `${v.langkah}`);
  const [tukar, setTukar] = useResetState(0, `${v.langkah}`);
  const tangan: any[] = v.tangan ?? [];
  const pil = tangan.find((t) => t.petak === pilih);
  const totalBeli = Object.values(beli).reduce((a, b) => a + b, 0);
  const biaya = Object.entries(beli).reduce((a, [i, j]) => a + j * (pt[Number(i)]?.harga ?? 0), 0);
  const sel = new Set(tangan.map((t) => t.petak));
  const g = v.gabung;
  const punyaBubar = g?.bubar != null && me != null ? v.saham_saya?.[g.bubar] ?? 0 : 0;

  const pasang = () => {
    if (!pil) return;
    const a: any = { petak: pil.petak };
    if (pil.jenis === 'dirikan') a.dirikan = dirikan;
    if (pil.jenis === 'gabung') a.bertahan = pil.calon.length === 1 ? pil.calon[0] : bertahan;
    act(a);
  };

  return (
    <div className="game-grid sg">
      <div className="panel">
        <div className="row">
          <span className="hint">giliran <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} /></span>
          <span className="tag-mini">petak di kantong: {v.kantong}</span>
          <span className="spacer" />
          {me != null && <b>💵 {rp(v.uang_saya)}</b>}
        </div>
        <div className="sg-wadah">
          <div className="sg-papan">
            <span />
            {Array.from({ length: 12 }, (_, c) => <span key={c} className="sg-lbl">{c + 1}</span>)}
            {(v.papan ?? []).map((row: (number | null)[], r: number) => [
              <span key={`l${r}`} className="sg-lbl">{BARIS[r]}</span>,
              ...row.map((x, c) => {
                const nama = `${c + 1}${BARIS[r]}`;
                const punya = sel.has(nama);
                return (
                  <button key={nama} type="button" disabled={!(bisa && v.fase === 'pasang' && punya)}
                    className={`sg-sel ${x === -1 ? 'lepas' : ''} ${punya ? 'punya' : ''} ${pilih === nama ? 'pilih' : ''}`}
                    style={x != null && x >= 0 ? { background: pt[x]?.warna } : undefined}
                    onClick={() => setPilih(nama)}>{punya && x == null ? nama : ''}</button>
                );
              }),
            ])}
          </div>
        </div>

        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
          {v.fase === 'pasang' ? 'Pasang satu petak.' : v.fase === 'jual' ? 'Pencaplokan: jual, tukar, atau simpan sahammu.' : 'Beli sampai 3 saham.'}
        </TurnNote>
        {bisa && v.fase === 'pasang' && (
          <div className="sg-aksi">
            <div className="row">
              {tangan.map((t) => (
                <button key={t.petak} type="button" className={`btn small ${pilih === t.petak ? 'primary' : ''}`} disabled={t.jenis === 'tidak' || t.jenis === 'mati'}
                  onClick={() => setPilih(t.petak)}>{t.petak} · {LABEL[t.jenis]}</button>
              ))}
            </div>
            {pil?.jenis === 'dirikan' && (
              <div className="row"><span className="hint">Dirikan:</span>{pil.pilihan.map((i: number) => (
                <button key={i} type="button" className={`btn small ${dirikan === i ? 'primary' : ''}`} onClick={() => setDirikan(i)}><i className="sg-titik" style={{ background: pt[i].warna }} />{pt[i].nama}</button>
              ))}</div>
            )}
            {pil?.jenis === 'gabung' && pil.calon.length > 1 && (
              <div className="row"><span className="hint">Ukuran seri, yang bertahan:</span>{pil.calon.map((i: number) => (
                <button key={i} type="button" className={`btn small ${bertahan === i ? 'primary' : ''}`} onClick={() => setBertahan(i)}>{pt[i].nama}</button>
              ))}</div>
            )}
            <div className="row">
              <button type="button" className="btn primary" disabled={!pil || (pil.jenis === 'dirikan' && dirikan == null) || (pil.jenis === 'gabung' && pil.calon.length > 1 && bertahan == null)} onClick={pasang}>Pasang {pilih ?? ''}</button>
              {tangan.every((t) => t.jenis === 'tidak' || t.jenis === 'mati') && <button type="button" className="btn" onClick={() => act({ lewat: true })}>Tidak ada petak yang bisa dipasang</button>}
              {v.bisa_akhiri && <button type="button" className="btn bad" onClick={() => act({ akhiri: true })}>🏁 Akhiri game</button>}
            </div>
          </div>
        )}
        {g && (
          <div className="sg-gabung">
            <b>Pencaplokan:</b> {pt[g.bertahan]?.nama} mencaplok {pt[g.bubar]?.nama}. {g.giliran && <>Giliran <NameChip name={g.giliran} idx={idxOf(names, g.giliran)} /> memutuskan.</>}
            {bisa && v.fase === 'jual' && (
              <div className="row">
                <span>Sahammu {punyaBubar}:</span>
                <label>jual <input className="input sg-angka" type="number" min={0} max={punyaBubar} value={jual} onChange={(e) => setJual(Number(e.target.value))} /></label>
                <label>tukar (2:1) <input className="input sg-angka" type="number" min={0} step={2} max={punyaBubar} value={tukar} onChange={(e) => setTukar(Number(e.target.value))} /></label>
                <span className="hint">simpan {Math.max(0, punyaBubar - jual - tukar)}</span>
                <button type="button" className="btn primary" onClick={() => act({ jual, tukar })}>Kirim</button>
              </div>
            )}
          </div>
        )}
        {bisa && v.fase === 'beli' && (
          <div className="sg-aksi">
            <div className="row">
              {pt.map((x, i) => x.aktif && (
                <span key={i} className="sg-beli">
                  <i className="sg-titik" style={{ background: x.warna }} />{x.nama} {rp(x.harga)}
                  <button type="button" className="btn small" disabled={!beli[i]} onClick={() => setBeli({ ...beli, [i]: (beli[i] ?? 0) - 1 })}>−</button>
                  <b>{beli[i] ?? 0}</b>
                  <button type="button" className="btn small" disabled={totalBeli >= 3 || (beli[i] ?? 0) >= x.bank} onClick={() => setBeli({ ...beli, [i]: (beli[i] ?? 0) + 1 })}>+</button>
                </span>
              ))}
            </div>
            <div className="row">
              <button type="button" className="btn primary" disabled={biaya > (v.uang_saya ?? 0)} onClick={() => act({ beli })}>{totalBeli ? `Beli (${rp(biaya)})` : 'Lewati beli'}</button>
              {v.bisa_akhiri && <button type="button" className="btn bad" onClick={() => act({ beli, akhiri: true })}>🏁 Beli lalu akhiri game</button>}
            </div>
          </div>
        )}
        {v.akhir && <h2>🏁 Game selesai{v.akhir.oleh ? ` (diakhiri ${v.akhir.oleh})` : ''}</h2>}
      </div>
      <div className="side-stack">
        <div className="panel sg-tabel">
          <h3>Perusahaan</h3>
          <table>
            <thead><tr><th>PT</th><th>petak</th><th>harga</th><th>bank</th>{me != null && <th>punyamu</th>}</tr></thead>
            <tbody>{pt.map((x, i) => (
              <tr key={i} className={x.aktif ? '' : 'mati'}>
                <td><i className="sg-titik" style={{ background: x.warna }} />{x.nama}{x.aman ? ' 🛡️' : ''}</td>
                <td>{x.ukuran}</td><td>{x.aktif ? rp(x.harga) : '–'}</td><td>{x.bank}</td>{me != null && <td>{v.saham_saya?.[i] ?? 0}</td>}
              </tr>
            ))}</tbody>
          </table>
        </div>
        {v.uang && (
          <div className="panel">
            <h3>Pemain</h3>
            {names.map((n, i) => (
              <div key={n} className="row"><NameChip name={n} idx={i} /><b>{rp(v.uang[n])}</b>
                <span className="hint">{(v.saham?.[n] ?? []).map((j: number, k: number) => (j ? `${pt[k]?.nama} ${j}` : null)).filter(Boolean).join(' · ')}</span></div>
            ))}
          </div>
        )}
        <div className="panel">
          <h3>Kejadian</h3>
          <ul className="hist small">{[...(v.riwayat ?? [])].reverse().map((t: string, k: number) => <li key={k}>{t}</li>)}</ul>
        </div>
      </div>
    </div>
  );
}

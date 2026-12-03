/** Diplomasi Nusantara (ala Diplomacy): peta Nusantara, perintah serentak (tahan / gerak / dukung), penyesuaian unit. */
import { useEffect, useMemo, useRef } from 'react';
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

type Perintah = { u: string; o: 'tahan' | 'gerak' | 'dukung'; ke?: string | null; a?: string };
/** Huruf unit di peta: P = pasukan (darat), K = kapal/armada (laut). Server memakai A/F ala Diplomacy. */
const HURUF: Record<string, string> = { A: 'P', F: 'K' };
const huruf = (t?: string) => (t ? HURUF[t] ?? t : '');

export function RDiplomasi({ view: v, names, me, canAct, acted, act, draft, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const saya = me != null ? names[me] : null;
  const prov: Record<string, any> = v.prov ?? {};
  const unit: Record<string, any> = v.unit ?? {};
  const kunci = `${v.langkah}`;
  const [perintah, setPerintah] = useResetState<Record<string, Perintah>>({}, kunci);
  const [pilih, setPilih] = useResetState<string | null>(null, kunci);
  const [mode, setMode] = useResetState<'gerak' | 'dukung' | null>(null, kunci);
  const [didukung, setDidukung] = useResetState<string | null>(null, kunci);
  const [bangun, setBangun] = useResetState<Record<string, string>>({}, kunci);
  const [bubar, setBubar] = useResetState<string[]>([], kunci);
  const sisi = useMemo(() => {
    const m: Record<string, Record<string, string>> = {};
    for (const [a, b, j] of v.sisi ?? []) {
      (m[a] ??= {})[b] = j;
      (m[b] ??= {})[a] = j;
    }
    return m;
  }, [v.sisi]);
  const bisaGerak = (t: string, a: string, b: string) => {
    const j = sisi[a]?.[b];
    if (!j) return false;
    return t === 'A' ? ['k', 'd', 's'].includes(j) && prov[b]?.jenis !== 'laut' : ['k', 's', 'l'].includes(j) && prov[b]?.jenis !== 'darat';
  };
  const nama = (k?: string | null) => (k ? prov[k]?.nama ?? k : '');
  const warna = (n?: string | null) => (n ? v.kerajaan?.[n]?.warna ?? '#888' : '#888');
  const unitSaya: string[] = v.unit_saya ?? [];
  const sesuaiSaya: number | undefined = saya ? v.sesuai?.[saya] : undefined;
  const bangunDi: string[] = v.bangun_di ?? [];
  const wadah = useRef<HTMLDivElement>(null);
  useEffect(() => {
    // HP: peta digeser otomatis ke wilayah kerajaanmu
    const el = wadah.current;
    if (!el || el.scrollWidth <= el.clientWidth + 4) return;
    const xs = unitSaya.map((k) => prov[k]?.x).filter((x): x is number => typeof x === 'number');
    if (!xs.length) return;
    el.scrollLeft = ((Math.min(...xs) + Math.max(...xs)) / 200) * el.scrollWidth - el.clientWidth / 2;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [v.kerajaan_saya]);

  const simpan = (x: Record<string, Perintah>) => {
    setPerintah(x);
    draft?.({ perintah: Object.values(x) });
    setPilih(null);
    setMode(null);
    setDidukung(null);
  };
  const tujuanDukung = (u: string, sa: string) => {
    const out: string[] = [];
    if (bisaGerak(unit[u].t, u, sa)) out.push(sa);
    for (const k of Object.keys(prov)) if (k !== sa && bisaGerak(unit[u].t, u, k) && bisaGerak(unit[sa].t, sa, k)) out.push(k);
    return out;
  };
  const sasaran = new Set<string>();
  if (bisa && v.fase === 'perintah' && pilih && unit[pilih]) {
    if (mode === 'gerak') Object.keys(prov).forEach((k) => bisaGerak(unit[pilih].t, pilih, k) && sasaran.add(k));
    if (mode === 'dukung' && !didukung) Object.keys(unit).forEach((k) => k !== pilih && tujuanDukung(pilih, k).length && sasaran.add(k));
    if (mode === 'dukung' && didukung) tujuanDukung(pilih, didukung).forEach((k) => sasaran.add(k));
  }
  if (bisa && v.fase === 'bangun') bangunDi.forEach((k) => sasaran.add(k));

  const kirimBangun = (b: Record<string, string>, d: string[]) => {
    setBangun(b);
    setBubar(d);
    draft?.((sesuaiSaya ?? 0) > 0 ? { bangun: Object.entries(b) } : { bubar: d });
  };
  const ketuk = (k: string) => {
    if (!bisa) return;
    if (v.fase === 'bangun') {
      if (sesuaiSaya == null) return;
      if (sesuaiSaya > 0 && bangunDi.includes(k)) {
        const x = { ...bangun };
        const bisaArmada = prov[k]?.jenis !== 'darat';
        if (!x[k]) {
          if (Object.keys(x).length >= sesuaiSaya) return;
          x[k] = 'A';
        } else if (x[k] === 'A' && bisaArmada) x[k] = 'F';
        else delete x[k];
        kirimBangun(x, bubar);
      } else if (sesuaiSaya < 0 && unitSaya.includes(k)) {
        if (bubar.includes(k)) kirimBangun(bangun, bubar.filter((y) => y !== k));
        else if (bubar.length < -sesuaiSaya) kirimBangun(bangun, [...bubar, k]);
      }
      return;
    }
    if (v.fase !== 'perintah') return;
    if (pilih && mode === 'gerak' && sasaran.has(k)) return simpan({ ...perintah, [pilih]: { u: pilih, o: 'gerak', ke: k } });
    if (pilih && mode === 'dukung' && !didukung && sasaran.has(k)) return setDidukung(k);
    if (pilih && mode === 'dukung' && didukung && sasaran.has(k)) {
      return simpan({ ...perintah, [pilih]: { u: pilih, o: 'dukung', a: didukung, ke: k === didukung ? null : k } });
    }
    if (unitSaya.includes(k)) {
      setPilih(pilih === k ? null : k);
      setMode(null);
      setDidukung(null);
    } else {
      setPilih(null);
      setMode(null);
      setDidukung(null);
    }
  };
  const teks = (p: Perintah) =>
    p.o === 'tahan' ? 'bertahan' : p.o === 'gerak' ? `→ ${nama(p.ke)}` : `dukung ${nama(p.a)}${p.ke ? ` → ${nama(p.ke)}` : ' bertahan'}`;
  const teksHasil = (x: any) =>
    x.o === 'tahan' ? 'bertahan' : x.o === 'gerak' ? `→ ${nama(x.ke)}` : `dukung ${nama(x.a)}${x.ke ? ` → ${nama(x.ke)}` : ' bertahan'}`;
  const ujung = (p: Perintah) => (p.o === 'gerak' ? p.ke : p.ke ?? p.a) as string;
  const label = (x: any) => (x.x < 10 ? { a: 'start', x: x.x - 2.6 } : x.x > 90 ? { a: 'end', x: x.x + 2.6 } : { a: 'middle', x: x.x });

  return (
    <div className="game-grid dp">
      <div className="panel">
        <div className="row">
          <b>Tahun {v.tahun}/{v.batas_tahun} · {v.musim}</b>
          <span className="tag-mini">menang: {v.target} dari {v.total_pusat} ⭐</span>
          <span className="spacer" />
          {saya && v.kerajaan_saya && <b style={{ color: warna(saya) }}>Kamu: {v.kerajaan_saya}</b>}
        </div>
        <div className="dp-peta-wrap" ref={wadah}>
          <svg className="dp-peta" viewBox="0 2 100 66" role="img" aria-label="Peta Nusantara">
            <defs>
              <marker id="dp-panah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto">
                <path d="M0,0 L10,5 L0,10 z" fill="#ffd34d" />
              </marker>
            </defs>
            {(v.sisi ?? []).map(([a, b, j]: string[], i: number) => (
              <line key={i} x1={prov[a].x} y1={prov[a].y} x2={prov[b].x} y2={prov[b].y} className={`dp-sisi ${j}`} />
            ))}
            {Object.entries(perintah).map(([u, p]) => p.o !== 'tahan' && prov[ujung(p)] && (
              <line key={`o${u}`} x1={prov[u].x} y1={prov[u].y} x2={prov[ujung(p)].x} y2={prov[ujung(p)].y}
                className={`dp-order ${p.o}`} markerEnd="url(#dp-panah)" />
            ))}
            {Object.entries(prov).map(([k, x]: [string, any]) => {
              const milik = v.milik?.[k];
              const u = unit[k];
              const lb = label(x);
              return (
                <g key={k} onClick={() => ketuk(k)} className="dp-prov" data-prov={k} data-unit={u?.p} data-tipe={u?.t}>
                  <title>{x.nama}{x.pusat ? ' (pusat logistik)' : ''}{milik ? ` · milik ${milik}` : ''}</title>
                  <circle cx={x.x} cy={x.y} r={x.jenis === 'laut' ? 2.6 : 2.2}
                    className={`dp-${x.jenis} ${pilih === k ? 'pilih' : ''} ${sasaran.has(k) ? 'sasaran' : ''} ${didukung === k ? 'didukung' : ''}`}
                    style={milik ? { stroke: warna(milik), strokeWidth: 0.9 } : undefined} />
                  {x.pusat && <text x={x.x + 1.5} y={x.y - 1.3} fontSize={1.9} className="dp-bintang">★</text>}
                  <text x={lb.x} y={x.y + (x.jenis === 'laut' ? 4.6 : 4)} fontSize={1.45} textAnchor={lb.a} className={`dp-nama ${x.jenis}`}>{x.nama}</text>
                  {u && (
                    <>
                      <circle cx={x.x} cy={x.y} r={1.65} fill={warna(u.p)} stroke={bubar.includes(k) ? '#ff4d4d' : '#111'} strokeWidth={bubar.includes(k) ? 0.6 : 0.25} />
                      <text x={x.x} y={x.y + 0.68} fontSize={1.9} textAnchor="middle" fill="#fff" fontWeight={900}>{huruf(u.t)}</text>
                    </>
                  )}
                  {bangun[k] && <text x={x.x} y={x.y + 0.75} fontSize={2.2} textAnchor="middle" fill="#ffd34d" fontWeight={900}>+{huruf(bangun[k])}</text>}
                </g>
              );
            })}
          </svg>
        </div>
        <div className="row hint dp-legenda">
          <span><b>P</b> pasukan (darat)</span><span><b>K</b> kapal/armada (laut)</span><span>★ pusat logistik</span>
          <span>── darat · ┄ selat · ╌ laut</span>
        </div>

        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
          {v.fase === 'bangun' ? 'Penyesuaian unit akhir tahun.' : 'Ketuk unitmu, pilih perintah, lalu kirim. Unit tanpa perintah bertahan.'}
        </TurnNote>
        {bisa && v.fase === 'perintah' && (
          <div className="dp-aksi">
            {pilih && unit[pilih] && (
              <div className="row">
                <b>{nama(pilih)} ({unit[pilih].t === 'A' ? 'pasukan' : 'kapal'}):</b>
                <button type="button" className="btn small" onClick={() => simpan({ ...perintah, [pilih]: { u: pilih, o: 'tahan' } })}>🛡️ Tahan</button>
                <button type="button" className={`btn small ${mode === 'gerak' ? 'primary' : ''}`} onClick={() => { setMode('gerak'); setDidukung(null); }}>➡️ Gerak</button>
                <button type="button" className={`btn small ${mode === 'dukung' ? 'primary' : ''}`} onClick={() => { setMode('dukung'); setDidukung(null); }}>🤝 Dukung</button>
                {mode && (
                  <span className="hint">
                    {mode === 'gerak' ? 'Ketuk tujuan yang menyala.' : didukung ? `Mendukung ${nama(didukung)}: ketuk tujuannya, atau ketuk unit itu sendiri untuk dukung bertahan.` : 'Ketuk unit yang mau didukung (boleh unit kerajaan lain).'}
                  </span>
                )}
              </div>
            )}
            <ul className="hist small dp-daftar">
              {unitSaya.map((u) => (
                <li key={u}>
                  <b>{huruf(unit[u]?.t)} {nama(u)}</b> {perintah[u] ? teks(perintah[u]) : <span className="hint">bertahan (bawaan)</span>}
                  {perintah[u] && (
                    <button type="button" className="btn small" aria-label={`hapus perintah ${nama(u)}`} onClick={() => { const x = { ...perintah }; delete x[u]; simpan(x); }}>✕</button>
                  )}
                </li>
              ))}
            </ul>
            <button type="button" className="btn primary" onClick={() => act({ perintah: Object.values(perintah) })}>Kirim perintah</button>
          </div>
        )}
        {bisa && v.fase === 'bangun' && sesuaiSaya != null && (
          <div className="dp-aksi">
            {sesuaiSaya > 0 ? (
              <p>Kamu boleh membangun hingga <b>{sesuaiSaya}</b> unit. Ketuk pusat asal yang menyala: sekali = pasukan (P), dua kali = kapal (K), tiga kali = batal. Kapal hanya di pusat pesisir.</p>
            ) : (
              <p>Pusat logistikmu berkurang: pilih <b>{-sesuaiSaya}</b> unit untuk dibubarkan ({bubar.length}/{-sesuaiSaya}).</p>
            )}
            <button type="button" className="btn primary" disabled={sesuaiSaya < 0 && bubar.length !== -sesuaiSaya}
              onClick={() => act(sesuaiSaya > 0 ? { bangun: Object.entries(bangun) } : { bubar })}>
              {sesuaiSaya > 0 ? `Bangun ${Object.keys(bangun).length} unit` : 'Bubarkan'}
            </button>
          </div>
        )}
        {!bisa && v.fase === 'bangun' && <p className="hint">Menunggu kerajaan lain menyesuaikan jumlah unit…</p>}
        {v.pemenang && <h2>🏆 {(v.pemenang as string[]).join(' & ')} menang!</h2>}
        {v.hasil && (
          <div className="dp-hasil">
            <h3>Hasil {v.hasil.label}</h3>
            <ul className="hist small">
              {(v.hasil.rinci ?? []).map((x: any) => (
                <li key={x.u} className={x.ok ? '' : 'gagal'}>
                  <span className="dp-titik" style={{ background: warna(x.p) }} /> {huruf(x.t)} {nama(x.u)} {teksHasil(x)} {x.ok ? '✓' : '✗'}
                  {x.putus ? ' · dukungan terputus' : ''}{x.terusir ? ' · terusir (bubar)' : ''}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Kerajaan</h3>
          {Object.entries(v.kerajaan ?? {}).map(([n, k]: [string, any]) => (
            <div key={n} className="row dp-kj">
              <span className="dp-titik" style={{ background: k.warna }} />
              <b>{k.nama}</b>
              <NameChip name={n} idx={idxOf(names, n)} />
              <span className="hint">★{k.pusat} · unit {k.unit}{v.sesuai?.[n] ? ` · ${v.sesuai[n] > 0 ? '+' : ''}${v.sesuai[n]}` : ''}</span>
            </div>
          ))}
          <p className="hint">Negosiasi & janji lewat Discord — tidak ada yang mengikat!</p>
        </div>
        <div className="panel">
          <h3>Riwayat</h3>
          <ul className="hist small">{[...(v.riwayat ?? [])].reverse().map((t: string, k: number) => <li key={k}>{t}</li>)}</ul>
        </div>
      </div>
    </div>
  );
}

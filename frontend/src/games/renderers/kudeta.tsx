/** Kudeta (ala Coup): kartu peran rahasia, aksi dengan pengakuan, tantang, blok, buang kartu, tukar kartu. */
import { useState } from 'react';
import { NameChip, TurnNote, useResetState, type RenderProps } from './common';

const IKON: Record<string, string> = { Bendahara: '💰', Pembunuh: '🗡️', Panglima: '⚓', Duta: '📜', Permaisuri: '👑' };
const KEMAMPUAN: [string, string][] = [
  ['Bendahara', 'Pajak +3 · blok bantuan asing'],
  ['Pembunuh', 'Bunuh (bayar 3)'],
  ['Panglima', 'Rampas 2 koin · blok rampas'],
  ['Duta', 'Tukar kartu · blok rampas'],
  ['Permaisuri', 'Blok bunuh'],
];

export function RKudeta({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const saya = me != null ? names[me] : null;
  const fase: string = v.fase;
  const info = v.info_aksi ?? {};
  const [target, setTarget] = useResetState<number | null>(null, `${v.langkah}`);
  const [simpan, setSimpan] = useResetState<number[]>([], `${v.langkah}`);
  const [bantu, setBantu] = useState(false);
  const aku = (v.pemain ?? []).find((p: any) => p.nama === saya);
  const lawan = (v.pemain ?? []).map((p: any, i: number) => ({ ...p, i })).filter((p: any) => p.hidup && p.nama !== saya);
  const a = v.aksi;
  const wajibKudeta = (aku?.koin ?? 0) >= 10;

  const kirimAksi = (j: string) => {
    const x = info[j];
    if (x?.target) {
      if (target == null) return;
      act({ aksi: j, target });
    } else act({ aksi: j });
  };

  return (
    <div className="game-grid kd">
      <div className="panel">
        {me != null && (
          <div className="kd-tangan">
            {(v.kartu_saya ?? []).map((k: any, i: number) => (
              <div key={i} className={`kd-kartu ${k.buka ? 'buka' : ''}`}>
                <span className="kd-ikon">{IKON[k.r]}</span><b>{k.r}</b>{k.buka && <small>(hilang)</small>}
              </div>
            ))}
            <div className="kd-koin">🪙 {aku?.koin ?? 0}</div>
          </div>
        )}
        <div className="kd-meja">
          {(v.pemain ?? []).map((p: any, i: number) => (
            <div key={p.nama} className={`kd-p ${v.giliran === p.nama && fase !== 'selesai' ? 'turn' : ''} ${p.hidup ? '' : 'out'}`}>
              <NameChip name={p.nama} idx={i} />
              <span>🪙 {p.koin}</span>
              <span className="kd-mini">{p.kartu.map((r: string | null, k: number) => (
                <span key={k} className={p.buka[k] ? 'mati' : ''}>{r ? `${IKON[r]} ${r}` : '🂠'}</span>
              ))}</span>
            </div>
          ))}
        </div>

        {a && fase !== 'aksi' && (
          <div className="kd-situasi">
            <b>{a.pemain}</b>: {a.label}{a.target ? ` → ${a.target}` : ''}{a.klaim ? ` (mengaku ${IKON[a.klaim]} ${a.klaim})` : ''}
            {v.blok && <div>🛡️ <b>{v.blok.pemain}</b> memblok dengan mengaku {IKON[v.blok.klaim]} {v.blok.klaim}</div>}
          </div>
        )}
        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>
          {fase === 'aksi' ? 'Pilih aksimu.' : fase === 'buang' ? 'Pilih kartu yang dibuang.' : fase === 'tukar' ? 'Pilih kartu yang disimpan.' : 'Tanggapi: lewat, tantang, atau blok.'}
        </TurnNote>
        {!bisa && fase === 'buang' && <p className="hint">Menunggu {v.tunggu} memilih kartu yang dibuang…</p>}

        {bisa && fase === 'aksi' && (
          <div className="kd-aksi">
            <div className="row">
              <span className="hint">Sasaran:</span>
              {lawan.map((p: any) => (
                <button key={p.nama} type="button" className={`btn small ${target === p.i ? 'primary' : ''}`} onClick={() => setTarget(p.i)}>{p.nama} · 🪙{p.koin}</button>
              ))}
            </div>
            <div className="kd-tombol">
              {Object.entries(info).map(([j, x]: [string, any]) => {
                const mati = (wajibKudeta && j !== 'kudeta') || (aku?.koin ?? 0) < x.biaya || (x.target && target == null);
                return (
                  <button key={j} type="button" className={`btn ${x.klaim ? 'klaim' : ''}`} disabled={mati} onClick={() => kirimAksi(j)}>
                    {x.klaim ? `${IKON[x.klaim]} ` : ''}{x.label}
                  </button>
                );
              })}
            </div>
            {wajibKudeta && <p className="hint">Koinmu 10 atau lebih: wajib Kudeta.</p>}
          </div>
        )}
        {bisa && (fase === 'respon' || fase === 'respon_blok') && (
          <div className="row">
            <button type="button" className="btn big" onClick={() => act('lewat')}>Lewat</button>
            {(fase === 'respon_blok' || a?.klaim) && <button type="button" className="btn big bad" onClick={() => act('tantang')}>⚔️ Tantang!</button>}
            {fase === 'respon' && (a?.jenis === 'bantuan' || a?.target === saya) && (info[a.jenis]?.blok ?? []).map((r: string) => (
              <button key={r} type="button" className="btn big primary" onClick={() => act({ blok: r })}>🛡️ Blok ({IKON[r]} {r})</button>
            ))}
          </div>
        )}
        {bisa && fase === 'buang' && (
          <div className="row">
            {(v.kartu_saya ?? []).map((k: any, i: number) => !k.buka && (
              <button key={i} type="button" className="btn big bad" onClick={() => act({ buang: i })}>Buang {IKON[k.r]} {k.r}</button>
            ))}
          </div>
        )}
        {bisa && fase === 'tukar' && (
          <div className="kd-aksi">
            <p>Simpan <b>{v.simpan_berapa}</b> kartu:</p>
            <div className="row">
              {(v.pilihan_tukar ?? []).map((r: string, i: number) => (
                <button key={i} type="button" className={`btn ${simpan.includes(i) ? 'primary' : ''}`}
                  onClick={() => setSimpan(simpan.includes(i) ? simpan.filter((x) => x !== i) : [...simpan, i].slice(-v.simpan_berapa))}>
                  {IKON[r]} {r}
                </button>
              ))}
            </div>
            <button type="button" className="btn primary" disabled={simpan.length !== v.simpan_berapa} onClick={() => act({ simpan })}>Simpan</button>
          </div>
        )}
        {fase === 'selesai' && <h2>🏆 {v.pemain.find((p: any) => p.hidup)?.nama ?? '—'} menang!</h2>}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Kejadian</h3>
          <ul className="hist small">{[...(v.riwayat ?? [])].reverse().map((t: string, k: number) => <li key={k}>{t}</li>)}</ul>
        </div>
        <div className="panel">
          <button type="button" className="btn small" onClick={() => setBantu(!bantu)}>{bantu ? 'Tutup' : 'Lihat'} daftar peran</button>
          {bantu && <ul className="hist small">{KEMAMPUAN.map(([r, t]) => <li key={r}>{IKON[r]} <b>{r}</b>: {t}</li>)}</ul>}
          <p className="hint">Tumpukan: {v.dek} kartu (3 tiap peran).</p>
        </div>
      </div>
    </div>
  );
}

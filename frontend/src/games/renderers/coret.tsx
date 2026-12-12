/** Coret Berantai (gaya Gartic Phone): tulis → gambar → tebak → gambar → … lalu album & ❤️. */
import { useState } from 'react';
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';
import { Kanvas, type Op } from './kanvas';

const CONTOH = ['kucing naik sepeda sambil makan martabak', 'nenek main skateboard di atap rumah', 'robot belajar menari jaipong',
  'pinguin tersesat di gurun pasir', 'dinosaurus antre beli bakso'];

const JUDUL: Record<string, string> = { tulis: '✍️ menulis', gambar: '🎨 menggambar', tebak: '🤔 menebak' };

export function AlbumCoret({ rantai, names, me, sukaItem, pilih, onToggle, maks }: {
  rantai: any[][]; names: string[]; me: number | null; sukaItem?: Record<string, number>;
  pilih?: string[]; onToggle?: (key: string) => void; maks?: number;
}) {
  const [k, setK] = useState(0);
  const r = rantai[Math.min(k, rantai.length - 1)] ?? [];
  return (
    <div className="cb-album">
      <div className="cb-nav row">
        <button type="button" className="btn small" disabled={k <= 0} onClick={() => setK(k - 1)} aria-label="Rantai sebelumnya">◀</button>
        <b>Rantai {k + 1}/{rantai.length}</b>
        <span className="hint">dimulai {names[r[0]?.oleh] ?? '?'}</span>
        <span className="spacer" />
        <button type="button" className="btn small" disabled={k >= rantai.length - 1} onClick={() => setK(k + 1)} aria-label="Rantai berikutnya">▶</button>
      </div>
      <div className="cb-titik" role="tablist" aria-label="Pilih rantai">
        {rantai.map((_, i) => (
          <button key={i} type="button" role="tab" aria-selected={i === k} className={i === k ? 'on' : ''} onClick={() => setK(i)}
            aria-label={`Rantai ${i + 1}`}>{i + 1}</button>
        ))}
      </div>
      <ol className="cb-item-list">
        {r.map((it: any, i: number) => {
          const key = `${k}:${i}`;
          const punyaku = it.oleh === me;
          const dipilih = !!pilih?.includes(key);
          const bisa = !!onToggle && !punyaku && (dipilih || (pilih?.length ?? 0) < (maks ?? 3));
          return (
            <li key={key} className={`cb-item cb-${it.jenis}`}>
              <div className="cb-item-kepala">
                <span className="cb-oleh" style={{ ['--c' as string]: seatColor(it.oleh) }}>{names[it.oleh] ?? it.nama}</span>
                <span className="hint">{JUDUL[it.jenis]}</span>
                <span className="spacer" />
                {sukaItem && (sukaItem[key] ?? 0) > 0 && <span className="cb-hati-n">❤️ {sukaItem[key]}</span>}
                {onToggle && !punyaku && (
                  <button type="button" className={`cb-hati ${dipilih ? 'on' : ''}`} disabled={!bisa} onClick={() => onToggle(key)}
                    aria-pressed={dipilih} aria-label={`${dipilih ? 'Batal suka' : 'Suka'} hasil ${names[it.oleh]}`}>{dipilih ? '❤️' : '🤍'}</button>
                )}
              </div>
              {it.jenis === 'gambar'
                ? <Kanvas ops={it.isi as Op[]} label={`Gambar ${names[it.oleh]}`} />
                : <p className="cb-teks">“{it.isi}”</p>}
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export function RCoret({ view: v, names, me, canAct, acted, act, draft, replay }: RenderProps) {
  const kunci = v.kunci_giliran as string;
  const [teks, setTeks] = useResetState('', kunci);
  const [ops, setOps] = useResetState<Op[]>([], kunci);
  const [suka, setSuka] = useResetState<string[]>([], kunci);
  const bisa = canAct && !replay && me != null;
  const [contoh] = useState(() => CONTOH[Math.floor(Math.random() * CONTOH.length)]);

  if (v.fase === 'album' || v.fase === 'selesai') {
    const toggle = (key: string) => {
      const baru = suka.includes(key) ? suka.filter((x) => x !== key) : [...suka, key];
      setSuka(baru);
      draft?.({ suka: baru.map((x) => x.split(':').map(Number)) });
    };
    return (
      <div className="panel cb">
        {v.fase === 'album' ? (
          <>
            <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Buka tiap rantai dan beri ❤️ ke hasil yang paling lucu.</TurnNote>
            {bisa && (
              <div className="row cb-kirim">
                <span className="hint">❤️ dipilih: <b>{suka.length}/{v.suka_maks}</b> (tidak bisa untuk hasilmu sendiri)</span>
                <span className="spacer" />
                <button type="button" className="btn primary" onClick={() => act({ suka: suka.map((x) => x.split(':').map(Number)) })}>Kirim ❤️</button>
              </div>
            )}
          </>
        ) : <h3>Album Coret Berantai</h3>}
        <AlbumCoret rantai={v.rantai ?? []} names={names} me={me} sukaItem={v.suka_item}
          pilih={v.fase === 'album' && bisa ? suka : undefined} onToggle={v.fase === 'album' && bisa ? toggle : undefined} maks={v.suka_maks} />
      </div>
    );
  }

  const tugas = v.tugas as string;
  const sumber = v.sumber;
  return (
    <div className="panel cb">
      <div className="row cb-head">
        <b>Langkah {v.langkah + 1}/{v.total}</b>
        <span className="tag-mini">{JUDUL[tugas]}</span>
      </div>
      {me == null && <p className="hint">Kamu menonton. Isi rantai baru terlihat di album akhir.</p>}
      {me != null && (acted || !bisa) && !replay && (
        <p className="turn-note done">{acted ? 'Terkirim! Menunggu pemain lain…' : 'Menunggu langkah berikutnya…'}</p>
      )}
      {me != null && bisa && tugas === 'tulis' && (
        <div className="cb-tugas">
          <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Tulis satu kalimat lucu untuk digambar orang lain.</TurnNote>
          <input className="input cb-input" value={teks} maxLength={80} placeholder={`misalnya: ${contoh}`} aria-label="Kalimatmu"
            onChange={(e) => { setTeks(e.target.value); if (e.target.value.trim()) draft?.({ teks: e.target.value }); }}
            onKeyDown={(e) => { if (e.key === 'Enter' && teks.trim()) act({ teks }); }} />
          <button type="button" className="btn primary" disabled={!teks.trim()} onClick={() => act({ teks })}>Kirim kalimat</button>
        </div>
      )}
      {me != null && bisa && tugas === 'gambar' && (
        <div className="cb-tugas">
          <p className="cb-sumber">Gambarkan: <b>“{sumber?.isi}”</b></p>
          <Kanvas ops={ops} bisaGambar onUbah={(o) => { setOps(o); draft?.({ gambar: o }); }} />
          <button type="button" className="btn primary" onClick={() => act({ gambar: ops })}>Kirim gambar</button>
        </div>
      )}
      {me != null && bisa && tugas === 'tebak' && (
        <div className="cb-tugas">
          <p className="cb-sumber">Ini gambar apa?</p>
          <Kanvas ops={(sumber?.isi ?? []) as Op[]} label="Gambar yang harus ditebak" />
          <input className="input cb-input" value={teks} maxLength={80} placeholder="Tulis tebakanmu (satu kalimat)" aria-label="Tebakanmu"
            onChange={(e) => { setTeks(e.target.value); if (e.target.value.trim()) draft?.({ teks: e.target.value }); }}
            onKeyDown={(e) => { if (e.key === 'Enter' && teks.trim()) act({ teks }); }} />
          <button type="button" className="btn primary" disabled={!teks.trim()} onClick={() => act({ teks })}>Kirim tebakan</button>
        </div>
      )}
      <p className="hint">Waktu habis → tulisan/coretan yang sedang di layar terkirim otomatis.</p>
    </div>
  );
}

import { useState } from 'react';
import { load, save } from '../storage';
import type { GameMeta, PresetMeta, SettingMeta } from './hubApi';
import { KartuEditor } from './KartuEditor';

const GRUP: [SettingMeta['grup'], string, string][] = [
  ['dasar', 'Dasar', ''],
  ['informasi', '🌫️ Informasi (kabut)', 'Apa yang boleh dilihat pemain. Semua rahasia dibuka di layar hasil & replay.'],
  ['aturan', '⚖️ Aturan', 'Variasi aturan yang mengubah strategi.'],
  ['kejutan', '🎲 Kejutan', 'Kejadian acak dari seed match (sama untuk semua pemain, bot tetap tanpa keacakan).'],
];

export function defaultSettings(meta: GameMeta): Record<string, any> {
  return Object.fromEntries(meta.settings.map((s) => [s.id, s.default]));
}

/** Setting tampil kalau semua syarat `jika` terpenuhi (misalnya batas faktor hanya untuk mode faktor acak). */
export function settingVisible(st: SettingMeta, values: Record<string, any>): boolean {
  if (!st.jika) return true;
  return Object.entries(st.jika).every(([k, want]) => {
    const v = values[k];
    if (Array.isArray(want)) return want.includes(v);
    if (want && typeof want === 'object') {
      // {"min": 1} = angka minimal sekian, {"bukan": x} = selain nilai itu
      const w = want as { min?: number; bukan?: unknown };
      if (w.min != null && !(Number(v) >= w.min)) return false;
      if ('bukan' in w && v === w.bukan) return false;
      return true;
    }
    return v === want;
  });
}

const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

/** Nilai setelah preset diterapkan: pengaturan "dasar" (jumlah ronde, modal, dst.) tidak disentuh. */
function applyPreset(meta: GameMeta, values: Record<string, any>, nilai: Record<string, any>): Record<string, any> {
  const next = { ...values };
  for (const st of meta.settings) if (st.grup !== 'dasar') next[st.id] = st.default;
  for (const [k, v] of Object.entries(nilai)) if (meta.settings.some((st) => st.id === k)) next[k] = v;
  return next;
}

function presetMatches(meta: GameMeta, values: Record<string, any>, nilai: Record<string, any>): boolean {
  const target = applyPreset(meta, values, nilai);
  return meta.settings.every((st) => st.grup === 'dasar' || same(values[st.id] ?? st.default, target[st.id]));
}

interface SavedPreset {
  nama: string;
  nilai: Record<string, any>;
}
const savedKey = (gid: string) => `mabar-preset-${gid}`;

export function matchingPreset(meta: GameMeta, values: Record<string, any>): string | null {
  const all: { nama: string; nilai: Record<string, any> }[] = [...(meta.presets ?? []), ...load<SavedPreset[]>(savedKey(meta.id), [])];
  return all.find((p) => presetMatches(meta, values, p.nilai))?.nama ?? null;
}

function shown(st: SettingMeta, v: any): string {
  if (st.jenis === 'teks') {
    const n = String(v ?? '').split('\n').filter((x) => x.trim()).length;
    return n ? `${n} baris` : 'kosong';
  }
  if (st.jenis === 'kartu') return Array.isArray(v) && v.length ? `${v.length} kartu: ${v.map((k: any) => `${k.simbol} ${k.nama}`).join(', ')}` : 'tidak ada';
  if (st.jenis === 'bool') return v ? 'ya' : 'tidak';
  if (st.jenis === 'pilihan') return st.pilihan?.find((p) => p[0] === v)?.[1] ?? String(v);
  if (typeof v === 'number') return v.toLocaleString('id-ID', { maximumFractionDigits: 3 });
  return String(v);
}

/** Perkecil foto di browser (maks 360 px, JPEG) sebelum diunggah, supaya ringan untuk semua pemain. */
function kecilkanFoto(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      const k = Math.min(1, 360 / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.max(1, Math.round(img.width * k));
      c.height = Math.max(1, Math.round(img.height * k));
      c.getContext('2d')?.drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      resolve(c.toDataURL('image/jpeg', 0.82));
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error('File itu bukan gambar yang bisa dibaca.'));
    };
    img.src = url;
  });
}

/** Isian teks bebas (satu item per baris), opsional dengan tombol unggah foto. */
function TeksField({ st, val, disabled, onChange, uploadFoto }: {
  st: SettingMeta; val: string; disabled?: boolean; onChange: (v: string) => void; uploadFoto?: (data: string) => Promise<string>;
}) {
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const onFiles = async (files: FileList | null) => {
    if (!files?.length || !uploadFoto) return;
    setBusy(true);
    setErr('');
    let text = val;
    try {
      for (const f of Array.from(files).slice(0, 10)) {
        const data = await kecilkanFoto(f);
        const id = await uploadFoto(data);
        const nama = f.name.replace(/\.[^.]+$/, '').replace(/[_-]+/g, ' ').trim().slice(0, 30) || 'Foto';
        text = `${text.trim() ? `${text.trimEnd()}\n` : ''}foto:${id} ${nama}`;
        onChange(text);
      }
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className={`field set-field wide ${val !== st.default ? 'changed' : ''}`}>
      <span>{st.label}</span>
      <textarea className="input set-teks" rows={4} value={val} disabled={disabled} spellCheck={false} aria-label={st.label}
        onChange={(e) => onChange(e.target.value)} />
      {st.foto && uploadFoto && !disabled && (
        <label className="btn small set-foto">
          {busy ? '⏳ Mengunggah…' : '📷 Unggah foto'}
          <input type="file" accept="image/*" multiple hidden disabled={busy} onChange={(e) => { onFiles(e.target.files); e.target.value = ''; }} />
        </label>
      )}
      {err && <small className="bad">{err}</small>}
      {st.ket && <small className="hint">{st.ket}</small>}
    </div>
  );
}

function Field({ st, val, disabled, onChange }: { st: SettingMeta; val: any; disabled?: boolean; onChange: (v: any) => void }) {
  return (
    <label className={`field set-field ${val !== st.default ? 'changed' : ''}`}>
      <span>{st.label}</span>
      {st.jenis === 'bool' ? (
        <select className="input" value={val ? '1' : '0'} disabled={disabled} onChange={(e) => onChange(e.target.value === '1')}>
          <option value="1">Ya</option>
          <option value="0">Tidak</option>
        </select>
      ) : st.jenis === 'pilihan' ? (
        <select className="input" value={String(val)} disabled={disabled} onChange={(e) => onChange(e.target.value)}>
          {(st.pilihan ?? []).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
      ) : (
        <input type="number" value={val} disabled={disabled} min={st.min ?? undefined} max={st.max ?? undefined}
          step={st.jenis === 'float' ? 0.01 : 1}
          onChange={(e) => onChange(e.target.value === '' ? '' : Number(e.target.value))} />
      )}
      {st.ket && <small className="hint">{st.ket}</small>}
    </label>
  );
}

/** Form pengaturan game: preset cepat, lalu pengaturan dikelompokkan (Dasar, Informasi, Aturan, Kejutan). */
export function SettingsForm({ meta, values, onChange, disabled, uploadFoto }: {
  meta: GameMeta; values: Record<string, any>; onChange: (v: Record<string, any>) => void; disabled?: boolean;
  uploadFoto?: (data: string) => Promise<string>;
}) {
  const [saved, setSaved] = useState<SavedPreset[]>(() => load<SavedPreset[]>(savedKey(meta.id), []));
  if (!meta.settings.length) return <p className="hint">Game ini tidak punya pengaturan.</p>;
  const presets: PresetMeta[] = meta.presets ?? [];
  const persist = (list: SavedPreset[]) => {
    setSaved(list);
    save(savedKey(meta.id), list);
  };
  const saveCurrent = () => {
    const nama = window.prompt('Nama preset (disimpan di browser ini):', 'Aturanku')?.trim();
    if (!nama) return;
    const nilai = Object.fromEntries(meta.settings.filter((st) => st.grup !== 'dasar').map((st) => [st.id, values[st.id] ?? st.default]));
    persist([...saved.filter((p) => p.nama !== nama), { nama: nama.slice(0, 24), nilai }]);
  };
  const hasGroup = (g: string) => meta.settings.some((st) => st.grup === g);
  return (
    <div className="settings-form">
      {(presets.length > 1 || saved.length > 0) && (
        <div className="preset-row" role="group" aria-label="Preset aturan">
          {presets.map((p) => (
            <button key={p.id} type="button" className={`btn small ${presetMatches(meta, values, p.nilai) ? 'primary' : ''}`} disabled={disabled}
              title={p.ket} onClick={() => onChange(applyPreset(meta, values, p.nilai))}>{p.nama}</button>
          ))}
          {saved.map((p) => (
            <span key={p.nama} className="saved-preset">
              <button type="button" className={`btn small ${presetMatches(meta, values, p.nilai) ? 'primary' : ''}`} disabled={disabled}
                onClick={() => onChange(applyPreset(meta, values, p.nilai))}>⭐ {p.nama}</button>
              {!disabled && (
                <button type="button" className="btn small" aria-label={`Hapus preset ${p.nama}`}
                  onClick={() => persist(saved.filter((x) => x.nama !== p.nama))}>✕</button>
              )}
            </span>
          ))}
          {!disabled && <button type="button" className="btn small" onClick={saveCurrent}>💾 Simpan preset</button>}
        </div>
      )}
      {presets.find((p) => presetMatches(meta, values, p.nilai))?.ket && (
        <p className="hint">{presets.find((p) => presetMatches(meta, values, p.nilai))?.ket}</p>
      )}
      {GRUP.filter(([g]) => hasGroup(g)).map(([g, label, ket]) => {
        const list = meta.settings.filter((st) => st.grup === g && settingVisible(st, values));
        const changed = list.filter((st) => !same(values[st.id] ?? st.default, st.default)).length;
        return (
          <details key={g} className="set-group" open={g === 'dasar' || changed > 0}>
            <summary>{label}{changed > 0 && <span className="tag-mini host">{changed} diubah</span>}</summary>
            {ket && <p className="hint">{ket}</p>}
            <div className="fields">
              {list.map((st) => st.jenis === 'kartu' ? (
                <div key={st.id} className={`field set-field wide ${!same(values[st.id] ?? st.default, st.default) ? 'changed' : ''}`}>
                  <span>{st.label}</span>
                  <KartuEditor gid={meta.id} value={(values[st.id] ?? st.default) as any[]} contoh={meta.contoh_kustom ?? []} disabled={disabled}
                    onChange={(v) => onChange({ ...values, [st.id]: v })} />
                  {st.ket && <small className="hint">{st.ket}</small>}
                </div>
              ) : st.jenis === 'teks' ? (
                <TeksField key={st.id} st={st} val={String(values[st.id] ?? st.default ?? '')} disabled={disabled} uploadFoto={uploadFoto}
                  onChange={(v) => onChange({ ...values, [st.id]: v })} />
              ) : (
                <Field key={st.id} st={st} val={values[st.id] ?? st.default} disabled={disabled}
                  onChange={(v) => onChange({ ...values, [st.id]: v })} />
              ))}
            </div>
          </details>
        );
      })}
    </div>
  );
}

/** Ringkasan pengaturan yang sedang dipakai (untuk non-host). */
export function SettingsSummary({ meta, values }: { meta: GameMeta; values: Record<string, any> }) {
  return (
    <>
      <ActiveRules meta={meta} values={values} open />
      <ul className="settings-sum">
        {meta.settings.filter((st) => st.grup === 'dasar' && settingVisible(st, values)).map((st) => (
          <li key={st.id}><span>{st.label}</span><b>{shown(st, values[st.id] ?? st.default)}</b></li>
        ))}
      </ul>
    </>
  );
}

/** Chip aturan yang berbeda dari bawaan (informasi/aturan/kejutan), supaya semua pemain tahu variasi yang dipakai. */
export function ActiveRules({ meta, values, open }: { meta: GameMeta; values: Record<string, any>; open?: boolean }) {
  const list = meta.settings.filter((st) => st.grup !== 'dasar' && settingVisible(st, values) && !same(values[st.id] ?? st.default, st.default));
  const preset = matchingPreset(meta, values);
  if (!list.length) return <p className="hint active-rules-none">Aturan standar{preset && preset !== 'Standar' ? ` (${preset})` : ''}.</p>;
  const icon = (g: string) => (g === 'informasi' ? '🌫️' : g === 'kejutan' ? '🎲' : '⚖️');
  return (
    <details className="active-rules" open={open}>
      <summary>Aturan aktif{preset ? `: ${preset}` : ''} ({list.length})</summary>
      <ul>
        {list.map((st) => (
          <li key={st.id}>
            <span className="rule-chip">{icon(st.grup)} {st.label}: <b>{shown(st, values[st.id])}</b></span>
            {st.ket && <small className="hint">{st.ket}</small>}
          </li>
        ))}
      </ul>
    </details>
  );
}

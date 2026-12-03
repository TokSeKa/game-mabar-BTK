/** Blok Wilayah (ala Blokus): pilih keping, putar/balik, ketuk papan untuk pratinjau, ketuk lagi untuk memasang. */
import { useMemo } from 'react';
import { seatColor } from '../hubApi';
import { NameChip, TurnNote, idxOf, useResetState, type RenderProps } from './common';

type Sel = [number, number];
const normal = (sel: Sel[]): Sel[] => {
  const r0 = Math.min(...sel.map((x) => x[0]));
  const c0 = Math.min(...sel.map((x) => x[1]));
  return sel.map(([r, c]) => [r - r0, c - c0] as Sel).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
};
const putar = (sel: Sel[]) => normal(sel.map(([r, c]) => [c, -r] as Sel));
const balik = (sel: Sel[]) => normal(sel.map(([r, c]) => [r, -c] as Sel));

function Mini({ sel, warna }: { sel: Sel[]; warna: string }) {
  const h = Math.max(...sel.map((x) => x[0])) + 1;
  const w = Math.max(...sel.map((x) => x[1])) + 1;
  const isi = new Set(sel.map(([r, c]) => `${r},${c}`));
  return (
    <span className="bw-mini" style={{ gridTemplateColumns: `repeat(${w}, 9px)`, gridTemplateRows: `repeat(${h}, 9px)` }}>
      {Array.from({ length: h * w }, (_, k) => <i key={k} style={{ background: isi.has(`${Math.floor(k / w)},${k % w}`) ? warna : 'transparent' }} />)}
    </span>
  );
}

export function RBlok({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const N: number = v.N;
  const bisa = canAct && !replay && me != null;
  const saya = me != null ? names[me] : null;
  const warnaSaya = me != null ? seatColor(me) : '#888';
  const [pilih, setPilih] = useResetState<string | null>(null, `${v.langkah}`);
  const [bentuk, setBentuk] = useResetState<Sel[] | null>(null, `${v.langkah}`);
  const [titik, setTitik] = useResetState<Sel | null>(null, `${v.langkah}`);
  const sisaSaya: string[] = saya ? v.sisa?.[saya] ?? [] : [];
  const pertama = sisaSaya.length === 21;
  const papan: (number | null)[][] = v.papan ?? [];
  const baru = new Set<string>((v.baru ?? []).map(([r, c]: Sel) => `${r},${c}`));

  const pratinjau = useMemo(() => {
    if (!bentuk || !titik || me == null) return null;
    const sel = bentuk.map(([r, c]) => [r + titik[0], c + titik[1]] as Sel);
    let ok = true;
    let sudut = false;
    for (const [r, c] of sel) {
      if (r < 0 || c < 0 || r >= N || c >= N || papan[r][c] != null) ok = false;
      for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (papan[r + dr]?.[c + dc] === me) ok = false;
      for (const [dr, dc] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) if (papan[r + dr]?.[c + dc] === me) sudut = true;
    }
    const awal = v.awal?.[me];
    if (pertama) ok = ok && sel.some(([r, c]) => r === awal?.[0] && c === awal?.[1]);
    else ok = ok && sudut;
    return { sel, ok, kunci: new Set(sel.map(([r, c]) => `${r},${c}`)) };
  }, [bentuk, titik, me, N, papan, pertama, v.awal]);

  const ketuk = (r: number, c: number) => {
    if (!bisa || !bentuk || !pilih) return;
    if (titik && titik[0] === r && titik[1] === c && pratinjau?.ok) act({ keping: pilih, sel: pratinjau.sel });
    else setTitik([r, c]);
  };

  return (
    <div className="game-grid bw">
      <div className="panel">
        <div className="row">
          {v.giliran ? <span className="hint">giliran <NameChip name={v.giliran} idx={idxOf(names, v.giliran)} /></span> : <b>Game selesai</b>}
          <span className="spacer" />
          {bisa && <button type="button" className="btn small" onClick={() => { if (window.confirm('Berhenti memasang sampai game selesai?')) act('selesai'); }}>🏳️ Selesai</button>}
        </div>
        <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>{pilih ? 'Ketuk papan untuk pratinjau, ketuk lagi untuk memasang.' : 'Pilih keping di bawah papan.'}</TurnNote>
        <div className="bw-wadah">
          <div className="bw-papan" style={{ gridTemplateColumns: `repeat(${N}, var(--bw-c))`, ['--bw-n' as any]: N }}>
            {Array.from({ length: N * N }, (_, k) => {
              const r = Math.floor(k / N);
              const c = k % N;
              const isi = papan[r]?.[c];
              const kunci = `${r},${c}`;
              const pv = pratinjau?.kunci.has(kunci);
              const awal = (v.awal ?? []).some((a: Sel) => a[0] === r && a[1] === c);
              return (
                <button key={k} type="button" className={`bw-sel ${baru.has(kunci) ? 'baru' : ''} ${awal && isi == null ? 'awal' : ''} ${pv ? (pratinjau!.ok ? 'pv-ok' : 'pv-no') : ''}`}
                  style={isi != null ? { background: seatColor(isi) } : pv ? { background: pratinjau!.ok ? warnaSaya : undefined } : undefined}
                  onClick={() => ketuk(r, c)} />
              );
            })}
          </div>
        </div>
        {bisa && (
          <div className="bw-baki">
            <div className="row">
              <button type="button" className="btn small" disabled={!bentuk} onClick={() => bentuk && setBentuk(putar(bentuk))}>↻ Putar</button>
              <button type="button" className="btn small" disabled={!bentuk} onClick={() => bentuk && setBentuk(balik(bentuk))}>⇋ Balik</button>
              {pratinjau && <span className="hint">{pratinjau.ok ? 'Ketuk kotak yang sama lagi untuk memasang.' : 'Posisi tidak sah.'}</span>}
            </div>
            <div className="bw-daftar">
              {sisaSaya.map((k) => (
                <button key={k} type="button" className={`bw-keping ${pilih === k ? 'sel' : ''}`}
                  onClick={() => { setPilih(k); setBentuk(normal(v.keping[k])); }}>
                  <Mini sel={pilih === k && bentuk ? bentuk : normal(v.keping[k])} warna={warnaSaya} />
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Kotak terpasang</h3>
          {names.map((n, i) => (
            <div key={n} className="row">
              <span className="bw-warna" style={{ background: seatColor(i) }} /><NameChip name={n} idx={i} />
              <b>{v.skor?.[n] ?? 0}</b><span className="hint">{(v.sisa?.[n] ?? []).length} keping lagi{v.berhenti?.[n] ? ' · berhenti' : ''}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

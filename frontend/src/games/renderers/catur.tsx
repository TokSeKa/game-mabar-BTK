/** Catur: papan 8×8, klik bidak lalu kotak tujuan; promosi, skak, jam catur, tawaran remis, Catur960, riwayat langkah. */
import { useEffect, useState } from 'react';
import { seatColor } from '../hubApi';
import { TurnNote, useResetState, type RenderProps } from './common';

const GLIF: Record<string, string> = { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' };
const NAMA_PROMOSI: [string, string][] = [['q', 'Ratu'], ['r', 'Benteng'], ['b', 'Gajah'], ['n', 'Kuda']];
const kotak = (i: number) => 'abcdefgh'[i % 8] + String(Math.floor(i / 8) + 1);
const CARA: Record<string, string> = { skakmat: 'skakmat', pat: 'remis (pat)', materi: 'remis (materi tidak cukup)', '50langkah': 'remis (50 langkah)', ulang: 'remis (posisi berulang 3×)', batas: 'remis (batas langkah)', menyerah: 'menyerah', sepakat: 'remis (sepakat)', waktu: 'waktu lawan habis', waktu_remis: 'remis (waktu habis, lawan tidak bisa skakmat)' };

function mmss(d: number): string {
  const x = Math.max(0, Math.ceil(d));
  return `${Math.floor(x / 60)}:${String(x % 60).padStart(2, '0')}`;
}

/** Sisa jam tiap kursi; jam yang sedang jalan dihitung mundur di layar (server tetap yang menentukan). */
function useJam(v: any, replay: boolean): number[] | null {
  const [, setDetak] = useState(0);
  const [mulai] = useResetState<number>(Date.now(), v.kunci_giliran);
  const jalan = !!v.jam && !v.selesai && !replay && v.giliran != null;
  useEffect(() => {
    if (!jalan) return;
    const id = window.setInterval(() => setDetak((x) => x + 1), 500);
    return () => window.clearInterval(id);
  }, [jalan, v.kunci_giliran]);
  if (!v.jam) return null;
  return v.jam.map((x: number, i: number) => (jalan && i === v.giliran ? Math.max(0, x - (Date.now() - mulai) / 1000) : x));
}

export function RCatur({ view: v, names, me, canAct, acted, act, draft, replay, settings }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  const jam = useJam(v, replay);
  const [pilih, setPilih] = useResetState<string | null>(null, v.kunci_giliran);
  const [promosi, setPromosi] = useResetState<string | null>(null, v.kunci_giliran);
  const [yakin, setYakin] = useState(false);
  const warnaSaya = me == null ? 'w' : (v.putih === me ? 'w' : 'b');
  const balik = warnaSaya === 'b';
  const sah: string[] = v.sah ?? [];
  const papan: string = v.papan;
  const tujuan = pilih ? sah.filter((m) => m.startsWith(pilih)).map((m) => m.slice(2, 4)) : [];
  const rajaSkak = v.skak ? papan.indexOf(v.jalan === 'w' ? 'K' : 'k') : -1;
  const urut = Array.from({ length: 64 }, (_, k) => {
    const r = balik ? Math.floor(k / 8) : 7 - Math.floor(k / 8);
    const f = balik ? 7 - (k % 8) : k % 8;
    return r * 8 + f;
  });
  const klik = (i: number) => {
    if (!bisa) return;
    const k = kotak(i);
    const c = papan[i];
    const milikku = c !== '.' && (c === c.toUpperCase()) === (warnaSaya === 'w');
    if (pilih && tujuan.includes(k)) {
      const cocok = sah.filter((m) => m.startsWith(pilih + k));
      if (cocok.length > 1) { setPromosi(pilih + k); draft?.({ langkah: pilih + k + 'q' }); return; }
      act({ langkah: cocok[0] });
      setPilih(null);
      return;
    }
    setPilih(milikku && sah.some((m) => m.startsWith(k)) ? (pilih === k ? null : k) : null);
  };
  const pasangan: [number, string, string | undefined][] = [];
  for (let i = 0; i < v.riwayat.length; i += 2) pasangan.push([i / 2 + 1, v.riwayat[i], v.riwayat[i + 1]]);
  const h = v.hasil;
  const pemainWarna = (w: 'w' | 'b') => (w === 'w' ? v.putih : 1 - v.putih);
  const jamChip = (w: 'w' | 'b') => {
    if (!jam) return null;
    const q = pemainWarna(w);
    const aktif = !h && v.giliran === q;
    return <span className={`ct-jam ${aktif ? 'aktif' : ''} ${jam[q] < 30 ? 'kritis' : ''}`} aria-label={`jam ${names[q]}`}>⏱ {mmss(jam[q])}</span>;
  };
  const tawaranLawan = bisa && !h && v.tawaran != null && v.tawaran !== me;
  const bisaTawar = bisa && !h && v.tawaran == null && (v.tawar_sisa?.[me!] ?? 0) > 0;
  return (
    <div className="game-grid ct">
      <div className="panel ct-main">
        <div className="row ct-pemain"><span className={`ct-chip ${balik ? 'putih' : 'hitam'}`}>♚</span><b style={{ color: seatColor(pemainWarna(balik ? 'w' : 'b')) }}>{names[pemainWarna(balik ? 'w' : 'b')]}</b>
          {!h && v.jalan === (balik ? 'w' : 'b') && <span className="tag-mini">giliran</span>}{v.c960 && <span className="tag-mini">Catur960 #{v.nomor960}</span>}<span className="spacer" />{jamChip(balik ? 'w' : 'b')}</div>
        <div className="ct-papan" role="grid" aria-label="papan catur">
          {urut.map((i) => {
            const c = papan[i];
            const k = kotak(i);
            const terang = (Math.floor(i / 8) + (i % 8)) % 2 === 1;
            const akhir = v.terakhir && (v.terakhir.slice(0, 2) === k || v.terakhir.slice(2, 4) === k);
            return (
              <button key={i} type="button" className={`ct-kotak ${terang ? 'terang' : 'gelap'} ${akhir ? 'akhir' : ''} ${pilih === k ? 'pilih' : ''} ${tujuan.includes(k) ? (c !== '.' ? 'makan' : 'tuju') : ''} ${i === rajaSkak ? 'skak' : ''}`}
                onClick={() => klik(i)} aria-label={`${k}${c !== '.' ? ` ${c}` : ''}`} disabled={!bisa}>
                {c !== '.' && <span className={`ct-bidak ${c === c.toUpperCase() ? 'putih' : 'hitam'}`}>{GLIF[c.toLowerCase()]}</span>}
                {(balik ? i % 8 === 7 : i % 8 === 0) && <small className="ct-ang">{Math.floor(i / 8) + 1}</small>}
                {(balik ? Math.floor(i / 8) === 7 : Math.floor(i / 8) === 0) && <small className="ct-huruf">{'abcdefgh'[i % 8]}</small>}
              </button>
            );
          })}
        </div>
        <div className="row ct-pemain"><span className={`ct-chip ${balik ? 'hitam' : 'putih'}`}>♚</span><b style={{ color: seatColor(pemainWarna(balik ? 'b' : 'w')) }}>{names[pemainWarna(balik ? 'b' : 'w')]}</b>
          {!h && v.jalan === (balik ? 'b' : 'w') && <span className="tag-mini">giliran</span>}{v.skak && !h && <span className="tag-mini ct-skak">SKAK!</span>}<span className="spacer" />{jamChip(balik ? 'b' : 'w')}</div>
        {!h && v.tawaran != null && !tawaranLawan && <div className="hint ct-tawaran">🤝 {names[v.tawaran]} menawarkan remis.</div>}
        {tawaranLawan && (
          <div className="ct-tawaran row" role="alert">
            <span>🤝 <b>{names[v.tawaran]}</b> menawarkan remis.</span>
            <button type="button" className="btn good small" onClick={() => act({ remis: 'terima' })}>Terima</button>
            <button type="button" className="btn small" onClick={() => act({ remis: 'tolak' })}>Tolak</button>
            <span className="hint">atau langsung melangkah</span>
          </div>
        )}
        {promosi && (
          <div className="ct-promosi" role="dialog" aria-label="pilih promosi">
            <b>Promosi jadi:</b>
            {NAMA_PROMOSI.map(([x, n]) => <button key={x} type="button" className="btn" onClick={() => { act({ langkah: promosi + x }); setPromosi(null); setPilih(null); }}><span className={`ct-bidak ${warnaSaya === 'w' ? 'putih' : 'hitam'}`}>{GLIF[x]}</span> {n}</button>)}
            <button type="button" className="btn small" onClick={() => { setPromosi(null); draft?.(null); }}>Batal</button>
          </div>
        )}
        {me != null && !h && <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Ketuk bidakmu, lalu kotak tujuan yang ditandai.</TurnNote>}
        {h && <div className="ct-hasil">{h.pemenang != null ? `🏆 ${names[h.pemenang]} menang (${CARA[h.jenis]})` : `🤝 ${CARA[h.jenis]}`}</div>}
        {bisa && !h && (yakin
          ? <div className="row"><span>Yakin menyerah?</span><button type="button" className="btn bad small" onClick={() => act({ menyerah: true })}>Ya, menyerah</button><button type="button" className="btn small" onClick={() => setYakin(false)}>Tidak</button></div>
          : <div className="row ct-tombol">
              <button type="button" className="btn small ct-serah" onClick={() => setYakin(true)}>🏳️ Menyerah</button>
              {bisaTawar && <button type="button" className="btn small" onClick={() => act({ remis: 'tawar' })} title={`sisa ${v.tawar_sisa[me!]} tawaran`}>🤝 Tawarkan remis</button>}
            </div>)}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Langkah ({v.riwayat.length})</h3>
          <div className="ct-riwayat">
            {pasangan.length === 0 ? <span className="hint">Belum ada langkah.</span> : pasangan.map(([n, a, b]) => (
              <div key={n} className="ct-baris-langkah"><span className="hint">{n}.</span><span>{a}</span><span>{b ?? ''}</span></div>
            ))}
          </div>
        </div>
        <div className="panel"><h3>Materi</h3><div>{v.materi === 0 ? 'Seimbang' : `${v.materi > 0 ? 'Putih' : 'Hitam'} unggul +${Math.abs(v.materi)}`}</div>
          {v.jam && settings?.jam && <div className="hint">Jam catur {String(settings.jam).replace('+', ' menit + ')}{v.tambah ? ' detik per langkah' : ''}</div>}
          {v.c960 && <div className="hint">Rokade Catur960: ketuk raja, lalu bentengmu sendiri.</div>}</div>
      </div>
    </div>
  );
}

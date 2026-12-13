/** Balok Runtuh: simulasi papan di browser (balok_mesin.ts), laporan tiap balok mendarat ke server, papan mini lawan,
 * antrean sampah, mode sasaran, kontrol keyboard + tombol layar. */
import { useCallback, useEffect, useRef, useState } from 'react';
import { seatColor } from '../hubApi';
import {
  ATAS, BARIS, LEBAR, TINGGI, geser, jatuhkan, jedaGravitasi, kantong7, kunci, muat, muncul, papanKosong, putar, sel,
  selBentuk, tambahSampah, teksPapan, type Balok, type Jenis, type Papan,
} from './balok_mesin';
import type { RenderProps } from './common';

// palet sendiri (bukan warna khas merek balok jatuh)
const WARNA: Record<string, string> = {
  I: '#e76f51', J: '#2a9d8f', L: '#8ab17d', O: '#f4a261', S: '#9b5de5', T: '#e9c46a', Z: '#577590', G: '#6b7083',
};
const SERANG = [0, 0, 1, 2, 4];
const serangan = (hapus: number, combo: number) => (SERANG[hapus] ?? 0) + (hapus > 0 && combo >= 2 ? 1 : 0);
const MODE: [string, string][] = [['acak', '🎲 Acak'], ['penyerang', '🎯 Penyerangku'], ['terlemah', '🪫 Terlemah']];
const LAPOR_MAKS = 12;

interface Mesin {
  papan: Papan; aktif: Balok | null; simpan: Jenis | null; bolehSimpan: boolean; berikut: Jenis[]; ambil: () => Jenis;
  mulai: number; gravitasi: number; kunciSejak: number | null; reset: number; combo: number; konsumsi: number;
  baris: number; habis: boolean; turunPelan: boolean;
}

function gambar(cv: HTMLCanvasElement | null, papan: string, sisi: number, aktif?: Balok | null, bayang?: Balok | null) {
  if (!cv) return;
  const dpr = window.devicePixelRatio || 1;
  const w = LEBAR * sisi;
  const h = TINGGI * sisi;
  if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cv.style.width = `${w}px`; cv.style.height = `${h}px`; }
  const g = cv.getContext('2d');
  if (!g) return;
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.fillStyle = '#141024';
  g.fillRect(0, 0, w, h);
  if (sisi >= 10) {
    g.strokeStyle = 'rgba(255,255,255,.05)';
    g.lineWidth = 1;
    for (let x = 1; x < LEBAR; x++) { g.beginPath(); g.moveTo(x * sisi + 0.5, 0); g.lineTo(x * sisi + 0.5, h); g.stroke(); }
    for (let y = 1; y < TINGGI; y++) { g.beginPath(); g.moveTo(0, y * sisi + 0.5); g.lineTo(w, y * sisi + 0.5); g.stroke(); }
  }
  const kotak = (x: number, y: number, c: string, isi = true) => {
    if (y < 0) return;
    if (isi) {
      g.fillStyle = WARNA[c] ?? '#888';
      g.fillRect(x * sisi + 1, y * sisi + 1, sisi - 2, sisi - 2);
      if (sisi >= 10) { g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(x * sisi + 1, y * sisi + 1, sisi - 2, Math.max(2, sisi / 6)); }
    } else {
      g.strokeStyle = WARNA[c] ?? '#888';
      g.lineWidth = 2;
      g.strokeRect(x * sisi + 2, y * sisi + 2, sisi - 4, sisi - 4);
    }
  };
  for (let i = 0; i < papan.length; i++) if (papan[i] !== '.') kotak(i % LEBAR, Math.floor(i / LEBAR), papan[i]);
  if (bayang) for (const [x, y] of sel(bayang)) kotak(x, y - ATAS, bayang.jenis, false);
  if (aktif) for (const [x, y] of sel(aktif)) kotak(x, y - ATAS, aktif.jenis);
}

function Mini({ jenis }: { jenis: Jenis | null }) {
  if (!jenis) return <div className="br-mini-balok" />;
  const s = selBentuk(jenis, 0);
  return (
    <div className="br-mini-balok">
      <svg viewBox="-0.2 -0.2 4.4 2.4" aria-label={`balok ${jenis}`}>
        {s.map(([x, y], i) => <rect key={i} x={x + (jenis === 'O' ? 1 : jenis === 'I' ? 0 : 0.5)} y={y - (jenis === 'I' ? 1 : 0) + (jenis === 'I' ? 0.5 : 0)} width={0.92} height={0.92} rx={0.12} fill={WARNA[jenis]} />)}
      </svg>
    </div>
  );
}

function PapanLawan({ papan, nama, idx, hidup, menunggu, sasaran, peringkat }: { papan: string; nama: string; idx: number; hidup: boolean; menunggu: number; sasaran: boolean; peringkat: number | null }) {
  const cv = useRef<HTMLCanvasElement>(null);
  useEffect(() => { gambar(cv.current, papan, 6); }, [papan]);
  return (
    <div className={`br-lawan ${hidup ? '' : 'kalah'} ${sasaran ? 'sasaran' : ''}`}>
      <canvas ref={cv} data-papan={papan} aria-label={`papan ${nama}`} />
      <div className="br-lawan-nama" style={{ color: seatColor(idx) }}>{sasaran ? '🎯 ' : ''}{nama}</div>
      {menunggu > 0 && hidup && <div className="br-lawan-sampah">+{menunggu}</div>}
      {!hidup && <div className="br-lawan-kalah">#{peringkat}</div>}
    </div>
  );
}

export function RBalok({ view: v, names, me, act, replay }: RenderProps) {
  const main = me != null && !replay && v.hidup[me] && !v.selesai;
  const cv = useRef<HTMLCanvasElement>(null);
  const kotakRef = useRef<HTMLDivElement>(null);
  const [sisi, setSisi] = useState(24);
  const [hitung, setHitung] = useState<number | null>(null);
  const [, setDetak] = useState(0);
  const m = useRef<Mesin | null>(null);
  const antreLapor = useRef<Record<string, unknown>[]>([]);
  const kalahTertunda = useRef(false);
  const modeTertunda = useRef<string | null>(null);
  const menunggu = useRef(-1);
  const vRef = useRef(v);
  vRef.current = v;
  const actRef = useRef(act);       // act baru tiap render (memegang versi terbaru); fungsi mesin memakai ref ini
  actRef.current = act;
  const [papanTeks, setPapanTeks] = useState('.'.repeat(200));

  // ukuran sel mengikuti lebar layar
  useEffect(() => {
    const el = kotakRef.current;
    if (!el) return undefined;
    const ro = new ResizeObserver(() => {
      const w = el.getBoundingClientRect().width - (me != null ? 2 * 56 + 16 : 0);
      const tinggiMaks = Math.max(300, window.innerHeight - 260);
      setSisi(Math.max(14, Math.min(30, Math.floor(Math.min(w / LEBAR, tinggiMaks / TINGGI)))));
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, [me]);

  const kirim = useCallback(() => {
    const vv = vRef.current;
    if ((vv.aksi_saya ?? 0) <= menunggu.current) return;
    if (!antreLapor.current.length && !kalahTertunda.current && !modeTertunda.current) return;
    menunggu.current = vv.aksi_saya ?? 0;
    if (!antreLapor.current.length && modeTertunda.current && !kalahTertunda.current) {
      const k = modeTertunda.current;
      modeTertunda.current = null;
      actRef.current({ sasaran: k });
    } else if (antreLapor.current.length) {
      const batch = antreLapor.current.splice(0, LAPOR_MAKS);
      const a: Record<string, unknown> = { kunci: batch };
      if (kalahTertunda.current && !antreLapor.current.length) { a.kalah_setelah = true; kalahTertunda.current = false; }
      actRef.current(a);
    } else {
      kalahTertunda.current = false;
      actRef.current({ kalah: true });
    }
  }, []);
  useEffect(kirim, [v.aksi_saya, kirim]);

  const sampahMenunggu = (mm: Mesin): number[] => {
    const a = vRef.current.antre;
    if (!a) return [];
    if (a.mulai > mm.konsumsi) mm.konsumsi = a.mulai;
    return a.lubang.slice(mm.konsumsi - a.mulai);
  };

  const balokBaru = (mm: Mesin) => {
    const j = mm.berikut.shift()!;
    mm.berikut.push(mm.ambil());
    mm.aktif = muncul(j);
    mm.bolehSimpan = true;
    mm.kunciSejak = null;
    mm.reset = 0;
    if (!muat(mm.papan, mm.aktif)) selesaikan(mm);
  };

  const selesaikan = (mm: Mesin) => {
    mm.habis = true;
    mm.aktif = null;
    kalahTertunda.current = true;
    kirim();
  };

  const kunciAktif = (mm: Mesin) => {
    if (!mm.aktif) return;
    const h = kunci(mm.papan, mm.aktif);
    let papan = h.papan;
    let terima = 0;
    const dari = mm.konsumsi;
    let habis = h.habis;
    if (h.hapus > 0) {
      mm.combo += 1;
      mm.baris += h.hapus;
      const tahan = Math.min(serangan(h.hapus, mm.combo), sampahMenunggu(mm).length);
      mm.konsumsi += tahan;                         // sama dengan perhitungan server
    } else {
      mm.combo = 0;
      const rows = sampahMenunggu(mm).slice(0, 12);
      if (rows.length) {
        const s = tambahSampah(papan, rows);
        papan = s.papan;
        habis = habis || s.habis;
        terima = rows.length;
        mm.konsumsi += rows.length;
      }
    }
    mm.papan = papan;
    antreLapor.current.push({ papan: teksPapan(papan), hapus: h.hapus, terima, dari });
    setPapanTeks(teksPapan(papan));
    if (habis) { selesaikan(mm); return; }
    kirim();
    balokBaru(mm);
  };

  // mulai mesin (hitung mundur 3-2-1)
  useEffect(() => {
    if (!main || m.current) return undefined;
    const ambil = kantong7(v.benih);
    m.current = {
      papan: papanKosong(), aktif: null, simpan: null, bolehSimpan: true, berikut: [ambil(), ambil(), ambil(), ambil(), ambil()], ambil,
      mulai: 0, gravitasi: 0, kunciSejak: null, reset: 0, combo: 0, konsumsi: v.antre?.mulai ?? 0, baris: 0, habis: false, turunPelan: false,
    };
    setHitung(3);
    let k = 3;
    const id = window.setInterval(() => {
      k -= 1;
      if (k > 0) { setHitung(k); return; }
      window.clearInterval(id);
      setHitung(null);
      const mm = m.current!;
      mm.mulai = performance.now();
      mm.gravitasi = mm.mulai;
      balokBaru(mm);
    }, 700);
    return () => window.clearInterval(id);
  }, [main]); // eslint-disable-line react-hooks/exhaustive-deps

  // putaran animasi: gravitasi + jeda kunci
  useEffect(() => {
    if (!main) return undefined;
    let id = 0;
    const loop = (t: number) => {
      const mm = m.current;
      if (mm && mm.aktif && !mm.habis) {
        const jeda = jedaGravitasi(vRef.current.kecepatan ?? 0.8, (t - mm.mulai) / 1000) * 1000;
        const langkah = mm.turunPelan ? Math.min(40, jeda / 2) : jeda;
        while (mm.aktif && t - mm.gravitasi >= langkah) {
          mm.gravitasi += langkah;
          const d = geser(mm.papan, mm.aktif, 0, 1);
          if (d) { mm.aktif = d; mm.kunciSejak = null; } else break;
        }
        if (mm.aktif && !geser(mm.papan, mm.aktif, 0, 1)) {
          if (mm.kunciSejak == null) mm.kunciSejak = t;
          if (t - mm.kunciSejak >= 500) kunciAktif(mm);
          mm.gravitasi = Math.max(mm.gravitasi, t - langkah);
        }
        gambar(cv.current, teksPapan(mm.papan), sisi, mm.aktif, mm.aktif ? jatuhkan(mm.papan, mm.aktif) : null);
      }
      id = requestAnimationFrame(loop);
    };
    id = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(id);
  }, [main, sisi]); // eslint-disable-line react-hooks/exhaustive-deps

  // papan saat tidak main (kalah, menonton, replay)
  useEffect(() => {
    if (main) return;
    const p = me != null ? (m.current && !replay ? teksPapan(m.current.papan) : v.papan[me]) : null;
    if (p) gambar(cv.current, p, sisi);
  }, [main, v.papan, me, sisi, replay]);

  const perintah = useCallback((c: string) => {
    const mm = m.current;
    if (!mm || !mm.aktif || mm.habis) return;
    const ubah = (b: Balok | null) => {
      if (!b) return false;
      mm.aktif = b;
      if (mm.kunciSejak != null && mm.reset < 15) { mm.kunciSejak = performance.now(); mm.reset += 1; }
      return true;
    };
    if (c === 'kiri') ubah(geser(mm.papan, mm.aktif, -1, 0));
    else if (c === 'kanan') ubah(geser(mm.papan, mm.aktif, 1, 0));
    else if (c === 'putar') ubah(putar(mm.papan, mm.aktif, 1));
    else if (c === 'balik') ubah(putar(mm.papan, mm.aktif, -1));
    else if (c === 'turun') { const d = geser(mm.papan, mm.aktif, 0, 1); if (d) { mm.aktif = d; mm.gravitasi = performance.now(); } }
    else if (c === 'jatuh') { mm.aktif = jatuhkan(mm.papan, mm.aktif); kunciAktif(mm); }
    else if (c === 'simpan' && mm.bolehSimpan) {
      const lama = mm.simpan;
      mm.simpan = mm.aktif.jenis;
      if (lama) { mm.aktif = muncul(lama); if (!muat(mm.papan, mm.aktif)) selesaikan(mm); } else balokBaru(mm);
      mm.bolehSimpan = false;
      setDetak((x) => x + 1);
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // keyboard (dengan ulang otomatis untuk geser & turun)
  useEffect(() => {
    if (!main) return undefined;
    const ulang: Record<string, number> = {};
    const peta: Record<string, string> = {
      ArrowLeft: 'kiri', ArrowRight: 'kanan', ArrowDown: 'turun', ArrowUp: 'putar', x: 'putar', X: 'putar', z: 'balik', Z: 'balik',
      ' ': 'jatuh', c: 'simpan', C: 'simpan', Shift: 'simpan',
    };
    const turun = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
      const c = peta[e.key];
      if (!c) return;
      e.preventDefault();
      if (e.repeat) return;
      if (c === 'turun' && m.current) m.current.turunPelan = true;
      perintah(c);
      if (c === 'kiri' || c === 'kanan') {
        window.clearTimeout(ulang[c]);
        ulang[c] = window.setTimeout(function rep() { perintah(c); ulang[c] = window.setTimeout(rep, 40); }, 160);
      }
    };
    const naik = (e: KeyboardEvent) => {
      const c = peta[e.key];
      if (c === 'turun' && m.current) m.current.turunPelan = false;
      if (c) window.clearTimeout(ulang[c]);
    };
    window.addEventListener('keydown', turun);
    window.addEventListener('keyup', naik);
    return () => { window.removeEventListener('keydown', turun); window.removeEventListener('keyup', naik); Object.values(ulang).forEach((x) => window.clearTimeout(x)); };
  }, [main, perintah]);

  // tombol layar (tahan untuk mengulang geser/turun)
  const tahan = useRef<number | undefined>(undefined);
  const tekan = (c: string) => (e: React.PointerEvent) => {
    e.preventDefault();
    perintah(c);
    if (c === 'turun' && m.current) m.current.turunPelan = true;
    if (c === 'kiri' || c === 'kanan') tahan.current = window.setTimeout(function rep() { perintah(c); tahan.current = window.setTimeout(rep, 50); }, 170);
  };
  const lepas = () => { window.clearTimeout(tahan.current); if (m.current) m.current.turunPelan = false; };

  // pengait uji E2E (hanya kalau localStorage 'uji-balok' = 1): atur papan & paksa jenis balok aktif
  useEffect(() => {
    if (!main) return undefined;
    let uji = false;
    try { uji = window.localStorage.getItem('uji-balok') === '1'; } catch { /* abaikan */ }
    if (!uji) return undefined;
    (window as any).__balok = {
      papan: (baris: string[]) => { if (m.current) m.current.papan = [...Array.from({ length: BARIS - baris.length }, () => '.'.repeat(LEBAR)), ...baris]; },
      paksa: (j: Jenis) => { if (m.current) m.current.aktif = muncul(j); },
    };
    return () => { delete (window as any).__balok; };
  }, [main]);

  const mm = m.current;
  const lawan = names.map((n, i) => i).filter((i) => i !== me);
  const menungguSaya = me != null && v.antre ? Math.max(0, v.antre.lubang.length - Math.max(0, (mm?.konsumsi ?? 0) - v.antre.mulai)) : 0;
  const juara = v.selesai ? v.peringkat.findIndex((x: number | null) => x === 1) : -1;
  return (
    <div className="game-grid br">
      <div className="panel br-main">
        <div className="row"><b>🧱 Balok Runtuh</b>
          {me != null && <span className="hint">Baris {mm?.baris ?? v.baris[me]} · kirim {v.kirim[me]}</span>}
          {!v.solo && <span className="hint">· bertahan {v.hidup.filter(Boolean).length}/{names.length}</span>}
        </div>
        <div className="br-arena" ref={kotakRef}>
          {me != null && (
            <div className="br-kiri">
              <small>Simpan</small><Mini jenis={mm?.simpan ?? null} />
              <div className="br-meter" aria-label="sampah menunggu"><div style={{ height: `${Math.min(100, menungguSaya * 5)}%` }} /></div>
              {menungguSaya > 0 && <small className="br-sampah-angka">+{menungguSaya}</small>}
            </div>
          )}
          <div className="br-papan">
            {me != null ? <canvas ref={cv} data-papan={main ? papanTeks : v.papan[me]} aria-label="papanmu" /> : <div className="hint">Kamu menonton.</div>}
            {hitung != null && <div className="br-hitung">{hitung}</div>}
            {me != null && !v.hidup[me] && <div className="br-tamat">Kalah · peringkat #{v.peringkat[me] ?? '?'}</div>}
            {v.selesai && juara >= 0 && <div className="br-tamat menang">🏆 {names[juara]}</div>}
          </div>
          {me != null && (
            <div className="br-kanan">
              <small>Berikut</small>
              {(mm?.berikut ?? []).slice(0, 3).map((j, i) => <Mini key={i} jenis={j} />)}
            </div>
          )}
        </div>
        {main && (
          <>
            <div className="br-tombol" onPointerUp={lepas} onPointerLeave={lepas} onPointerCancel={lepas}>
              <button type="button" className="btn" onPointerDown={tekan('kiri')} aria-label="geser kiri">←</button>
              <button type="button" className="btn" onPointerDown={tekan('kanan')} aria-label="geser kanan">→</button>
              <button type="button" className="btn" onPointerDown={tekan('putar')} aria-label="putar">↻</button>
              <button type="button" className="btn" onPointerDown={tekan('turun')} aria-label="turun pelan">↓</button>
              <button type="button" className="btn primary" onPointerDown={tekan('jatuh')} aria-label="jatuh cepat">⤓</button>
              <button type="button" className="btn" onPointerDown={tekan('simpan')} aria-label="simpan">Simpan</button>
            </div>
            {!v.solo && (
              <div className="row br-mode">
                <span className="hint">Sasaran:</span>
                {MODE.map(([k, t]) => (
                  <button key={k} type="button" className={`btn small ${v.mode[me!] === k ? 'primary' : ''}`} onClick={() => { modeTertunda.current = k; kirim(); }}>{t}</button>
                ))}
              </div>
            )}
            <div className="hint br-kontrol">Keyboard: ← → geser · ↓ turun · ↑/X putar · Z putar balik · Spasi jatuh · C/Shift simpan</div>
          </>
        )}
      </div>
      {lawan.length > 0 && (
        <div className="panel br-lawan-panel">
          <h3>{me == null ? 'Pemain' : 'Lawan'}</h3>
          <div className="br-lawan-grid">
            {lawan.map((i) => (
              <PapanLawan key={i} papan={v.papan[i]} nama={names[i]} idx={i} hidup={v.hidup[i]} menunggu={v.menunggu[i]}
                sasaran={me != null && v.sasaran_akhir[me] === i} peringkat={v.peringkat[i]} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

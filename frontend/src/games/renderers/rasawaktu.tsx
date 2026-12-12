/** Rasa Waktu: tebak durasi tanpa jam. Tekan MULAI, hitung dalam hati, tekan lagi. Durasi diukur di browser
 * (performance.now) dan hanya angkanya yang dikirim ke server. Selama menghitung TIDAK ADA yang bergerak berkala
 * di layar pemain (supaya tidak bisa dipakai sebagai jam). */
import { useCallback, useEffect, useRef, useState } from 'react';
import { beep, unlockAudio } from '../alerts';
import { seatColor } from '../hubApi';
import { NameChip, ScoreBoard, TurnNote, idxOf, scoreRows, touchScreen, useResetState, type RenderProps } from './common';

const dtk = (ms?: number | null, d = 2) =>
  ms == null ? '–' : (ms / 1000).toLocaleString('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d });
const TIM_WARNA = ['#e5484d', '#3e8ed0', '#30a46c', '#e0b400'];
const FORMAT: Record<string, string> = { semua: 'Semua lawan semua', duel: '1 lawan 1', tim: 'Tim lawan tim', turnamen: 'Turnamen' };
const ASAL: Record<string, string> = { tetap: 'Target tetap', acak: 'Target acak', pemain: 'Target dari pemain', tiru: 'Tiru waktu' };
const AKTIF = ['tebak', 'tiru', 'rekam'];

export function RRasaWaktu({ view: v, names, me, canAct, act, replay, jeda }: RenderProps) {
  const tugas: string = me == null || replay ? 'nonton' : v.tugas ?? 'nonton';
  const kunci = `${v.ronde_id}:${v.fase}`;
  const t0 = useRef<number | null>(null);
  const [jalan, setJalan] = useResetState(false, kunci);
  const [tertunda, setTertunda] = useResetState<{ k: 'stop' | 'rekam'; ms: number } | null>(null, kunci);
  const [terkirim, setTerkirim] = useResetState(false, kunci);
  const [pesan, setPesan] = useResetState<string | null>(null, kunci);
  const [lampu, setLampu] = useResetState<'belum' | 'siap' | 'nyala' | 'selesai'>('belum', `${v.ronde_id}:${v.fase}:${v.ref_ms ?? ''}`);
  const aktif = AKTIF.includes(tugas) && !replay && !jeda;
  const bolehTekan = aktif && !terkirim && (tugas !== 'tiru' || lampu === 'selesai');

  const tekan = useCallback(() => {
    if (!bolehTekan) return;
    if (!jalan) {
      if (!canAct) return;
      t0.current = performance.now();
      setJalan(true);
      setPesan(null);
      act({ mulai: true });
      return;
    }
    const ms = Math.round(performance.now() - (t0.current ?? performance.now()));
    if (tugas === 'rekam') {
      const lo = v.min_detik * 1000;
      const hi = v.maks_detik * 1000;
      if (ms < lo || ms > hi) {
        setJalan(false);
        setPesan(ms < lo ? `Terlalu pendek, ulangi (minimal ${v.min_detik} detik).` : `Terlalu panjang, ulangi (maksimal ${v.maks_detik} detik).`);
        return;
      }
    }
    setTerkirim(true);
    setTertunda({ k: tugas === 'rekam' ? 'rekam' : 'stop', ms });
  }, [bolehTekan, jalan, canAct, act, tugas, v.min_detik, v.maks_detik, setJalan, setPesan, setTerkirim, setTertunda]);

  // kirim hasil setelah server mencatat "mulai" (nomor langkah baru), supaya tidak ditolak sebagai klik telat.
  useEffect(() => {
    if (!tertunda || !canAct) return;
    if (v.status_saya === 'jalan') {
      act({ [tertunda.k]: tertunda.ms });
      setTertunda(null);
      return;
    }
    const t = window.setTimeout(() => {           // "mulai" tidak sampai: kirim saja (server menerimanya)
      act({ [tertunda.k]: tertunda.ms });
      setTertunda(null);
    }, 2500);
    return () => window.clearTimeout(t);
  }, [tertunda, canAct, v.status_saya, act, setTertunda]);

  // rekaman ditolak server (jarang): status masih "jalan" lama setelah dikirim → boleh ulang
  useEffect(() => {
    if (!terkirim || tertunda || v.status_saya !== 'jalan') return;
    const t = window.setTimeout(() => { setTerkirim(false); setJalan(false); setPesan('Belum tercatat server, ulangi.'); }, 3000);
    return () => window.clearTimeout(t);
  }, [terkirim, tertunda, v.status_saya, setTerkirim, setJalan, setPesan]);

  // Spasi / Enter (bukan saat mengetik), klik kiri hanya di tombol besar
  useEffect(() => {
    if (!aktif) return;
    const h = (e: KeyboardEvent) => {
      if (e.code !== 'Space' && e.key !== 'Enter') return;
      const el = e.target as HTMLElement | null;
      if (el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT' || el.isContentEditable)) return;
      e.preventDefault();
      if (e.repeat) return;
      (document.activeElement as HTMLElement | null)?.blur?.();
      tekan();
    };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  }, [aktif, tekan]);

  const kunciLampu = `${kunci}:${v.ref_ms ?? ''}`;
  const lampuSkrg = useRef(kunciLampu);
  lampuSkrg.current = kunciLampu;
  const putarLampu = () => {
    if (lampu !== 'belum' || !v.ref_ms) return;
    const k = kunciLampu;
    const ms = v.ref_ms as number;
    unlockAudio();
    setLampu('siap');
    window.setTimeout(() => {
      if (lampuSkrg.current !== k) return;
      setLampu('nyala');
      if (v.bip) beep(880, 120, 1);
      window.setTimeout(() => {
        if (lampuSkrg.current !== k) return;
        setLampu('selesai');
        if (v.bip) beep(660, 120, 1);
      }, ms);
    }, 1200);
  };

  const sayaJalan = jalan && !terkirim;
  const gagalWaktu = aktif && v.status_saya === 'selesai' && !terkirim;
  const nama = me != null ? names[me] : null;

  return (
    <div className="game-grid rw">
      <div className="panel">
        <div className="row">
          <span className="tag-mini">{FORMAT[v.format] ?? v.format}</span>
          <span className="tag-mini">{ASAL[v.target_mode] ?? v.target_mode}</span>
          <b>{judulRonde(v)}</b>
          {v.tidak_lewat && <span className="tag-mini">tidak boleh lewat</span>}
        </div>
        <Target v={v} tugas={tugas} />

        {!replay && me != null && (
          <TurnNote canAct={canAct && aktif} acted={false} replay={replay} me={me}>
            {tugas === 'rekam' ? 'Rekam durasi sesukamu.' : tugas === 'tiru' ? 'Lihat lampunya, lalu tiru.' : 'Tekan mulai, hitung dalam hati, tekan lagi.'}
          </TurnNote>
        )}

        {tugas === 'atur_target' && <AturTarget v={v} canAct={canAct} act={act} />}
        {tugas === 'tunggu_penentu' && <p className="hint">Menunggu {v.penentu} menentukan target…</p>}

        {tugas === 'tiru' && !jeda && (
          <div className="rw-lampu-wrap">
            <div className={`rw-lampu ${lampu === 'nyala' ? 'nyala' : ''}`} aria-label={lampu === 'nyala' ? 'Lampu menyala' : 'Lampu mati'} />
            {lampu === 'belum' && <button type="button" className="btn primary" onClick={putarLampu}>👀 Lihat lampu {v.ref_dari} (sekali)</button>}
            {lampu === 'siap' && <span className="hint">Siap…</span>}
            {lampu === 'nyala' && <span className="hint">Perhatikan…</span>}
            {lampu === 'selesai' && !jalan && <span className="hint">Sekarang tiru durasinya.</span>}
          </div>
        )}

        {aktif && (
          <div className="rw-tekan">
            <button type="button" className={`rw-tombol ${sayaJalan ? 'stop' : terkirim ? 'beres' : ''}`} disabled={!bolehTekan || (!jalan && !canAct)}
              onPointerDown={(e) => { if (e.button !== 0) return; e.preventDefault(); tekan(); }}
              onClick={(e) => e.preventDefault()} onContextMenu={(e) => e.preventDefault()}>
              {terkirim ? '✓ Tersimpan' : sayaJalan ? 'STOP' : tugas === 'rekam' ? 'MULAI REKAM' : 'MULAI'}
            </button>
            <span className="hint">{touchScreen ? 'Ketuk tombol' : 'Spasi / Enter / klik tombol'} · {sayaJalan ? 'hitung dalam hati…' : terkirim ? 'menunggu yang lain…' : 'tidak ada jam di layar'}</span>
            {pesan && <span className="rw-pesan">{pesan}</span>}
            {sayaJalan && v.gangguan && <Gangguan />}
          </div>
        )}
        {gagalWaktu && <p className="hint">⏳ Waktu habis, percobaanmu dihitung gagal.</p>}
        {tugas === 'tunggu' && !jeda && <p className="hint">✅ Tersimpan. Menunggu peserta lain…</p>}
        {tugas === 'nonton' && !replay && !v.selesai && me != null && <p className="hint">👀 Kamu menonton laga ini. Tunggu giliranmu.</p>}
        {jeda && aktif && <p className="hint">📊 Lihat hasil dulu, ronde berikutnya sebentar lagi…</p>}

        <Peserta v={v} names={names} lihatTimer={!replay && v.penonton_lihat && (tugas === 'nonton' || tugas === 'tunggu')} />
        {v.hasil_ronde && <HasilRonde h={v.hasil_ronde} names={names} saya={nama} />}
        {v.selesai && v.pemenang && <h2>🏆 {(v.pemenang as string[]).join(' & ')} menang!</h2>}
      </div>
      <div className="side-stack">
        <SisiSkor v={v} names={names} me={me} />
        {v.format === 'turnamen' && <Bagan v={v} names={names} />}
        {v.format === 'duel' && <Antre v={v} names={names} />}
        <div className="panel">
          <h3>Riwayat</h3>
          <ul className="hist small">
            {[...(v.riwayat ?? [])].reverse().map((r: any, k: number) => (
              <li key={k}>
                {r.bye ? `${r.label}: ${r.terbaik} bye (+1)` : r.selisih === null && r.persen === null ? `🏆 ${r.terbaik}` : (
                  <>{r.label}: terbaik <b>{r.terbaik}</b>{r.tim ? ` (Tim ${r.tim})` : ''} ({v.target_mode === 'tiru' ? `${fmtPersen(r.persen)}` : `±${dtk(r.selisih)} dtk`})</>
                )}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

const fmtPersen = (x?: number | null) => (x == null ? '–' : `${x.toLocaleString('id-ID', { maximumFractionDigits: 1 })}%`);

function judulRonde(v: any): string {
  if (v.selesai) return 'Selesai';
  if (v.format === 'semua' || v.format === 'tim') return `Ronde ${v.ronde}/${v.ronde_total}`;
  const duo = (v.peserta ?? []).join(' vs ');
  const pre = v.format === 'duel' ? `Babak ${v.babak}/${v.babak_total}` : namaBabak(v);
  return `${pre} · ${duo} · ronde ${v.ronde}`;
}

function namaBabak(v: any): string {
  const n = (v.bracket ?? []).length;
  const sisa = Math.round(Math.log2(Math.max(1, (v.bracket?.[0]?.length ?? 1) * 2))) - n;
  return ({ 0: 'Final', 1: 'Semifinal', 2: 'Perempat final' } as Record<number, string>)[sisa] ?? `Babak ${n}`;
}

function Target({ v, tugas }: { v: any; tugas: string }) {
  if (v.selesai) return null;
  if (v.target_mode === 'tiru') {
    if (v.fase === 'atur') return <div className="rw-target"><small>Rekam durasi bebas</small><b>{v.min_detik}–{v.maks_detik} dtk</b></div>;
    return <div className="rw-target"><small>{tugas === 'tiru' ? `Tiru rekaman ${v.ref_dari}` : 'Peserta meniru rekaman satu sama lain'}</small><b>🎭 ?</b></div>;
  }
  if (v.target == null) return <div className="rw-target"><small>Target</small><b>…</b></div>;
  return <div className="rw-target"><small>Target</small><b>{dtk(v.target, 1)} <span>detik</span></b></div>;
}

function AturTarget({ v, canAct, act }: { v: any; canAct: boolean; act: (a: unknown) => void }) {
  const [x, setX] = useState<string>(String(Math.round(((v.min_detik + v.maks_detik) / 2) * 10) / 10));
  const angka = Number(x.replace(',', '.'));
  const sah = Number.isFinite(angka) && angka >= v.min_detik && angka <= v.maks_detik;
  return (
    <form className="rw-atur" onSubmit={(e) => { e.preventDefault(); if (sah && canAct) act({ target: angka }); }}>
      <label>Kamu penentu target ronde ini ({v.min_detik}–{v.maks_detik} detik):</label>
      <div className="row">
        <input className="input" inputMode="decimal" value={x} onChange={(e) => setX(e.target.value)} aria-label="Target detik" />
        <button type="submit" className="btn primary" disabled={!sah || !canAct}>Kirim target</button>
        <button type="button" className="btn" disabled={!canAct} onClick={() => act({ target: null })}>🎲 Acak</button>
      </div>
    </form>
  );
}

/** Angka palsu & kedipan pada jeda acak (bukan berkala) untuk mengacaukan hitungan. Murni tampilan. */
function Gangguan() {
  const [isi, setIsi] = useState<{ t: string; x: number; y: number; kedip: boolean } | null>(null);
  useEffect(() => {
    let hidup = true;
    let t: number;
    const lagi = () => {
      t = window.setTimeout(() => {
        if (!hidup) return;
        setIsi({ t: `${(Math.random() * 15).toFixed(1).replace('.', ',')} dtk`, x: Math.random() * 80, y: Math.random() * 70, kedip: Math.random() < 0.35 });
        lagi();
      }, 180 + Math.random() * 1400);
    };
    lagi();
    return () => { hidup = false; window.clearTimeout(t); };
  }, []);
  if (!isi) return null;
  return (
    <div className={`rw-gangguan ${isi.kedip ? 'kedip' : ''}`} aria-hidden="true">
      <span style={{ left: `${isi.x}%`, top: `${isi.y}%` }}>{isi.t}</span>
    </div>
  );
}

/** Status peserta laga sekarang. Timer perkiraan (dari saat status "jalan" diterima) hanya untuk yang tidak sedang main. */
function Peserta({ v, names, lihatTimer }: { v: any; names: string[]; lihatTimer: boolean }) {
  const mulai = useRef<Record<string, number>>({});
  const [, tick] = useState(0);
  const status: Record<string, string> = v.status ?? {};
  const kunci = `${v.ronde_id}:${v.fase}`;
  const adaJalan = Object.values(status).some((x) => x === 'jalan');
  for (const [n, st] of Object.entries(status)) {
    const k = `${kunci}:${n}`;
    if (st === 'jalan' && mulai.current[k] == null) mulai.current[k] = performance.now();
  }
  useEffect(() => {
    if (!lihatTimer || !adaJalan) return;
    const t = window.setInterval(() => tick((x) => x + 1), 100);
    return () => window.clearInterval(t);
  }, [lihatTimer, adaJalan]);
  if (!v.peserta?.length || v.selesai) return null;
  const tim = v.tim as Record<string, number> | undefined;
  return (
    <div className="rw-peserta">
      {(v.peserta as string[]).map((n) => {
        const st = status[n];
        const m = mulai.current[`${kunci}:${n}`];
        return (
          <div key={n} className={`rw-p ${st ?? ''}`} style={tim ? { borderColor: TIM_WARNA[tim[n]] } : undefined}>
            <NameChip name={n} idx={idxOf(names, n)} />
            <span>{st === 'jalan' ? (v.fase === 'atur' ? '🔴 merekam' : '🔴 menghitung') : st === 'selesai' ? '✅' : '⏳'}</span>
            {lihatTimer && st === 'jalan' && m != null && <b className="rw-live">≈ {dtk(performance.now() - m, 1)}</b>}
          </div>
        );
      })}
    </div>
  );
}

function HasilRonde({ h, names, saya }: { h: any; names: string[]; saya: string | null }) {
  const baris: any[] = h.baris ?? [];
  const tiru = h.target_mode === 'tiru';
  return (
    <div className="rw-hasil">
      <h3>Hasil {h.label}</h3>
      {h.info?.pemenang && <p><b>🏆 Tim {h.info.pemenang}</b> menang ronde ini</p>}
      {h.info?.pemenang_ronde && <p><b>🏆 {h.info.pemenang_ronde}</b> menang ronde ini</p>}
      {h.info?.seri && <p><b>🤝 Seri</b> (tidak dihitung)</p>}
      <div className="rw-sumbu" aria-hidden="true">
        <i className="rw-tengah" />
        {baris.filter((b) => !b.gagal).map((b) => {
          const r = Math.max(-0.5, Math.min(0.5, (b.ms - b.target) / Math.max(1, b.target)));
          return <span key={b.nama} className="rw-titik" title={b.nama} style={{ left: `${50 + r * 100}%`, background: seatColor(idxOf(names, b.nama)) }} />;
        })}
        <small className="kiri">−50%</small><small className="tgh">target</small><small className="kanan">+50%</small>
      </div>
      <ol className="rw-baris">
        {baris.map((b, k) => (
          <li key={b.nama} className={`${b.nama === saya ? 'saya' : ''} ${b.hangus ? 'hangus' : ''}`}>
            <span className="rk">{k + 1}</span>
            <NameChip name={b.nama} idx={idxOf(names, b.nama)} />
            <span className="rw-nilai">
              {b.gagal ? 'gagal' : <>{dtk(b.ms)} dtk</>}
              {tiru && <small> dari {b.dari} {dtk(b.target)}</small>}
            </span>
            <span className="rw-selisih">
              {b.gagal ? '' : tiru ? fmtPersen(b.persen) : `${b.ms >= b.target ? '+' : '−'}${dtk(b.selisih)}`}
              {b.jitu && !b.hangus && ' 🎯'}
              {b.lewat && b.hangus && ' ⛔ lewat'}
            </span>
            {b.poin != null && <b className="rw-poin">+{b.poin}</b>}
            {b.bonus_pemberi > 0 && <small className="hint"> (+{b.bonus_pemberi} sulit ditiru)</small>}
          </li>
        ))}
      </ol>
    </div>
  );
}

function SisiSkor({ v, names, me }: { v: any; names: string[]; me: number | null }) {
  if (v.format === 'tim') {
    const tim = v.tim as Record<string, number>;
    return (
      <div className="panel">
        <h3>Skor tim</h3>
        {(v.tim_nama as string[]).map((t, i) => (
          <div key={t} className="rw-tim" style={{ borderColor: TIM_WARNA[i] }}>
            <b style={{ color: TIM_WARNA[i] }}>Tim {t}</b> <b className="rw-poin">{v.skor_tim[i]}</b>
            <div className="row">{names.filter((n) => tim[n] === i).map((n) => <NameChip key={n} name={n} idx={idxOf(names, n)} />)}</div>
          </div>
        ))}
      </div>
    );
  }
  const judul = v.format === 'duel' ? 'Menang duel' : v.format === 'turnamen' ? 'Tahap turnamen' : 'Poin';
  return <ScoreBoard rows={scoreRows(names, v.skor ?? {}, 0)} me={me} title={judul} />;
}

function Bagan({ v, names }: { v: any; names: string[] }) {
  const r: any[][] = v.bracket ?? [];
  return (
    <div className="panel">
      <h3>Bagan {v.juara ? `· 🏆 ${v.juara}` : ''}</h3>
      <div className="rw-bagan">
        {r.map((ronde, i) => (
          <div key={i} className="rw-kolom">
            {ronde.map((m, j) => (
              <div key={j} className={`rw-match ${!m.pemenang && m.a && m.b ? 'aktif' : ''}`}>
                {[m.a, m.b].map((x, k) => (
                  <div key={k} className={`rw-slot ${x && x === m.pemenang ? 'menang' : ''}`}>
                    {x ? <NameChip name={x} idx={idxOf(names, x)} /> : <span className="hint">bye</span>}
                    {x && m.a && m.b && <b>{m.skor[k]}</b>}
                  </div>
                ))}
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}

function Antre({ v, names }: { v: any; names: string[] }) {
  const antre: string[][] = v.antre ?? [];
  return (
    <div className="panel">
      <h3>Babak {v.babak}/{v.babak_total}</h3>
      {v.laga && !v.selesai && (
        <p>Sekarang: {(v.peserta as string[]).map((n, i) => (
          <span key={n}>{i > 0 && ' vs '}<NameChip name={n} idx={idxOf(names, n)} /> <b>{v.laga.menang[n]}</b></span>
        ))} <span className="hint">(menang {v.laga.perlu} ronde)</span></p>
      )}
      {antre.length > 0 && (
        <>
          <small className="hint">Berikutnya:</small>
          <ul className="hist small">{antre.map(([a, b], i) => <li key={i}>{a} vs {b}</li>)}</ul>
        </>
      )}
    </div>
  );
}

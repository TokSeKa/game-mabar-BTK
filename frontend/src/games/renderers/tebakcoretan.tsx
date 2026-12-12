/** Tebak Coretan (gaya skribbl.io): penggambar menggambar kata rahasia, yang lain berlomba menebak. Game berdetak:
 * tampilan tiap detak membawa jendela op terakhir (+ seluruh op tiap 10 detak), klien menyusun ulang gambarnya. */
import { useEffect, useRef, useState } from 'react';
import { seatColor } from '../hubApi';
import { type RenderProps } from './common';
import { Kanvas, type Op } from './kanvas';

const kunci = (o: Op | undefined) => (o ? JSON.stringify(o) : '');

function prefiksSama(a: Op[], b: Op[]): number {
  const n = Math.min(a.length, b.length);
  let k = 0;
  while (k < n && kunci(a[k]) === kunci(b[k])) k++;
  return k;
}

export function GaleriCoretan({ galeri, names }: { galeri: any[]; names: string[] }) {
  return (
    <div className="tc-galeri">
      {galeri.map((x, i) => (
        <figure key={i} className="tc-galeri-item">
          <Kanvas ops={x.ops as Op[]} kecil label={`Gambar ${x.penggambar}: ${x.kata}`} />
          <figcaption>
            <b>“{x.kata}”</b> oleh <span style={{ color: seatColor(names.indexOf(x.penggambar)) }}>{x.penggambar}</span>
            <small className="hint"> · {x.benar.length ? `ditebak ${x.benar.join(', ')}` : 'tidak ada yang menebak'}</small>
          </figcaption>
        </figure>
      ))}
    </div>
  );
}

export function RTebakCoretan({ view: v, names, me, canAct, act, replay }: RenderProps) {
  // ---- susun ulang gambar dari jendela op + keyframe (direset tiap giliran)
  const srv = useRef<{ g: number; ops: Op[] }>({ g: -1, ops: [] });
  if (srv.current.g !== v.giliran) srv.current = { g: v.giliran, ops: [] };
  if (Array.isArray(v.ops_semua)) srv.current.ops = v.ops_semua;
  else if (Array.isArray(v.ops_jendela) && v.ops_awal <= srv.current.ops.length) {
    srv.current.ops = [...srv.current.ops.slice(0, v.ops_awal), ...v.ops_jendela];
  }
  const serverOps = srv.current.ops;

  const sayaGambar = me != null && v.penggambar === me;
  const bisa = canAct && !replay && me != null;
  const [mine, setMine] = useState<{ g: number; ops: Op[] }>({ g: v.giliran, ops: [] });
  const opsSaya = mine.g === v.giliran ? mine.ops : [];
  const terakhirKirim = useRef(0);
  const serverRef = useRef(serverOps);
  serverRef.current = serverOps;
  const mineRef = useRef(opsSaya);
  mineRef.current = opsSaya;

  const kirim = (lokal: Op[]) => {
    if (!bisa || v.fase !== 'gambar') return;
    const k = prefiksSama(serverRef.current, lokal);
    terakhirKirim.current = Date.now();
    act({ ops_dari: k, ops: lokal.slice(k) });
  };
  // kirim ulang kalau gambar di server belum sama dengan gambar lokal (misalnya perintah terakhir tertimpa)
  useEffect(() => {
    if (!sayaGambar || v.fase !== 'gambar' || replay) return;
    const t = window.setInterval(() => {
      if (Date.now() - terakhirKirim.current < 700) return;
      const s = serverRef.current, l = mineRef.current;
      if (s.length !== l.length || prefiksSama(s, l) !== l.length) kirim(l);
    }, 700);
    return () => window.clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sayaGambar, v.fase, v.giliran, replay, bisa]);

  // ---- tebakan
  const [teks, setTeks] = useState('');
  const [kirimNo, setKirimNo] = useState(0);
  const [terakhir, setTerakhir] = useState('');
  const noServer = v.no_tebak ?? 0;
  const terkunci = kirimNo > noServer;
  useEffect(() => {
    if (!terkunci) return;
    const t = window.setTimeout(() => setKirimNo(noServer), 2500);       // jangan terkunci selamanya kalau perintah hilang
    return () => window.clearTimeout(t);
  }, [terkunci, noServer]);
  const sudahBenar = me != null && (v.benar ?? []).includes(me);
  const tebak = () => {
    const x = teks.trim();
    if (!x || terkunci) return;
    const no = noServer + 1;
    setKirimNo(no);
    setTerakhir(x);
    setTeks('');
    act({ tebak: x, no });
  };

  const pg = v.penggambar as number;
  const umpanRef = useRef<HTMLOListElement | null>(null);
  useEffect(() => {
    const el = umpanRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [v.umpan?.length]);

  if (v.fase === 'selesai') {
    return <div className="panel"><h3>Tebak Coretan selesai</h3><p className="hint">Galeri semua gambar ada di bawah hasil akhir.</p></div>;
  }

  const urutSkor = names.map((n, i) => ({ n, i, skor: v.skor?.[i] ?? 0 })).sort((a, b) => b.skor - a.skor);
  const pola: string = v.pola ?? '';
  return (
    <div className="game-grid tc">
      <div className="panel tc-main">
        <div className="row tc-head">
          <b>Giliran {v.giliran}/{v.total_giliran}</b>
          <span className="tag-mini">✏️ {names[pg]}</span>
          <span className="spacer" />
          <span className={`tc-waktu ${v.sisa <= 10 ? 'low' : ''}`}>⏱️ {Math.ceil(v.sisa)} dtk</span>
        </div>
        <div className="tc-kata" aria-live="polite">
          {v.fase === 'pilih' && (sayaGambar ? 'Pilih kata yang mau kamu gambar:' : `${names[pg]} sedang memilih kata…`)}
          {v.fase !== 'pilih' && (v.kata && (sayaGambar || sudahBenar || v.fase === 'lihat')
            ? <><span className="hint">{v.fase === 'lihat' ? 'Katanya:' : sayaGambar ? 'Gambarkan:' : 'Benar! Katanya:'}</span> <b>{v.kata}</b></>
            : <span className="tc-pola" aria-label={`Kata ${pola.replace(/[^_]/g, '').length} huruf`}>{pola.split('').map((c, i) => <span key={i} className={c === ' ' ? 'spasi' : ''}>{c === ' ' ? '' : c}</span>)}<small className="hint"> ({pola.replace(/[ -]/g, '').length} huruf)</small></span>)}
        </div>
        {v.fase === 'pilih' && sayaGambar && bisa && (
          <div className="tc-pilihan">
            {(v.pilihan ?? []).map((k: string, i: number) => <button key={k} type="button" className="btn big" onClick={() => act({ pilih: i })}>{k}</button>)}
          </div>
        )}
        {sayaGambar && v.fase === 'gambar' ? (
          <Kanvas ops={opsSaya} bisaGambar={bisa}
            onUbah={(o) => { setMine({ g: v.giliran, ops: o }); kirim(o); }}
            onSementara={(o) => kirim(o)} />
        ) : (
          <Kanvas ops={serverOps} label="Gambar penggambar" />
        )}
        {replay && <p className="hint">Replay tidak memuat coretan tiap detak; gambar akhir tiap giliran ada di galeri hasil akhir.</p>}
        {!sayaGambar && me != null && v.fase === 'gambar' && (
          sudahBenar ? <p className="turn-note done">✅ Kamu sudah menebak dengan benar!</p> : (
            <div className="row tc-tebak">
              <input className="input" value={teks} maxLength={40} placeholder="Ketik tebakanmu…" aria-label="Tebakan" disabled={!bisa}
                onChange={(e) => setTeks(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter') tebak(); }} />
              <button type="button" className="btn primary" disabled={!bisa || terkunci || !teks.trim()} onClick={tebak}>Tebak</button>
            </div>
          )
        )}
        {v.hampir && v.hampir === terakhir && !sudahBenar && <p className="tc-hampir">🔥 “{v.hampir}” hampir benar!</p>}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Skor</h3>
          <ol className="board">
            {urutSkor.map((r, k) => (
              <li key={r.n} className={r.i === me ? 'me' : ''}>
                <span className="rk">{k + 1}</span>
                <span className="dot" style={{ ['--c' as string]: seatColor(r.i) }} />
                <span className="nm">{r.n} {r.i === pg ? '✏️' : (v.benar ?? []).includes(r.i) ? '✅' : ''}</span>
                <span className="v">{r.skor}</span>
              </li>
            ))}
          </ol>
        </div>
        <div className="panel">
          <h3>Tebakan</h3>
          <ol className="tc-umpan" ref={umpanRef}>
            {(v.umpan ?? []).map((u: any, i: number) => (
              <li key={i} className={u.jenis === 'benar' ? 'benar' : ''}>
                {u.jenis === 'benar' ? <>🎉 <b>{u.nama}</b> menebak!</> : <><b>{u.nama}:</b> {u.teks}</>}
              </li>
            ))}
            {!(v.umpan ?? []).length && <li className="hint">Belum ada tebakan.</li>}
          </ol>
        </div>
      </div>
    </div>
  );
}

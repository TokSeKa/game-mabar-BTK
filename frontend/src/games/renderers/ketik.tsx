/** Adu Ketik (gaya TypeRacer): balapan mengetik teks yang sama. */
import { useEffect, useRef, useState } from 'react';
import { seatColor } from '../hubApi';
import { type RenderProps } from './common';

const MOBIL = ['🏎️', '🚗', '🚙', '🛻', '🚕', '🚓', '🚑', '🚌', '🏍️', '🛵', '🚜', '🚒'];

export function RKetik({ view: v, names, me, canAct, act, replay, jeda, pending }: RenderProps) {
  const bisa = canAct && !replay && me != null;
  // saat mengetik, aksi 'maju' sebelumnya mungkin belum dibalas server (canAct sesaat false): kolom ketik tetap aktif
  const ikut = !replay && me != null && pending.includes(me);
  const teks: string = v.teks;
  const [ketikan, setKetikan] = useState('');
  const [hitung, setHitung] = useState<number | null>(null);
  const [beres, setBeres] = useState(false);
  const mulai = useRef(0);
  const stat = useRef({ ketik: 0, salah: 0 });
  const antre = useRef<{ maju?: unknown; selesai?: unknown }>({});
  const menunggu = useRef(-1);
  const terakhir = useRef(0);
  const input = useRef<HTMLInputElement>(null);
  const kursor = useRef<HTMLSpanElement>(null);

  const flush = () => {
    if ((v.aksi_saya ?? 0) <= menunggu.current) return;
    const a = antre.current.selesai ?? antre.current.maju;
    if (!a) return;
    if (antre.current.selesai) antre.current = {}; else antre.current.maju = undefined;
    menunggu.current = v.aksi_saya ?? 0;
    act(a);
  };
  useEffect(flush, [v.aksi_saya]); // eslint-disable-line react-hooks/exhaustive-deps

  // ronde baru / mulai jalan: reset & hitung mundur 3-2-1 (dimulai setelah jeda lihat hasil selesai)
  useEffect(() => {
    setKetikan(''); setBeres(false); stat.current = { ketik: 0, salah: 0 }; antre.current = {};
    if (v.fase !== 'jalan' || jeda || replay) { setHitung(null); return undefined; }
    setHitung(3);
    const t0 = performance.now();
    const id = window.setInterval(() => {
      const sisa = 3 - Math.floor((performance.now() - t0) / 1000);
      if (sisa <= 0) { window.clearInterval(id); setHitung(0); mulai.current = performance.now(); window.setTimeout(() => input.current?.focus(), 0); } else setHitung(sisa);
    }, 100);
    return () => window.clearInterval(id);
  }, [v.kunci_giliran, jeda]); // eslint-disable-line react-hooks/exhaustive-deps

  let benar = 0;
  while (benar < ketikan.length && benar < teks.length && ketikan[benar] === teks[benar]) benar++;
  const jalan = v.fase === 'jalan' && hitung === 0 && ikut && !beres && !jeda;

  // batas waktu ronde (diukur di browser)
  useEffect(() => {
    if (!jalan) return undefined;
    const id = window.setInterval(() => {
      if (performance.now() - mulai.current >= v.batas_ms) {
        setBeres(true);
        antre.current.selesai = { selesai: v.batas_ms, salah: stat.current.salah, ketik: stat.current.ketik, maju: benar };
        flush();
      }
    }, 250);
    return () => window.clearInterval(id);
  }); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => { kursor.current?.scrollIntoView({ block: 'nearest' }); }, [benar]);

  const ubah = (baru: string) => {
    if (!jalan) return;
    if (baru.length > ketikan.length) {
      for (let i = ketikan.length; i < baru.length; i++) {
        stat.current.ketik++;
        if (baru[i] !== teks[i]) stat.current.salah++;
      }
    }
    let b = 0;
    while (b < baru.length && b < teks.length && baru[b] === teks[b]) b++;
    if (baru.length - b > 8) return;                 // salah terlalu panjang: hapus dulu
    setKetikan(baru);
    const ms = Math.round(performance.now() - mulai.current);
    if (b >= teks.length) {
      setBeres(true);
      antre.current.selesai = { selesai: ms, salah: stat.current.salah, ketik: stat.current.ketik, maju: teks.length };
      flush();
    } else if (b > (v.progres?.[me!] ?? 0) && performance.now() - terakhir.current > 300) {
      terakhir.current = performance.now();
      antre.current.maju = { maju: b, ms };
      flush();
    }
  };

  const r = v.riwayat?.[v.riwayat.length - 1];
  const tampilHasil = (v.fase === 'siap' || jeda) && r;
  const sayaSiap = me != null && v.siap.includes(me);
  return (
    <div className="game-grid kt">
      <div className="panel kt-main">
        <div className="row"><b>⌨️ Ronde {v.ronde}/{v.ronde_maks}</b><span className="tag-mini">{({ kata: 'Kata acak', kalimat: 'Kalimat', angka: 'Angka & simbol' } as Record<string, string>)[v.mode]}</span></div>
        <div className="kt-trek">
          {names.map((n, i) => {
            const h = v.hasil?.[String(i)];
            const pct = Math.min(100, (100 * (i === me && jalan ? benar : v.progres[i])) / Math.max(1, teks.length));
            return (
              <div key={n} className="kt-jalur" style={{ ['--c' as string]: seatColor(i) }}>
                <span className="kt-nama">{n}</span>
                <div className="kt-aspal"><span className="kt-mobil" style={{ left: `calc(${pct}% - ${pct / 100 * 26}px)` }}>{MOBIL[i % MOBIL.length]}</span></div>
                <span className="kt-info">{h ? (h.tamat ? `🏁 ${h.kpm} KPM` : `${Math.round(pct)}%`) : v.fase === 'siap' ? (v.siap.includes(i) ? '✅' : '⏳') : ''}</span>
              </div>
            );
          })}
        </div>

        {tampilHasil && (
          <div className="kt-hasil">
            <h3>Hasil ronde {r.ronde}</h3>
            <div className="table-wrap"><table className="tbl">
              <thead><tr><th>#</th><th>Pemain</th><th>KPM</th><th>Tepat</th><th>Poin</th></tr></thead>
              <tbody>{r.urut.map((q: number) => { const h = r.hasil[String(q)]; return (
                <tr key={q} className={q === me ? 'me' : ''}><td>{h.peringkat}</td><td>{names[q]}{h.tamat ? '' : ' (belum selesai)'}</td><td>{h.kpm}</td><td>{h.tepat}%</td><td>+{h.poin}</td></tr>
              ); })}</tbody>
            </table></div>
          </div>
        )}

        {v.fase === 'siap' && !jeda && me != null && !v.selesai && (
          <button type="button" className="btn primary kt-besar" disabled={!bisa || sayaSiap} onClick={() => act({ siap: true })}>{sayaSiap ? '✅ Menunggu yang lain…' : `🏁 Siap ronde ${v.ronde}`}</button>
        )}

        {v.fase === 'jalan' && (
          <>
            {hitung != null && hitung > 0 && <div className="kt-hitung" aria-live="assertive">{hitung}</div>}
            <div className="kt-teks" aria-label="teks yang harus diketik">
              {teks.split('').map((ch, i) => (
                <span key={i} ref={i === Math.min(benar, teks.length - 1) ? kursor : undefined}
                  className={i < benar ? 'ok' : i < ketikan.length ? 'salah' : i === ketikan.length && jalan ? 'kursor' : ''}>{ch}</span>
              ))}
            </div>
            {me != null && (
              <input ref={input} className="input kt-input" aria-label="Ketik di sini" value={ketikan} disabled={!jalan}
                autoComplete="off" autoCorrect="off" autoCapitalize="off" spellCheck={false}
                placeholder={beres ? 'Selesai! Tunggu yang lain…' : hitung ? 'Bersiap…' : 'Ketik di sini'}
                onPaste={(e) => e.preventDefault()} onDrop={(e) => e.preventDefault()}
                onChange={(e) => ubah(e.target.value)} />
            )}
            {me != null && jalan && <div className="hint">{ketikan.length > benar ? '❌ Ada yang salah: hapus dulu dengan Backspace.' : `${benar}/${teks.length} huruf`}</div>}
          </>
        )}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Poin</h3>
          <ol className="board">
            {names.map((n, i) => ({ n, i, s: v.poin[i] })).sort((a, b) => b.s - a.s).map((x, k) => (
              <li key={x.n} className={x.i === me ? 'me' : ''}><span className="rk">{k + 1}</span><span className="dot" style={{ ['--c' as string]: seatColor(x.i) }} /><span className="nm">{x.n}</span><span className="v">{x.s}</span></li>
            ))}
          </ol>
        </div>
      </div>
    </div>
  );
}

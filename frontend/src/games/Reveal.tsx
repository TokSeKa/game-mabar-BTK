import { Gambar } from './renderers/tebakgambar';
import { useState } from 'react';
import { NameChip } from './renderers/common';
import { Grid } from './renderers/kapal';
import { Card } from './renderers/poker';
import { TycoonHistory } from './renderers/tycoon';

async function sha256Hex(text: string): Promise<string | null> {
  try {
    const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, '0')).join('');
  } catch {
    return null;
  }
}

function PokerReveal({ reveal, names }: { reveal: any; names: string[] }) {
  const [cek, setCek] = useState<string | null>(null);
  return (
    <div className="panel">
      <h3>Keadilan dek</h3>
      <p className="hint">
        Seed match: <code>{reveal.seed}</code> · hash yang diumumkan sejak awal: <code>{reveal.hash_dek}</code>.
        {' '}Rumus: {reveal.cara_cek}.
      </p>
      <div className="row">
        <button type="button" className="btn small" onClick={async () => {
          const h = await sha256Hex(`poker|${reveal.seed}`);
          setCek(h == null ? 'Browser ini tidak bisa menghitung SHA-256 (butuh HTTPS).' : h.slice(0, 16) === reveal.hash_dek ? '✓ Cocok: dek tidak diubah selama permainan.' : '✗ Tidak cocok!');
        }}>Cek sendiri di browser</button>
        {cek && <span className={cek.startsWith('✓') ? 'good' : 'bad'}>{cek}</span>}
      </div>
      <details>
        <summary>Semua kartu tertutup ({reveal.kartu_semua?.length ?? 0} tangan terakhir)</summary>
        <div className="reveal-hands">
          {(reveal.kartu_semua ?? []).map((h: any) => (
            <div key={h.no} className="row">
              <b>#{h.no}</b>
              {Object.entries(h.kartu).map(([n, cs]: [string, any]) => (
                <span key={n} className="row-inline"><NameChip name={n} idx={names.indexOf(n)} />{cs.map((c: string) => <Card key={c} c={c} />)}</span>
              ))}
            </div>
          ))}
        </div>
      </details>
    </div>
  );
}

/** Informasi rahasia yang dibuka setelah match selesai (khusus game tertentu). */
export function Reveal({ gid, reveal, names, lastView, kode }: { gid: string; reveal: any; names: string[]; lastView?: any; kode?: string }) {
  if (gid === 'tebakgambar' && reveal?.gambar) {
    return (
      <div className="panel">
        <h3>{reveal.penulis ? 'Kata semua pemain' : 'Gambar semua pemain'}</h3>
        <div className="tg-reveal">
          {names.map((n) => (
            <div key={n} className="tg-reveal-item">
              <Gambar g={reveal.gambar[n]} kode={kode} /><b>{n}</b>
              {reveal.penulis && <small className="hint">ditulis {reveal.penulis[n] ?? 'sistem (cadangan)'}</small>}
            </div>
          ))}
        </div>
      </div>
    );
  }
  if (gid === 'tycoon' && lastView?.riwayat?.length) {
    return (
      <div className="panel">
        <h3>Riwayat dagang lengkap</h3>
        <TycoonHistory riwayat={lastView.riwayat} names={names} produk={lastView.produk} me={null} />
      </div>
    );
  }
  if (!reveal || !Object.keys(reveal).length) return null;
  if (gid === 'poker') return <PokerReveal reveal={reveal} names={names} />;
  if (gid === 'kapal' && reveal.papan) {
    return (
      <div className="panel">
        <h3>Susunan armada</h3>
        <div className="seas">
          {Object.entries(reveal.papan).map(([n, rows]: [string, any]) => (
            <div key={n}>
              <h3 className="sub-h">{n}</h3>
              <Grid rows={rows} label={`Papan ${n}`} />
            </div>
          ))}
        </div>
      </div>
    );
  }
  if (gid === 'undercover' && reveal.peran) {
    return (
      <div className="panel">
        <h3>Peran & kata</h3>
        <p>Kata Normal: <b>{reveal.kata?.normal}</b> · Kata Impostor: <b>{reveal.kata?.impostor}</b></p>
        {Object.entries(reveal.peran).map(([n, r]: [string, any]) => (
          <p key={n}><NameChip name={n} idx={names.indexOf(n)} /> {r === 'Mr. White' ? '🎩' : r === 'Impostor' ? '🕵️' : '🙂'} {r}</p>
        ))}
      </div>
    );
  }
  if (gid === 'susun' && reveal.rak) {
    const tampil = (f: string) => (f === '?' ? '□' : f === '+/-' ? '±' : f === '×/÷' ? '×÷' : f === '-' ? '−' : f.toUpperCase());
    return (
      <div className="panel">
        <h3>Keping sisa di rak</h3>
        {Object.entries(reveal.rak).map(([n, rak]: [string, any]) => (
          <p key={n}><NameChip name={n} idx={names.indexOf(n)} /> {(rak as string[]).length ? (rak as string[]).map(tampil).join(' ') : '— habis —'}</p>
        ))}
      </div>
    );
  }
  if (gid === 'kartu' && reveal.dek_akhir) {
    return (
      <div className="panel">
        <h3>Dek akhir</h3>
        {Object.entries(reveal.dek_akhir).map(([n, dek]: [string, any]) => (
          <p key={n}><NameChip name={n} idx={names.indexOf(n)} /> {dek.join(', ')}</p>
        ))}
      </div>
    );
  }
  return null;
}

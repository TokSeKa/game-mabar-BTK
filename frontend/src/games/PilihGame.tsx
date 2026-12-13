import { useEffect, useMemo, useRef, useState } from 'react';
import { KATEGORI_LABEL, type GameMeta } from './hubApi';

/** Gambar emoji tiap game (kartu di hub, kepala halaman game, dan pemilih game di room). */
export const GAME_ART: Record<string, string> = {
  suit: '✊✌️✋', poker: '🂡🃁', kapal: '🚢💥', robot: '🤖◆', kartu: '🃏🐉', tycoon: '🍢🧋',
  lelang: '🔨💎', blotto: '🚩⚔️', kasdesa: '🏦🤝', duapertiga: '🔢🎯', farol: '🎡🏠', wordle: '🟩🔤', labirin: '🧭🚪', satu: '🟥🃏', evolusi: '🧬⬢', monopoli: '🏙️🎲',
  domino: '⚄⚁', ular: '🐍🍎', tembak: '🎯🔫', hitunguang: '💵🧮', tebakgambar: '🖼️❓', robottarung: '🦾⚙️', susun: '🔢🔤', undercover: '🕵️🎩', tirai: '🎭🎁', dadu: '🎲🤥', kudeta: '👑🗡️', sandi: '🟥🟦', lauk: '🍗🍢', pagar: '🚧♟️', dewan: '🏛️🕵️', blok: '🟦🟨', saham: '📈🍤', rempah: '🏝️🌿', diplomasi: '🗺️⚔️', rasawaktu: '⏱️🫣',
  nekat7: '🎴7️⃣', ludo: '🎲🏁', coret: '✏️🔁', tebakcoretan: '🖍️❓', bom: '💣✂️', rel: '🚂🗺️', balok: '🧱⬇️', titik: '📍🇮🇩', catur: '♟️👑', congklak: '🛶⚪', ketik: '⌨️🏁', ubin: '🟫🏯', kuis: '⚡❓', frekuensi: '📻🎯', pinang: '🎋🎲', sehati: '🤫🃏', remi: '🂡🇮🇩', serigala: '🐺🌙', arus: '🐑🐐',
};

export function pemainLabel(g: GameMeta): string {
  return g.min_pemain === g.max_pemain ? `${g.min_pemain} pemain` : `${g.min_pemain}–${g.max_pemain} pemain`;
}

/** Kartu satu game (dipakai grid hub dan pemilih game di room). */
export function GameCard({ g, onClick, catatan, kecil, aktif }: {
  g: GameMeta; onClick: () => void; catatan?: string | null; kecil?: boolean; aktif?: boolean;
}) {
  return (
    <button type="button" className={`hub-card hc-${g.id} ${kecil ? 'hc-kecil' : ''} ${aktif ? 'hc-aktif' : ''}`} onClick={onClick}
      aria-current={aktif ? 'true' : undefined}>
      <span className="hc-art" aria-hidden="true">{GAME_ART[g.id] ?? '🎲'}</span>
      <b>{g.nama}</b>
      {!kecil && <span className="hc-desc">{g.ringkas}</span>}
      <span className="hc-tags">
        <span className="tag-mini">{pemainLabel(g)}</span>
        {!kecil && <span className="tag-mini">{KATEGORI_LABEL[g.kategori]}</span>}
        {kecil && g.bot === false && <span className="tag-mini">khusus manusia</span>}
        {g.koop && <span className="tag-mini tag-koop">🤝 Kerja sama</span>}
      </span>
      {catatan && <span className="hc-warn">{catatan}</span>}
    </button>
  );
}

/** Pemilih game di room (host: ganti game; pemain lain: usul game). */
export function PilihGame({ games, sekarang, kursi, bot, judul, tombol, onPilih, onTutup }: {
  games: GameMeta[]; sekarang: string; kursi: number; bot: number; judul: string; tombol: string;
  onPilih: (g: GameMeta) => void; onTutup: () => void;
}) {
  const [cari, setCari] = useState('');
  const ref = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    // di HP pemilih muncul jauh di bawah tombolnya: gulir supaya langsung terlihat
    ref.current?.scrollIntoView?.({ block: 'start', behavior: 'smooth' });
  }, []);
  const daftar = useMemo(() => {
    const q = cari.trim().toLowerCase();
    return games.filter((g) => !q || g.nama.toLowerCase().includes(q) || g.ringkas.toLowerCase().includes(q));
  }, [games, cari]);
  const manusia = kursi - bot;
  const catatan = (g: GameMeta): string | null => {
    const sisa = bot > 0 ? manusia : kursi;
    if (sisa > g.max_pemain) return `maks ${g.max_pemain} pemain, sekarang ${sisa} → ${sisa - g.max_pemain} jadi penonton`;
    if (sisa < g.min_pemain) return `butuh minimal ${g.min_pemain} pemain`;
    return null;
  };
  return (
    <div className="panel pilih-game" role="dialog" aria-label={judul} ref={ref}>
      <div className="row">
        <h3>{judul}</h3>
        <span className="spacer" />
        <button type="button" className="btn small" onClick={onTutup}>Tutup</button>
      </div>
      <input className="input" value={cari} placeholder="Cari game…" onChange={(e) => setCari(e.target.value)} aria-label="Cari game" />
      {bot > 0 && <p className="hint">{bot} kursi bot akan dihapus saat game diganti (kode bot khusus untuk satu game).</p>}
      <div className="hub-grid pg-grid">
        {daftar.map((g) => (
          <GameCard key={g.id} g={g} kecil aktif={g.id === sekarang} catatan={g.id === sekarang ? 'sedang dipakai' : catatan(g)}
            onClick={() => g.id !== sekarang && onPilih(g)} />
        ))}
      </div>
      {daftar.length === 0 && <p className="hint">Tidak ada game yang cocok.</p>}
      <p className="hint">{tombol}</p>
    </div>
  );
}

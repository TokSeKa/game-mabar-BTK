/** Nekat 7 (gaya Flip 7): semua pemain memilih Ambil / Berhenti bersamaan; kartu aksi memilih sasaran. */
import { seatColor } from '../hubApi';
import { TurnNote, type RenderProps } from './common';

const NAMA_AKSI: Record<string, string> = { beku: '🧊 Beku', tiga: '🃏 Ambil Tiga', nyawa: '💚 Nyawa Kedua' };
const STATUS: Record<string, string> = { aktif: 'aktif', berhenti: '✋ berhenti', hangus: '💥 hangus', tujuh: '🌟 7 angka!' };

/** Warna chip angka 0–12 (hue berputar, cukup kontras dengan teks gelap). */
export function warnaAngka(v: number): string {
  return `hsl(${(v * 29 + 10) % 360} 70% 72%)`;
}

export function KartuN7({ k, kecil }: { k: string; kecil?: boolean }) {
  const angka = /^\d+$/.test(k);
  const cls = angka ? 'n7-angka' : k.startsWith('+') || k === 'x2' ? 'n7-ubah' : 'n7-aksi';
  const teks = angka ? k : k === 'x2' ? '×2' : NAMA_AKSI[k] ?? k;
  return <span className={`n7-kartu ${cls} ${kecil ? 'kecil' : ''}`} style={angka ? { background: warnaAngka(Number(k)) } : undefined}>{teks}</span>;
}

export function RNekat7({ view: v, names, me, canAct, acted, act, replay }: RenderProps) {
  const pm: any[] = v.pemain ?? [];
  const bisa = canAct && !replay && me != null;
  const saya = me != null ? pm[me] : null;
  const pilihSasaran = bisa && v.fase === 'sasaran' && v.sasaran_dari === me;
  const sah = new Set<number>(v.sasaran_sah ?? []);
  const pemimpin = Math.max(0, ...pm.map((p) => p.total));
  const lalu = (v.riwayat ?? []).at(-1);
  const dari = v.sasaran_dari != null ? names[v.sasaran_dari] : null;

  return (
    <div className="game-grid n7">
      <div className="panel n7-main">
        <div className="row n7-head">
          <b>Ronde {v.ronde}</b>
          <span className="tag-mini">putaran {Math.max(1, v.putaran)}</span>
          <span className="tag-mini">pembagi {names[v.pembagi]}</span>
          <span className="tag-mini">target {v.target}</span>
          <span className="spacer" />
          <span className="hint">🂠 dek {v.sisa_dek} · buang {v.buang}</span>
        </div>

        {v.fase === 'putaran' && me != null && saya && (
          saya.status === 'aktif' ? (
            <>
              <TurnNote canAct={bisa} acted={acted} replay={replay} me={me}>Ambil kartu lagi, atau berhenti dan amankan poinmu?</TurnNote>
              <div className="n7-pilih">
                <button type="button" className="btn primary big n7-ambil" disabled={!bisa} onClick={() => act('ambil')}>🎴 Ambil</button>
                <button type="button" className="btn big n7-stop" disabled={!bisa} onClick={() => act('berhenti')}>✋ Berhenti ({saya.poin_ronde})</button>
              </div>
              {v.peluang && <p className="hint n7-peluang">Peluang hangus kartu berikutnya: <b>{Math.round(v.peluang[me] * 100)}%</b></p>}
            </>
          ) : (
            <p className="hint">Kamu {STATUS[saya.status] ?? saya.status} di ronde ini. Menunggu pemain lain…</p>
          )
        )}
        {v.fase === 'sasaran' && (
          <div className={`n7-sasaran ${pilihSasaran ? 'go' : ''}`}>
            {pilihSasaran
              ? <>Kamu mendapat <b>{NAMA_AKSI[v.jenis_aksi]}</b>. Pilih sasarannya (klik kartu pemain){v.jenis_aksi === 'nyawa' ? ': berikan ke pemain lain yang belum punya.' : '.'}</>
              : <>{dari} memilih sasaran <b>{NAMA_AKSI[v.jenis_aksi]}</b>…</>}
          </div>
        )}
        {v.fase === 'selesai' && <p className="hint">Game selesai.</p>}

        <div className="n7-pemain">
          {pm.map((p, i) => {
            const bisaKlik = pilihSasaran && sah.has(i);
            const isi = (
              <>
                <div className="n7-atas">
                  <span className="n7-nama" style={{ ['--c' as string]: seatColor(i) }}>{p.nama}{i === me ? ' (kamu)' : ''}</span>
                  <span className={`n7-status st-${p.status}`}>{STATUS[p.status] ?? p.status}</span>
                  {p.nyawa && <span title="Nyawa Kedua">💚</span>}
                  <span className="spacer" />
                  <b className="n7-poin">{p.poin_ronde}</b>
                </div>
                <div className="n7-kartu-baris">
                  {p.angka.map((a: number) => <KartuN7 key={`a${a}`} k={String(a)} />)}
                  {p.ubah.map((u: string) => <KartuN7 key={u} k={u} />)}
                  {p.kembar && <span className="n7-kembar"><KartuN7 k={p.kembar} /></span>}
                  {!p.angka.length && !p.ubah.length && !p.kembar && <span className="hint">—</span>}
                </div>
                <div className="n7-total">
                  <i style={{ width: `${Math.min(100, (p.total / Math.max(1, v.target)) * 100)}%`, background: seatColor(i) }} />
                  <span>{p.total}{p.total === pemimpin && pemimpin > 0 ? ' 👑' : ''}{v.peluang && p.status === 'aktif' ? ` · ${Math.round(v.peluang[i] * 100)}%` : ''}</span>
                </div>
              </>
            );
            const cls = `n7-p st-${p.status} ${i === me ? 'me' : ''} ${bisaKlik ? 'klik' : ''} ${v.sasaran_dari === i ? 'pegang' : ''}`;
            return bisaKlik
              ? <button key={i} type="button" className={cls} onClick={() => act({ sasaran: i })} aria-label={`Sasaran: ${p.nama}`}>{isi}</button>
              : <div key={i} className={cls}>{isi}</div>;
          })}
        </div>
      </div>

      <div className="side-stack">
        {lalu && (
          <div className="panel">
            <h3>Ronde {lalu.ronde}</h3>
            <ol className="hist small">
              {pm.map((p, i) => ({ i, nama: p.nama, poin: lalu.poin[i], st: lalu.status?.[i] }))
                .sort((a, b) => b.poin - a.poin)
                .map((r) => <li key={r.i}>{r.nama}: <b>+{r.poin}</b>{r.st === 'hangus' ? ' 💥' : r.st === 'tujuh' ? ' 🌟' : ''}</li>)}
            </ol>
          </div>
        )}
        <div className="panel">
          <h3>Sisa di dek</h3>
          <div className="n7-sisa">
            {Object.entries(v.sisa_angka ?? {}).map(([k, x]) => (
              <span key={k} className={`n7-sisa-k ${Number(x) === 0 ? 'habis' : ''}`}><KartuN7 k={k} kecil /><small>{String(x)}</small></span>
            ))}
          </div>
          <p className="hint">Angka 0–12: jumlah salinan = nilainya. Kembar = hangus, 7 angka berbeda = +{v.bonus7}.</p>
        </div>
      </div>
    </div>
  );
}

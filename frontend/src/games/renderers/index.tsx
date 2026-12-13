import { useState, type ComponentType } from 'react';
import { TurnNote, type RenderProps } from './common';
import { REvolusi } from './evolusi';
import { RKapal } from './kapal';
import { RKartu } from './kartu';
import { RLabirin } from './labirin';
import { RMonopoli } from './monopoli';
import { RPoker } from './poker';
import { RRobot } from './robot';
import { RSatu } from './satu';
import { RBlotto, RDuaPertiga, RFarol, RKasDesa, RLelang, RSuit } from './simple';
import { RTycoon } from './tycoon';
import { RWordle } from './wordle';
import { RDomino } from './domino';
import { RUlar } from './ular';
import { RTembak } from './tembak';
import { RHitungUang } from './hitunguang';
import { RTebakGambar } from './tebakgambar';
import { RRobotTarung } from './robottarung';
import { RSusun } from './susun';
import { RTirai, rupiah } from './tirai';
import { RDadu } from './dadu';
import { RKudeta } from './kudeta';
import { RSandi } from './sandi';
import { RLauk } from './lauk';
import { RPagar } from './pagar';
import { RDewan } from './dewan';
import { RBlok } from './blok';
import { RSaham } from './saham';
import { RRempah } from './rempah';
import { RDiplomasi } from './diplomasi';
import { RRasaWaktu } from './rasawaktu';
import { RUndercover } from './undercover';
import { RNekat7 } from './nekat7';
import { RLudo } from './ludo';
import { RCoret } from './coret';
import { RTebakCoretan } from './tebakcoretan';
import { RRel } from './rel';
import { RBalok } from './balok';
import { RTitik } from './titik';
import { RCatur } from './catur';
import { RCongklak } from './congklak';
import { RKetik } from './ketik';
import { RUbin } from './ubin';
import { RKuis } from './kuis';
import { RFrekuensi } from './frekuensi';
import { RPinang } from './pinang';
import { RSehati } from './sehati';
import { RRemi, tulis as tulisKartu } from './remi';
import { RSerigala } from './serigala';
import { RArus } from './arus';
import { RBom } from './bom';

export type { RenderProps } from './common';

/** Tampilan cadangan untuk game yang belum punya renderer khusus. */
function RGeneric({ view, canAct, acted, act, replay, me }: RenderProps) {
  const [raw, setRaw] = useState('');
  return (
    <div className="panel">
      <TurnNote canAct={canAct} acted={acted} replay={replay} me={me} />
      {canAct && (
        <div className="row">
          <input className="input" value={raw} onChange={(e) => setRaw(e.target.value)} placeholder='Aksi (JSON), misalnya "datang" atau [1, 2]' />
          <button type="button" className="btn primary" onClick={() => {
            try {
              act(JSON.parse(raw));
            } catch {
              act(raw);
            }
          }}>Kirim</button>
        </div>
      )}
      <pre className="code-preview">{JSON.stringify(view, null, 2)}</pre>
    </div>
  );
}

const RENDERERS: Record<string, ComponentType<RenderProps>> = {
  suit: RSuit,
  poker: RPoker,
  kapal: RKapal,
  robot: RRobot,
  kartu: RKartu,
  tycoon: RTycoon,
  lelang: RLelang,
  blotto: RBlotto,
  kasdesa: RKasDesa,
  duapertiga: RDuaPertiga,
  farol: RFarol,
  wordle: RWordle,
  labirin: RLabirin,
  satu: RSatu,
  evolusi: REvolusi,
  monopoli: RMonopoli,
  domino: RDomino,
  ular: RUlar,
  tembak: RTembak,
  hitunguang: RHitungUang,
  tebakgambar: RTebakGambar,
  robottarung: RRobotTarung,
  susun: RSusun,
  undercover: RUndercover,
  tirai: RTirai,
  dadu: RDadu,
  kudeta: RKudeta,
  sandi: RSandi,
  lauk: RLauk,
  pagar: RPagar,
  dewan: RDewan,
  blok: RBlok,
  saham: RSaham,
  rempah: RRempah,
  diplomasi: RDiplomasi,
  rasawaktu: RRasaWaktu,
  nekat7: RNekat7,
  ludo: RLudo,
  coret: RCoret,
  tebakcoretan: RTebakCoretan,
  bom: RBom,
  arus: RArus,
  serigala: RSerigala,
  remi: RRemi,
  sehati: RSehati,
  pinang: RPinang,
  frekuensi: RFrekuensi,
  kuis: RKuis,
  ubin: RUbin,
  ketik: RKetik,
  congklak: RCongklak,
  catur: RCatur,
  titik: RTitik,
  balok: RBalok,
  rel: RRel,
};

export function rendererFor(gid: string): ComponentType<RenderProps> {
  return RENDERERS[gid] ?? RGeneric;
}

const fmtN = (n: number) => (Number.isFinite(n) ? n.toLocaleString('id-ID', { maximumFractionDigits: 2 }) : String(n));

const KATA: Record<string, string> = {
  tutup: 'tutup lapak', datang: 'datang', rumah: 'di rumah', pasar: '🎡 Pasar Malam', konser: '🎤 Konser', bazar: '🍢 Bazar Kuliner', batu: '✊ BATU', gunting: '✌️ GUNTING', kertas: '✋ KERTAS',
  ambil: '🎴 ambil', berhenti: '✋ berhenti', lempar: '🎲 lempar dadu',
  diam: 'diam', atas: 'jalan ↑', bawah: 'jalan ↓', kiri: 'jalan ←', kanan: 'jalan →',
};

/** Teks singkat untuk jawaban yang sudah dikirim (ditampilkan sebagai "Jawabanmu: …"). */
export function describeAction(a: any): string {
  if (a == null) return '–';
  if (typeof a === 'number') return fmtN(a);
  if (typeof a === 'string') {
    if (a.startsWith('tembak_')) return `tembak ${a.slice(7)}`;
    return KATA[a] ?? a;
  }
  if (Array.isArray(a)) {
    if (a.every((x) => typeof x === 'number')) return a.join(' · ');
    return 'susunan dikirim';
  }
  if (typeof a === 'object') {
    if (a.produk) return `${a.produk.replace('_', ' ')} ×${a.jumlah} @Rp${Number(a.harga).toLocaleString('id-ID')}${a.iklan ? ` + iklan Rp${Number(a.iklan).toLocaleString('id-ID')}` : ''}`;
    if (a.aksi) return a.aksi === 'raise' ? `raise ke ${fmtN(a.ke)}` : a.aksi;
    if (a.susun) return 'susunan armada';
    if (a.tembak) return `tembak (${a.tembak[0]},${a.tembak[1]})`;
    if (a.sonar) return `sonar (${a.sonar[0]},${a.sonar[1]})`;
    if (a.tempat) return a.tempat;
    if ('tawar' in a) return `tawar ${a.tawar[0]}× angka ${a.tawar[1]}`;
    if ('sandi' in a) return `sandi “${a.sandi}” ${a.jumlah}`;
    if ('ambil' in a) return 'kartu diambil';
    if ('jalan' in a) return `melangkah ke (${a.jalan[0] + 1},${a.jalan[1] + 1})`;
    if ('pagar' in a) return `pagar ${a.pagar[2] === 'h' ? 'mendatar' : 'tegak'}`;
    if ('wakil' in a) return 'calon wakil dipilih';
    if ('sasaran' in a) return 'sasaran dipilih';
    if ('gambar' in a) return 'gambar dikirim';
    if ('ops_dari' in a) return 'coretan';
    if ('suka' in a) return `${(a.suka ?? []).length} ❤️ dikirim`;
    if ('potong' in a && 'nilai' in a) return `potong: ${a.nilai}`;
    if (Array.isArray(a.keluar)) return `keluar ${a.keluar.length} kartu`;
    if (a.siap === true) return 'siap';
    if (a.taruh === true) return 'taruh';
    if (typeof a.langkah === 'string' && /^[a-h][1-8][a-h][1-8][qrbn]?$/.test(a.langkah)) return `langkah ${a.langkah}${a.remis === 'tawar' ? ' + tawar remis' : ''}`;
    if (a.remis === 'tawar' || a.remis === 'terima' || a.remis === 'tolak') return `${a.remis} remis`;
    if (a.menyerah === true) return 'menyerah';
    if (typeof a.klaim === 'number' && a.bayar) return `klaim jalur ${a.klaim} (${Object.entries(a.bayar).map(([w, n]) => `${n} ${w}`).join(', ')})`;
    if (a.ambil === 'tumpukan') return 'ambil kartu tumpukan';
    if (typeof a.ambil === 'number' && Object.keys(a).length === 1) return `ambil kartu terbuka ${a.ambil + 1}`;
    if (Array.isArray(a.simpan)) return `simpan ${a.simpan.length} tiket`;
    if ('titik' in a && Object.keys(a).length === 1) return a.titik ? `pin ${a.titik[0]}, ${a.titik[1]}` : 'tidak menaruh pin';
    if (typeof a.lubang === 'number' && Object.keys(a).length === 1) return `lubang ${a.lubang + 1}`;
    if (typeof a.maju === 'number' && 'ms' in a) return `${a.maju} huruf`;
    if (typeof a.selesai === 'number' && 'ketik' in a) return 'selesai mengetik';
    if ('dari' in a && 'warna' in a && 'ke' in a) return `ambil ubin → ${a.ke === 'lantai' ? 'lantai' : `baris ${Number(a.ke) + 1}`}`;
    if ('jawab' in a && 'ms' in a) return a.jawab == null ? 'tidak menjawab' : `pilihan ${['▲', '◆', '●', '■'][a.jawab] ?? a.jawab}`;
    if (typeof a.geser === 'number' && Object.keys(a).length === 1) return `jarum ${a.geser}`;
    if (a.kunci === true && Object.keys(a).length === 1) return 'kunci';
    if ('arah' in a && (a.arah === 'kiri' || a.arah === 'kanan' || a.arah === null) && Object.keys(a).length === 1) return a.arah ?? 'tidak menebak';
    if (typeof a.petunjuk === 'string') return `petunjuk “${a.petunjuk}”`;
    if (Array.isArray(a.pilih) && a.pilih.every((x: unknown) => typeof x === 'number') && a.pilih.length <= 2 && Object.keys(a).length === 1) return `panjat ${a.pilih.join(' + ')}`;
    if (a.berhenti === true) return 'berhenti';
    if (a.lanjut === true) return 'lanjut';
    if (a.lempar === true) return 'lempar dadu';
    if (a.fokus === true) return '✋ fokus';
    if (typeof a.bintang === 'boolean') return a.bintang ? '⭐ setuju bintang' : 'tolak bintang';
    if (a.tidur === true || 'intip' in a || 'lihat_pemain' in a || 'lihat_tengah' in a || 'curi' in a || ('tengah' in a && typeof a.tengah === 'number') || ('tukar' in a && Object.keys(a).length === 1)) return 'aksi malam';
    if (a.lewat === true) return 'lewat';
    if (typeof a.main === 'string' && a.main.length === 2) return 'main kartu';
    if ('sendiri' in a) return `potong sendiri ${a.sendiri}`;
    if ('jawab' in a) return a.jawab ? `“${a.jawab}”` : '(kosong)';
    if ('gerak' in a) return `jalankan bidak ${Number(a.gerak) + 1}`;
    if ('keping' in a) return `keping ${a.keping} dipasang`;
    if ('petak' in a) return `petak ${Array.isArray(a.petak) ? `${a.petak[1] + 1}${'ABCDEFGHI'[a.petak[0]]}` : a.petak}`;
    if ('beli' in a) return Object.keys(a.beli ?? {}).length ? 'beli saham' : 'tidak membeli';
    if ('jual' in a) return `jual ${a.jual}, tukar ${a.tukar}`;
    if ('stop' in a && Object.keys(a).length === 1) return a.stop == null ? 'menyerah' : `berhenti di ${fmtN(a.stop / 1000)} dtk`;
    if (a.mulai === true && Object.keys(a).length === 1) return 'mulai menghitung';
    if ('rekam' in a && Object.keys(a).length === 1) return a.rekam == null ? 'rekaman acak' : `rekaman ${fmtN(a.rekam / 1000)} dtk`;
    if ('target' in a && Object.keys(a).length === 1) return a.target == null ? 'target diacak' : `target ${fmtN(a.target > 100 ? a.target / 1000 : a.target)} dtk`;
    if ('perintah' in a) {
      const n = Array.isArray(a.perintah) ? a.perintah.length : Object.keys(a.perintah ?? {}).length;
      return n ? `${n} perintah dikirim` : 'semua unit bertahan';
    }
    if ('bangun' in a && Array.isArray(a.bangun)) return a.bangun.length ? `bangun ${a.bangun.map((x: string[]) => x.join(' ')).join(', ')}` : 'tidak membangun';
    if ('bubar' in a) return `bubarkan ${(a.bubar ?? []).join(', ')}`;
    if ('bangun' in a) return `bangun ${a.bangun}`;
    if ('desa' in a) return 'desa dipasang';
    if ('rampok' in a) return 'perampok dipindah';
    if ('bank' in a) return `tukar bank ${a.bank.beri} → ${a.bank.minta}`;
    if ('tawar' in a) return 'tawaran dikirim';
    if ('kartu' in a) return `kartu ${a.kartu}`;
    if ('blok' in a) return `blok (${a.blok})`;
    if ('buang' in a) return 'buang kartu';
    if ('simpan' in a) return 'simpan kartu';
    if ('petunjuk' in a) return a.petunjuk ? `petunjuk “${a.petunjuk}”` : 'selesai memberi petunjuk';
    if ('tebak' in a) return `tebakan “${a.tebak}”`;
    if ('tirai' in a) return `tirai ${'ABCDEFGH'[a.tirai] ?? a.tirai}`;
    if ('super' in a) return a.super == null ? 'simpan hadiah' : `Super Deal tirai ${a.super + 1}`;
    if ('pilih' in a) return a.pilih == null ? 'tidak memilih' : typeof a.pilih === 'string' ? ({ tetap: 'tetap di tirai', amplop: 'ambil amplop', kotak: 'kotak misteri' } as Record<string, string>)[a.pilih] ?? a.pilih : 'suara terkirim';
    if ('sanksi' in a || 'denda' in a || 'usir' in a) {
      const d = Object.entries(a.denda ?? {}).filter(([, x]) => Number(x) > 0).map(([n, x]) => `${n} ${x}`);
      const parts = [d.length ? `denda ${d.join(', ')}` : 'tanpa denda'];
      if (a.usir) parts.push(`usir ${a.usir}`);
      return parts.join(' · ');
    }
  }
  return JSON.stringify(a);
}

/** Teks singkat untuk satu kejadian (log live & replay). */
export function describeEvent(e: any): string | null {
  switch (e?.jenis) {
    case 'waktu_habis': {
      const parts: string[] = [];
      if (e.otomatis?.length) parts.push(`pilihan terakhir ${e.otomatis.join(', ')} dikirim otomatis`);
      if (e.pemain?.length) parts.push(`${e.pemain.join(', ')} memakai aksi bawaan`);
      return parts.length ? `⏰ Waktu habis: ${parts.join(' · ')}` : null;
    }
    case 'ronde':
      if (e.target != null && e.rata != null) {
        const ac = e.acuan === 'median' ? `median ${fmtN(e.median)}` : `rata ${fmtN(e.rata)}`;
        const f = e.faktor != null ? ` × ${fmtN(e.faktor)}` : '';
        const g = e.gugur?.length ? ` · gugur: ${e.gugur.join(', ')}` : '';
        const pts = Object.entries(e.poin ?? {});
        const p = pts.length > 1 ? ` (${pts.sort((x: any, y: any) => y[1] - x[1]).map(([n, x]) => `${n} +${x}`).join(', ')})` : '';
        return `Ronde ${e.ronde}: ${ac}${f} → target ${fmtN(e.target)}, menang ${e.pemenang.join(', ') || '–'}${p}${g}`;
      }
      if (e.bagian != null) {
        const t = e.target ? (e.tercapai ? ` · ✅ target ${e.target} tercapai, bonus +${e.bonus}` : ` · ❌ target ${e.target} gagal`) : '';
        return `Ronde ${e.ronde}: kas ${e.total}, tiap orang +${fmtN(e.bagian)}${t}`;
      }
      if (e.penguasa) {
        const pts = Object.entries(e.poin ?? {}).sort((x: any, y: any) => y[1] - x[1]).map(([n, x]) => `${n} +${fmtN(Number(x))}`).join(', ');
        return `Ronde ${e.ronde}: ${pts || 'selesai'}`;
      }
      if (e.jumlah) return `Ronde ${e.ronde}: batu ${e.jumlah.batu}, gunting ${e.jumlah.gunting}, kertas ${e.jumlah.kertas}${e.gugur?.length ? ` · gugur ${e.gugur.join(', ')}` : ''}`;
      return `Ronde ${e.ronde}`;
    case 'malam': {
      const sp = e.spesial === 'festival' ? ' 🎉' : e.spesial === 'hujan' ? ' 🌧️' : '';
      if (e.tempat?.length > 1) return `Malam ${e.malam}${sp}: ${e.tempat.map((t: any) => `${t.nama} ${t.jumlah ?? '?'}/${t.kapasitas ?? '?'} ${t.ramai ? 'sumpek' : 'nyaman'}`).join(' · ')}`;
      return `Malam ${e.malam}${sp}: ${e.jumlah ?? '?'} datang, kapasitas ${e.kapasitas ?? '?'} (${e.ramai ? 'sumpek' : 'nyaman'})`;
    }
    case 'sanksi': {
      const d = Object.entries(e.denda ?? {}).map(([a, t]: [string, any]) => `${a}→${Object.keys(t).join('/')}`);
      return `⚖️ Sanksi ronde ${e.ronde}: ${d.length ? `denda ${d.join(', ')}` : 'tanpa denda'}${e.diusir?.length ? ` · diusir ${e.diusir.join(', ')}` : ''}`;
    }
    case 'bencana': return `🌊 Banjir! Target kas gagal 2 ronde berturut-turut, semua kehilangan tabungan`;
    case 'dividen': {
      const b = Object.entries(e.bayar ?? {}).filter(([, x]) => Number(x) > 0).map(([n, x]) => `${n} +${x}`);
      return `💰 Dividen ${e.persen}% setelah ronde ${e.ronde}: ${b.join(', ') || 'belum ada yang dapat'}`;
    }
    case 'lelang': return e.pemenang ? `${e.nama} (${e.nilai}) → ${e.pemenang} seharga ${e.harga}` : `${e.nama}: ${e.hangus ? 'seri, hangus' : 'tidak laku'}`;
    case 'hari': return `Hari ${e.hari} (${e.cuaca}) selesai`;
    case 'tangan_baru': return `Tangan #${e.no}: dealer ${e.dealer}, blind ${e.sb}/${e.bb}`;
    case 'aksi': return `${e.pemain}: ${e.aksi}${e.jumlah ? ` ${fmtN(e.jumlah)}` : ''}`;
    case 'jalan': return `${e.jalan.toUpperCase()}: ${e.kartu.join(' ')}`;
    case 'kembali': return `${e.jumlah} chip dikembalikan ke ${e.pemain}`;
    case 'tangan_selesai': {
      const w = Object.entries(e.menang).map(([n, x]) => `${n} +${fmtN(Number(x))}`).join(', ');
      return `Tangan #${e.no} selesai: ${w}${e.tersingkir?.length ? ` · tersingkir ${e.tersingkir.join(', ')}` : ''}`;
    }
    case 'susun': return `${e.pemain.join(', ')} selesai menyusun armada`;
    case 'mulai_tembak': return `Perang dimulai! ${e.pertama} menembak duluan`;
    case 'sonar': return `📡 ${e.penembak} memakai sonar di (${e.sonar[0]},${e.sonar[1]}): ${e.jumlah} petak kapal`;
    case 'lewati': return `⏭️ Giliran ${e.pemain} dilewati (kena ranjau)`;
    case 'tembak':
      if (e.nomor != null) {
        if (e.sandera) return e.tahan ? `🧍 ${e.pemain} menahan tembakan ke sandera (+10)` : `😱 ${e.pemain} menembak sandera! (−30)`;
        if (e.meleset || !e.cincin) return e.ms == null ? null : `🎯 ${e.pemain} meleset${e.catatan ? ` (${e.catatan})` : ''}`;
        return `🎯 ${e.pemain}: cincin ${e.cincin} dalam ${e.ms} ms → +${e.poin}`;
      }
      if (e.hasil === 'ranjau') return `💥 ${e.penembak} menembak ranjau di (${e.baris},${e.kolom})! Giliran berikutnya dilewati`;
      if (e.hasil) return `${e.penembak} → (${e.baris},${e.kolom}): ${e.hasil}${e.ukuran ? ` kapal ${e.ukuran}` : ''}`;
      return `${e.pemain} menembak ${e.arah}${e.kena ? `, kena ${e.kena}` : ''}`;
    case 'hancur': return e.badai ? `💥 ${e.pemain} hancur ditelan badai` : `💥 ${e.pemain} hancur (oleh ${e.oleh.join(', ')})`;
    case 'kristal': return `◆ ${e.pemain} mengambil kristal`;
    case 'powerup': return `${({ senjata: '⚡', perisai: '🛡️', nyawa: '❤️' } as Record<string, string>)[e.powerup] ?? '?'} ${e.pemain} mengambil power-up ${e.powerup}`;
    case 'perisai': return `🛡️ Perisai ${e.pemain} menahan tembakan ${e.oleh?.join(', ') ?? ''}`;
    case 'badai': return `🌀 ${e.pemain} terkena badai di luar zona (−1 nyawa)`;
    case 'zona': return `🌀 Zona aman menyempit: baris/kolom ${e.zona[0]}–${e.zona[1]}`;
    case 'bangkit': return e.pemilik ? `🌱 Spesies ${e.pemilik} muncul lagi di sarangnya` : `${e.pemain} bangkit lagi`;
    case 'mulai':
      if (e.ronde != null && !e.desain) return `🔔 Ronde ${e.ronde}: TARUNG!`;
      return e.desain ? `🧬 Desain: ${Object.entries(e.desain).map(([n, d]: [string, any]) => `${n} 👁️${d.pandangan} 🐾${d.kelincahan} 🦣${d.ukuran}`).join(' · ')}` : null;
    case 'lahir': return `🍼 ${e.pemilik}: ${e.nama} lahir dari ${e.induk}${e.mutasi ? ` (mutasi ${e.mutasi.sifat} ${e.mutasi.ubah > 0 ? '+1' : '−1'})` : ''}`;
    case 'mati': return e.sebab === 'dimangsa' ? null : `💀 ${e.nama} milik ${e.pemilik} mati ${e.sebab === 'lapar' ? 'kelaparan' : 'karena jebakan'}`;
    case 'mangsa': return `🦷 ${e.nama} (${e.pemilik}) memangsa ${e.korban} (${e.korban_pemilik})`;
    case 'pasang': return `${e.rintangan === 'batu' ? '🪨' : '🌵'} ${e.pemilik} memasang ${e.rintangan}`;
    case 'punah': return `☠️ Spesies ${e.pemilik} punah!`;
    case 'akhir': return `🏁 Selesai. Bertahan: ${Object.entries(e.hidup ?? {}).map(([n, x]) => `${n} ${x}`).join(', ')}`;
    case 'kemajuan': return `${e.pemain}: lantai ${e.lantai}, ${e.fase} (skor ${e.skor})`;
    case 'tebak': {
      if (e.tebakan != null) {
        if (e.benar) return `🎉 ${e.pemain} menebak "${e.tebakan}" — BENAR! Gambarnya ${e.gambar?.emoji ?? ''} ${e.gambar?.nama ?? ''} (+${e.poin})`;
        return e.kalah ? `💀 ${e.pemain} menebak "${e.tebakan}" — salah, kesempatan habis. Gambarnya ${e.gambar?.emoji ?? ''} ${e.gambar?.nama ?? ''}`
          : `❌ ${e.pemain} menebak "${e.tebakan}" — salah (sisa ${e.sisa} kesempatan)`;
      }
      if (e.lewat) return `${e.pemain}: baris ${e.baris} hangus`;
      const kotak = e.warna ? [...e.warna].map((c: string) => (c === 'H' ? '🟩' : c === 'K' ? '🟨' : c === '?' ? '❔' : '⬜')).join('') : '▫️▫️▫️▫️▫️';
      return `${e.pemain} menebak ${e.kata ? e.kata.toUpperCase() : '•••••'} ${kotak}${e.bantu ? ' (+1 huruf hijau baru)' : ''}`;
    }
    case 'benar': return `🎉 ${e.pemain} menebak benar di baris ${e.baris} (urutan ke-${e.urutan}, +${e.poin})`;
    case 'lewat': return e.ujung !== undefined ? `${e.pemain} lewat${e.ujung ? ` (ujung ${e.ujung[0]} | ${e.ujung[1]})` : ''}${e.denda ? `, denda −${e.denda}` : ''}` : `${e.pemain} melewati giliran`;
    case 'kata': {
      const jw = e.jawaban ? e.jawaban.toUpperCase() : Object.entries(e.jawaban_pemain ?? {}).map(([n, w]) => `${n}: ${String(w).toUpperCase()}`).join(', ');
      const m = Object.entries(e.hasil ?? {}).filter(([, h]: [string, any]) => h.menang).map(([n, h]: [string, any]) => `${n} +${h.poin}`);
      return `📖 Kata ${e.ronde}: ${jw} · ${m.length ? m.join(', ') : 'tidak ada yang menebak'}`;
    }
    case 'gerak': return null;
    case 'finis': return `🏁 ${e.pemain} keluar dari labirin! Urutan ke-${e.urutan} (+${e.poin}, ${e.langkah} langkah)`;
    case 'koin': return `🪙 ${e.pemain} mengambil koin`;
    case 'jebakan':
      if (e.rusak != null) return `${e.duri_milik ? '🌵' : '🕳️'} ${e.nama} milik ${e.pemilik} menginjak ${e.duri_milik ? `duri ${e.duri_milik}` : 'jebakan'} (−${e.rusak} HP)`;
      return `🕳️ ${e.pemain} terjebak di (${e.posisi[0]},${e.posisi[1]})! −${e.hukuman} jatah langkah`;
    case 'portal': return `🌀 ${e.pemain} masuk portal`;
    case 'tanda': return `📍 ${e.pemain} memberi tanda ${e.simbol} di (${e.posisi[0]},${e.posisi[1]})`;
    case 'tali': return e.habis ? `🧵 Tali ${e.pemain} habis` : `🧵 ${e.pemain} ${e.aktif ? 'menyalakan' : 'mematikan'} tali`;
    case 'suar': return `🔦 ${e.pemain} menyalakan suar`;
    case 'labirin': return `🧭 Labirin ${e.ronde} selesai: ${e.urutan.length ? e.urutan.map((n: string, k: number) => `#${k + 1} ${n}`).join(', ') : 'tidak ada yang keluar'} (jalur terpendek ${e.jalur_terpendek})`;
    case 'main': {
      if (!e.kartu) return null;
      const k = e.kartu;
      const ikon: Record<string, string> = { merah: '🟥', kuning: '🟨', hijau: '🟩', biru: '🟦', liar: '🌈' };
      return `${e.pemain} main ${ikon[k.warna] ?? ''}${k.teks}${k.warna === 'liar' ? ` → ${ikon[e.warna] ?? e.warna}` : ''}${e.target ? ` ke ${e.target}` : ''} (sisa ${e.sisa})`;
    }
    case 'ambil':
      if (e.sisa_tumpukan != null) return `${e.pemain} ${e.bom ? 'kena bom, ' : ''}mengambil kartu dari tumpukan (sisa ${e.sisa_tumpukan})`;
      return e.kena ? `${e.pemain} kena ${e.kena}: ambil ${e.jumlah ?? '?'} kartu` : `${e.pemain} mengambil ${e.jumlah ?? 'beberapa'} kartu${e.tumpukan ? ' (tumpukan)' : ''}`;
    case 'teriak': return `📢 ${e.pemain}: SATU!`;
    case 'lupa_satu': return `😅 ${e.pemain} lupa teriak SATU! Tarik ${e.jumlah} kartu`;
    case 'dilewati': return `⊘ ${e.pemain} dilewati`;
    case 'balik': return `⇄ Arah berbalik`;
    case 'tukar': return `🔄 ${e.pemain} bertukar kartu dengan ${e.dengan}${e.kartu ? ` (${e.kartu})` : ''}`;
    case 'putar': return `🌀 Semua kartu di tangan berpindah ke pemain berikutnya${e.kartu ? ` (${e.kartu})` : ''}`;
    case 'efek_tarik': return `✨ ${e.kartu}: ${e.pemain} menarik ${e.jumlah ?? 'beberapa'} kartu`;
    case 'efek_lewati': return `✨ ${e.kartu}: ${e.jumlah} pemain berikutnya dilewati`;
    case 'efek_lagi': return `✨ ${e.kartu}: ${e.pemain} main lagi`;
    case 'efek_warna': return `✨ ${e.kartu}: warna jadi ${e.warna}`;
    case 'efek_buang': return `✨ ${e.kartu}: ${e.pemain} membuang ${e.jumlah} kartu`;
    case 'efek_beri': return `✨ ${e.kartu}: ${e.dari} memberi ${e.jumlah} kartu ke ${e.ke}`;
    case 'efek_poin': return `✨ ${e.kartu}: ${e.pemain} ${e.poin >= 0 ? '+' : ''}${e.poin} poin`;
    case 'efek_pesan': return `💬 ${e.kartu}: ${e.teks}`;
    case 'efek_gagal': return `⚠️ Kartu ${e.kartu} error (tanpa efek): ${e.pesan}`;
    case 'menang_ronde': return `🏆 Ronde ${e.ronde}: ${e.pemenang} habis kartu, +${e.poin} poin`;
    case 'lempar': return `🎲 ${e.pemain} melempar ${e.dadu[0]} + ${e.dadu[1]}${e.dadu[0] === e.dadu[1] ? ' (kembar!)' : ''}`;
    case 'gaji': return `🏁 ${e.pemain} lewat Mulai, terima ${e.jumlah}`;
    case 'beli': return `🏷️ ${e.pemain} membeli ${e.nama} (${e.harga})`;
    case 'tolak_beli': return `${e.pemain} tidak membeli ${e.nama}`;
    case 'tawar_beli': return null;
    case 'sewa': return `💸 ${e.pemain} bayar sewa ${e.jumlah} ke ${e.ke} (${e.nama})`;
    case 'pajak': return `🧾 ${e.pemain} bayar ${e.nama} ${e.jumlah}`;
    case 'kartu': return `🃏 ${e.pemain} (${e.dek}): ${e.teks}`;
    case 'penjara': return `🚔 ${e.pemain} masuk penjara (${e.sebab})`;
    case 'keluar_penjara': return `🔓 ${e.pemain} keluar penjara (${e.cara})`;
    case 'lelang_hasil': return e.pemenang ? `🔨 Lelang ${e.nama}: ${e.pemenang} menang dengan ${e.harga}` : `🔨 Lelang ${e.nama}: tidak ada yang menawar`;
    case 'tawar': return `🤝 ${e.dari} menawarkan tukar-menukar ke ${e.ke}`;
    case 'tukar_diterima': return `🤝 ${e.ke} menerima tawaran ${e.dari}`;
    case 'tukar_ditolak': return `🙅 ${e.ke} menolak tawaran ${e.dari}`;
    case 'bangun': return `🏗️ ${e.pemain} membangun di ${e.nama} (${e.rumah === 5 ? 'hotel' : `${e.rumah} rumah`})`;
    case 'jual_rumah': return `${e.pemain} menjual rumah di ${e.nama}`;
    case 'gadai': return `🏦 ${e.pemain} menggadai ${e.nama}`;
    case 'tebus': return `🏦 ${e.pemain} menebus ${e.nama}`;
    case 'likuidasi': return `⚠️ ${e.pemain} kekurangan uang: ${e.rumah_dijual ? `${e.rumah_dijual} rumah dijual` : ''}${e.digadai?.length ? ` ${e.digadai.join(', ')} digadai` : ''}`;
    case 'bangkrut': return `💀 ${e.pemain} bangkrut${e.ke ? `, hartanya ke ${e.ke}` : ''}`;
    case 'jackpot': return `🅿️ ${e.pemain} dapat jackpot Parkir Bebas ${e.jumlah}`;
    case 'giliran': return null;
    case 'tempel': return `${e.pemain} menempel ${e.kartu[0]}-${e.kartu[1]} di ${e.sisi} → ujung ${e.ujung[0]} | ${e.ujung[1]}${e.sisa <= 1 ? ` (sisa ${e.sisa} kartu!)` : ''}`;
    case 'bom': return e.ambil ? `💣 ${e.pemain} menempel 0-0: ${e.korban} wajib ambil ${e.ambil} kartu` : `💣 ${e.pemain} menempel 0-0: ${e.korban} kena denda ${e.denda}`;
    case 'makan': return e.buah === 'apel' ? null : `${e.buah === 'emas' ? '⭐' : '🤢'} ${e.pemain} makan buah ${e.buah} (${e.poin > 0 ? '+' : ''}${e.poin})`;
    case 'tumbang': return `💥 ${e.pemain} tumbang${({ tepi: ' menabrak tepi', tembok: ' menabrak tembok', badan: '', adu_kepala: ' (adu kepala)' } as Record<string, string>)[e.sebab] ?? ''}${e.oleh ? ` — menabrak badan ${e.oleh} (+2 untuk ${e.oleh})` : ''}${e.keluar ? ', keluar dari ronde' : ''}`;
    case 'jawab':
      if (e.lewat) return `${e.pemain} menyerah untuk gepok ini`;
      return e.benar ? `💰 ${e.pemain} menghitung BENAR (urutan ke-${e.urutan}, +${e.poin})` : `❌ ${e.pemain} salah hitung (${e.poin})${e.habis ? ', kesempatan habis' : ''}`;
    case 'tanya': return `❓ ${e.pemain}: ${e.tanya}`;
    case 'dijawab': return `💬 Jawaban untuk ${e.pemain}: ${Object.entries(e.rangkum ?? {}).map(([w, k]) => `${String(w).replace('_', ' ')} ×${k}`).join(', ')}`;
    case 'habis_waktu': return `⌛ ${e.pemain} belum menebak — gambarnya ${e.gambar?.emoji ?? ''} ${e.gambar?.nama ?? ''}`;
    case 'ronde_selesai': {
      if (e.juri !== undefined) return `🤖 ${ringkasRobot(e)}`;
      if (e.cara) return `🏁 Ronde ${e.ronde}: ${e.pemenang} menang (${e.cara === 'habis' ? 'kartu habis' : 'meja buntu'})${e.kali > 1 ? ' ×2 tutup balak!' : ''}`;
      if (e.total != null) return `💰 Gepok ${e.ronde}: totalnya Rp${Number(e.total).toLocaleString('id-ID')}${e.urut?.length ? ` · tercepat ${e.urut.slice(0, 3).join(', ')}` : ' · tidak ada yang benar'}`;
      if (e.rata_ms) return `🎯 Ronde ${e.ronde} selesai: ${Object.entries(e.poin ?? {}).sort((a: any, b: any) => b[1] - a[1]).map(([n, p]) => `${n} ${p}`).join(', ')}`;
      return `🐍 Ronde ${e.ronde} selesai${e.terpanjang ? `, terpanjang ${e.terpanjang} (+5)` : ''}`;
    }
    // Robot Tarung (benturan/hantam kecil tidak dicatat supaya log tidak banjir; percikannya terlihat di arena)
    case 'siap': return e.nama_robot ? `🔧 ${e.pemain} siap dengan ${e.nama_robot}${e.bawaan ? ' (rakitan bawaan, waktu garasi habis)' : e.berat ? ` (${e.berat} kg)` : ''}` : null;
    // Susun
    case 'sn_pasang': return `🧩 ${e.pemain}: ${(e.deret ?? []).map((d: string) => (e.mode === 'kata' ? d.toUpperCase() : d)).join(', ')} +${e.skor}${e.bingo ? ' (semua keping!)' : ''}${e.misi ? ` · misi +${e.misi}` : ''}`;
    case 'sn_tukar': return `🔁 ${e.pemain} menukar ${e.jumlah} keping`;
    case 'sn_lewat': return `⏭ ${e.pemain} lewat`;
    case 'sn_tantang': return e.hasil === 'batal' ? `⚖️ ${e.pemain} menantang ${e.target}: ${(e.kata ?? []).join(', ').toUpperCase()} tidak sah, langkah dibatalkan` : `⚖️ ${e.pemain} menantang ${e.target}, tapi semua kata sah: ${e.pemain} kehilangan giliran`;
    case 'dd_tawar': return `🎲 ${e.pemain}: ada ${e.jumlah}× angka ${e.angka}`;
    case 'dd_buka': return `🎲 ${e.oleh} ${e.cara === 'bohong' ? `menuduh ${e.penawar} bohong` : 'bilang TEPAT'}: ada ${e.ada}× angka ${e.angka} (tawaran ${e.jumlah}) → ${Object.entries(e.ubah ?? {}).map(([n, d]) => `${n} ${Number(d) > 0 ? '+1' : Number(d) < 0 ? '−1' : '±0'}`).join(', ')}`;
    case 'dd_keluar': return `💀 ${e.pemain} kehabisan dadu`;
    case 'dd_akhir': return `🏆 ${e.pemenang} menang Dadu Bohong`;
    case 'sk_sandi': return `🗝️ Tim ${e.tim === 'merah' ? 'Merah' : 'Biru'}: sandi “${e.kata}” ${e.jumlah}`;
    case 'sk_buka': return `🔎 Tim ${e.tim === 'merah' ? 'Merah' : 'Biru'} membuka “${e.kata}”: ${({ merah: '🟥 Merah', biru: '🟦 Biru', netral: '⬜ netral', bom: '💣 BOM!' } as Record<string, string>)[e.warna] ?? e.warna}`;
    case 'sk_cukup': return `✋ Tim ${e.tim === 'merah' ? 'Merah' : 'Biru'} berhenti menebak`;
    case 'sk_lewat': return `⏭ Pemberi sandi Tim ${e.tim === 'merah' ? 'Merah' : 'Biru'} kehabisan waktu`;
    case 'sk_akhir': return `🏆 Tim ${e.tim === 'merah' ? 'Merah' : 'Biru'} menang${e.sebab === 'bom' ? ' (lawan kena BOM)' : ''}`;
    case 'lk_ambil': return null;
    case 'lk_ronde': return `🍱 Ronde ${e.ronde} selesai: ${Object.entries(e.hasil ?? {}).map(([n, h]: [string, any]) => `${n} +${h.total}`).join(', ')}`;
    case 'pg_jalan': return null;
    case 'pg_pagar': return `🚧 ${e.pemain} memasang pagar`;
    case 'pg_menang': return `🏆 ${e.pemain} sampai di seberang!`;
    case 'dw_calon': case 'dw_suara': case 'dw_kebijakan': case 'dw_veto': case 'dw_kuasa': return `🏛️ ${e.teks}`;
    case 'dw_info': return null;
    case 'dw_akhir': return `🏆 ${e.pihak === 'jujur' ? 'Warga Jujur' : 'Sindikat'} menang (${({ bersih: '5 kebijakan bersih', korup: '6 kebijakan korup', bos_wakil: 'Bos jadi wakil', bos_dipenjara: 'Bos dipenjara' } as Record<string, string>)[e.sebab] ?? e.sebab})`;
    case 'bw_pasang': return null;
    case 'bw_selesai': return `🏳️ ${e.pemain} berhenti memasang`;
    case 'bw_akhir': return `🏁 Blok Wilayah selesai: ${Object.entries(e.skor ?? {}).map(([n, x]) => `${n} ${x}`).join(', ')}`;
    case 'sg_info': return `📈 ${e.teks}`;
    case 'sg_akhir': return `🏁 Saham Gorengan selesai: ${Object.entries(e.uang ?? {}).map(([n, x]) => `${n} Rp${Number(x).toLocaleString('id-ID')}`).join(', ')}`;
    case 'pr_info': return `🏝️ ${e.teks}`;
    case 'pr_menang': return `🏆 ${e.pemain} menang Pulau Rempah`;
    case 'rw_ronde': return `⏱️ ${e.label}: terbaik ${e.terbaik}${e.tim ? ` (Tim ${e.tim})` : ''}${e.selisih != null ? ` ±${fmtN(e.selisih / 1000)} dtk` : ''}${e.seri ? ' · seri' : ''}`;
    case 'rw_laga': return `⚔️ ${e.pemenang} menang ${e.skor?.[0]}–${e.skor?.[1]} atas ${e.kalah}`;
    case 'rw_bye': return `🛋️ ${e.pemain} bye di babak ${e.babak} (+1)`;
    case 'rw_target': return `🎯 ${e.pemain} ${e.acak ? 'mengacak' : 'menentukan'} target ${fmtN(e.target / 1000)} detik`;
    case 'rw_akhir': return `🏆 ${e.pemenang} menang Rasa Waktu`;
    case 'n7_mulai': return `🎴 Ronde ${e.ronde} dimulai (pembagi ${e.pembagi})`;
    case 'n7_kartu': return null;
    case 'n7_berhenti': return null;
    case 'n7_hangus': return `💥 ${e.nama} dapat ${e.kartu} kembar: hangus!`;
    case 'n7_nyawa': return `💚 ${e.nama} selamat dari ${e.kartu} kembar berkat Nyawa Kedua`;
    case 'n7_tujuh': return `🌟 ${e.nama} mengumpulkan 7 angka berbeda (+${e.bonus})! Ronde selesai`;
    case 'n7_aksi': return `${({ beku: '🧊 Beku', tiga: '🃏 Ambil Tiga', nyawa: '💚 Nyawa Kedua' } as Record<string, string>)[e.kartu] ?? e.kartu}: ${e.dari} → ${e.ke}${e.otomatis ? ' (otomatis)' : ''}`;
    case 'n7_buang': return `🗑️ Kartu ${e.kartu} milik ${e.nama} dibuang (tidak ada sasaran)`;
    case 'n7_kocok': return `🔀 Dek habis: ${e.jumlah} kartu buangan dikocok jadi dek baru`;
    case 'n7_habis': return `🂠 Kartu habis, ${e.nama} terpaksa berhenti`;
    case 'n7_ronde': return `🎴 Ronde ${e.ronde}: ${Object.entries(e.poin ?? {}).sort((x: any, y: any) => y[1] - x[1]).map(([n, x]) => `${n} +${x}${e.status?.[n] === 'hangus' ? '💥' : e.status?.[n] === 'tujuh' ? '🌟' : ''}`).join(', ')}`;
    case 'n7_akhir': return `🏆 ${e.pemenang} menang Nekat 7`;
    case 'ld_lempar': return null;
    case 'ld_gerak': return e.keluar ? `🎲 ${e.nama} mengeluarkan bidak ${e.bidak + 1}` : null;
    case 'ld_makan': return `💥 ${e.nama} memakan bidak ${(e.korban ?? []).join(', ')}!`;
    case 'ld_rumah': return `🏠 Bidak ${e.bidak + 1} milik ${e.nama} sampai rumah`;
    case 'ld_juara': return `🏆 ${e.nama} selesai di peringkat ${e.peringkat}`;
    case 'ld_tiga_enam': return `🎲 ${e.nama} dapat 6 tiga kali berturut-turut: giliran hangus`;
    case 'ld_lewat': return `⏭️ ${e.nama} (dadu ${e.dadu}) tidak bisa jalan`;
    case 'ld_akhir': return `🏁 ${e.pemenang} menang!`;
    case 'ul_jalan': return null;
    case 'ul_tangga': return `🪜 ${e.nama} naik tangga ${e.dari} → ${e.ke}`;
    case 'ul_ular': return `🐍 ${e.nama} dimakan ular ${e.dari} → ${e.ke}`;
    case 'ul_mantul': return `↩️ ${e.nama} butuh angka pas untuk ke 100 (dadu ${e.dadu})`;
    case 'cb_langkah': return `🔁 Langkah ${e.langkah + 1}/${e.total}: ${({ gambar: 'saatnya menggambar', tebak: 'saatnya menebak' } as Record<string, string>)[e.tugas] ?? e.tugas}`;
    case 'cb_album': return `📖 Semua rantai selesai: album dibuka, beri ❤️!`;
    case 'cb_suka': return `❤️ Hasil: ${Object.entries(e.hasil ?? {}).sort((x: any, y: any) => y[1] - x[1]).map(([n, x]) => `${n} ${x}`).join(', ')}`;
    case 'tc_giliran': return `✏️ Giliran ${e.ke}/${e.total}: ${e.penggambar} menggambar`;
    case 'tc_gambar': return null;
    case 'tc_benar': return `🎉 ${e.nama} menebak! (+${e.poin})`;
    case 'tc_kata': return `🖍️ Katanya “${e.kata}” (${e.benar}/${e.dari} menebak)`;
    case 'tc_selesai': return '🏁 Semua giliran selesai';
    case 'bm_info': return null;
    case 'bm_potong': return `✂️ ${e.dari} → kabel ${e.ke} ke-${e.idx + 1} "${e.nilai}": ${e.benar ? 'benar ✅' : `salah ❌ (aslinya ${e.kabel})`}`;
    case 'bm_sendiri': return `✂️ ${e.nama} memotong sendiri semua kabel ${e.nilai}`;
    case 'bm_merah': return `🟥 ${e.nama} membuka kabel merah`;
    case 'bm_ledak': return `💥 BOOM! ${e.sebab}`;
    case 'bm_menang': return '🎉 Bom berhasil dijinakkan!';
    case 'ia_ronde': return `🐑 Ronde ${e.ronde}: ${e.soal} (juri ${e.juri})`;
    case 'ia_rapikan': return null;
    case 'ia_gabung': return `🔗 ${e.juri} menggabung “${e.b}” ke “${e.a}”`;
    case 'ia_pisah': return `✂️ ${e.juri} memisahkan jawaban ${e.nama}`;
    case 'ia_hasil': return e.menang ? `🐑 Mayoritas: “${e.menang}” (${e.jumlah} orang, +1)` : `🐑 Tidak ada mayoritas tunggal${e.seri ? ' (seri)' : ''}`;
    case 'ia_kambing': return `🐐 Kambing pindah ke ${e.nama}`;
    case 'ia_akhir': return `🏆 ${e.pemenang} menang Ikut Arus`;
    case 'sg_malam': return `🌙 Malam ${e.malam} dimulai: lihat kartumu`;
    case 'sg_siang': return `☀️ Siang: diskusi di Discord, lalu voting`;
    case 'sg_vote': return e.mati.length ? `💀 Mati: ${e.mati.join(', ')}` : '🗳️ Tidak ada yang mati';
    case 'sg_menang': return e.tim.length ? `🏅 Menang: ${e.pemenang.join(', ')}` : 'Tidak ada yang menang malam ini';
    case 'rm_mulai': return `🂡 Ronde ${e.ronde} dimulai`;
    case 'rm_keluar': return `🂡 ${e.p}: ${e.label}`;
    case 'rm_lewat': return `${e.p} lewat`;
    case 'rm_bersih': return `🧹 Semua lewat: ${e.p} bebas membuka`;
    case 'rm_ambil': return e.kartu ? `${e.p} mengambil buangan` : `${e.p} mengambil dari tumpukan`;
    case 'rm_buang': return `${e.p} membuang ${tulisKartu(e.kartu)}${e.ketuk ? ' dan ✊ mengetuk' : ''}`;
    case 'rm_41': return `🎯 ${e.p} mendapat 41!`;
    case 'rm_main': return `${e.p} main ${tulisKartu(e.kartu)}`;
    case 'rm_cangkul': return `⛏️ ${e.p} mencangkul ${e.jumlah} kartu`;
    case 'rm_trik': return `${e.p} menang trik`;
    case 'rm_habis': return `🏁 ${e.p} habis kartu (peringkat ${e.peringkat})`;
    case 'rm_ronde': return `🏆 Ronde ${e.ronde} selesai: ${e.pemenang}`;
    case 'rm_akhir': return '🏁 Game selesai';
    case 'sh_mulai_level': return `🃏 Level ${e.level}: semua tekan Siap`;
    case 'sh_main': return `▶ Level ${e.level} dimulai`;
    case 'sh_taruh': return `${e.p} menaruh ${e.kartu}`;
    case 'sh_salah': return `💥 ${e.p} menaruh ${e.kartu}, padahal ada ${e.dibuang.map((x: any) => x.kartu).join(', ')} (nyawa ${e.nyawa})`;
    case 'sh_usul': return `⭐ ${e.p} mengusulkan bintang (${e.setuju}/${e.perlu})`;
    case 'sh_tolak': return `${e.p} menolak bintang`;
    case 'sh_bintang': return `⭐ Bintang dipakai: ${e.dibuang.map((x: any) => `${x.p} ${x.kartu}`).join(', ')}`;
    case 'sh_fokus': return `✋ ${e.p} minta fokus`;
    case 'sh_level': return `🎉 Level ${e.level} selesai${e.bonus === 'bintang' ? ' (+⭐)' : e.bonus === 'nyawa' ? ' (+❤️)' : ''}`;
    case 'sh_akhir': return e.menang ? '🏆 Tim menang!' : `💔 Nyawa habis di level ${e.level + 1}`;
    case 'pp_lempar': return `🎲 ${e.p} melempar ${e.dadu.join('-')}`;
    case 'pp_pilih': return `🎋 ${e.p} memanjat ${e.pilih.join(' + ')}`;
    case 'pp_jatuh': return `🫠 ${e.p} jatuh! Kemajuan giliran hilang`;
    case 'pp_berhenti': return e.tiang.length ? `🏁 ${e.p} berhenti dan menguasai tiang ${e.tiang.join(', ')}` : `✋ ${e.p} berhenti`;
    case 'pp_menang': return `🏆 ${e.p} menguasai 3 tiang!`;
    case 'fq_ronde': return `📻 Ronde ${e.ronde}: ${e.pemberi} memberi petunjuk (${e.skala[0]} ↔ ${e.skala[1]})`;
    case 'fq_petunjuk': return `🎙️ ${e.p}: “${e.petunjuk}”`;
    case 'fq_kunci': return `🔒 ${e.p} mengunci jarum di ${e.jarum}`;
    case 'fq_buka': return `🎯 Target ${e.target}, jarum ${e.jarum}: +${e.poin}${e.arah_benar ? ' (lawan benar +1)' : ''}`;
    case 'fq_akhir': return e.menang == null ? `🏁 Selesai: ${e.skor_tim.join(' – ')}` : e.menang ? '🏆 Tim menang!' : '🏁 Belum sefrekuensi…';
    case 'kz_hasil': return `✅ Soal ${e.no}: jawabannya “${e.jawaban}” (${e.benar}/${e.dari} benar)`;
    case 'kz_soal': return `⚡ Soal ${e.no}`;
    case 'kz_akhir': return '🏁 Kuis selesai';
    case 'ub_ronde': return `🏯 Ronde ${e.ronde}: pabrik diisi ulang`;
    case 'ub_ambil': return `${e.p}: ${e.jumlah} ${e.motif} dari ${e.dari} ke ${e.ke}${e.jatuh && e.ke !== 'lantai' ? ` (${e.jatuh} jatuh)` : ''}`;
    case 'ub_akhir_ronde': return `🧱 Ronde ${e.ronde} selesai: ${Object.entries(e.skor).map(([k, x]) => `${k} ${x}`).join(', ')}`;
    case 'ub_selesai': return `🏁 Skor akhir: ${Object.entries(e.skor).map(([k, x]) => `${k} ${x}`).join(', ')}`;
    case 'kt_ronde': return `⌨️ Ronde ${e.ronde}: semua tekan Siap`;
    case 'kt_mulai': return `🏁 Ronde ${e.ronde} dimulai!`;
    case 'kt_finis': return `🏁 ${e.p} selesai (${e.kpm} KPM)`;
    case 'kt_hasil': return `🏆 Ronde ${e.ronde}: ${e.juara} tercepat (${e.kpm} KPM)`;
    case 'kt_akhir': return '🏁 Balapan selesai';
    case 'ck_main': return `🛶 ${e.p}: lubang ${e.lubang}${e.berantai ? `, berantai ${e.berantai}×` : ''}${e.akhir === 'lumbung' ? ', main lagi' : e.akhir === 'tembak' ? ', tembak!' : ''} (+${e.dapat})`;
    case 'ck_selesai': return `🏁 Selesai: total ${e.lumbung.join(' – ')}`;
    case 'ck_ronde': return `🛶 Ronde ${e.ronde} selesai: ${e.lumbung.join(' – ')}`;
    case 'ct_langkah': return `♟️ ${e.p}: ${e.san}`;
    case 'ct_akhir': return e.pemenang ? `🏆 ${e.pemenang} menang (${e.teks ?? e.cara})` : `🤝 ${e.teks ?? `remis (${e.cara})`}`;
    case 'ct_remis': return e.jawab === 'tawar' ? `🤝 ${e.p} menawarkan remis` : e.jawab === 'terima' ? `🤝 ${e.p} menerima remis` : `✋ ${e.p} menolak remis`;
    case 'tt_hasil': return `📍 Ronde ${e.no}: ${e.nama}${e.asal ? ` (${e.asal})` : ''}${e.terdekat ? ` · terdekat ${e.terdekat} (${Math.round(e.jarak)} km)` : ''}`;
    case 'tt_ronde': return `📍 Ronde ${e.no}: ${e.petunjuk}`;
    case 'tt_akhir': return '🏁 Semua ronde selesai';
    case 'br_serang': return `🧱 ${e.dari} mengirim ${e.baris} baris sampah ke ${e.ke}`;
    case 'br_empat': return `💥 ${e.p} menghapus 4 baris sekaligus!`;
    case 'br_kalah': return `💀 ${e.p} kalah (${e.sisa} bertahan)`;
    case 'br_akhir': return e.juara ? `🏆 ${e.juara} bertahan paling akhir` : '🏁 Permainan selesai';
    case 'rl_mulai': return `🚂 Tiket awal sudah dipilih. ${e.p} jalan duluan`;
    case 'rl_ambil': return `🂠 ${e.p} mengambil ${e.kartu ? `kartu ${e.kartu} terbuka` : 'kartu dari tumpukan'}`;
    case 'rl_klaim': return `🚂 ${e.p} mengklaim ${e.a}–${e.b} (${e.panjang} gerbong, +${e.poin})`;
    case 'rl_tiket': return `🎫 ${e.p} mengambil ${e.jumlah} tiket`;
    case 'rl_simpan': return `🎫 ${e.p} menyimpan ${e.jumlah} tiket`;
    case 'rl_lewat': return `⏭️ ${e.p} lewat`;
    case 'rl_terakhir': return `⏰ Gerbong ${e.p} tinggal ≤ 2: putaran terakhir!`;
    case 'rl_akhir': return '🏁 Permainan selesai, tiket dibuka';
    case 'dp_hasil': return `🗺️ Hasil ${e.label}${e.terusir?.length ? ` · terusir: ${e.terusir.join(', ')}` : ''}`;
    case 'dp_akhir': return `🏆 ${(e.pemenang ?? []).join(' & ')} menang Diplomasi Nusantara (${e.sebab})`;
    case 'kd_info': return `👑 ${e.teks}`;
    case 'kd_keluar': return `💀 ${e.pemain} kehilangan semua kartu`;
    case 'kd_akhir': return `🏆 ${e.pemenang} menang Kudeta`;
    case 'uc_petunjuk': return e.teks ? `💬 ${e.pemain}: “${e.teks}”` : `💬 ${e.pemain} selesai memberi petunjuk`;
    case 'uc_vote': return e.keluar ? `🗳️ Ronde ${e.ronde}: ${e.keluar} paling banyak dipilih` : e.seri?.length ? `🗳️ Suara seri: ${e.seri.join(', ')}` : `🗳️ Ronde ${e.ronde}: tidak ada suara terbanyak`;
    case 'uc_seri': return `⚖️ ${e.pemain.join(' & ')} memberi petunjuk tambahan, lalu vote ulang`;
    case 'uc_aman': return '😮‍💨 Tidak ada yang keluar ronde ini';
    case 'uc_keluar': return `🚪 ${e.pemain} keluar${e.peran ? `: ternyata ${e.peran}!` : ''}`;
    case 'uc_tebak': return `🎩 ${e.pemain} menebak “${e.teks || '—'}”: ${e.benar ? 'BENAR!' : 'salah'}`;
    case 'uc_akhir': return `🏁 ${({ normal: 'Normal menang', penyusup: 'Impostor & Mr. White menang', white: 'Mr. White menang' } as Record<string, string>)[e.pihak] ?? 'Selesai'} · kata Normal “${e.kata?.normal}”, Impostor “${e.kata?.impostor}”`;
    case 'tr_pilih': return `🎭 Tirai dipilih${e.intip ? ` · host membuka tirai ${e.intip.huruf}: ${e.intip.emoji} ${e.intip.nama}` : ''}`;
    case 'tr_buka': return `🎉 Ronde ${e.ronde} dibuka: ${Object.entries(e.hasil ?? {}).map(([n, h]: [string, any]) => `${n} ${h.zonk ? 'ZONK' : `+${rupiah(h.nilai)}`}`).join(', ')}`;
    case 'tr_super': return `⭐ Super Deal: ${Object.entries(e.hasil ?? {}).map(([n, h]: [string, any]) => `${n} ×${h.kali}`).join(', ') || 'semua menyimpan hadiahnya'}`;
    case 'sn_akhir': return e.cara === 'habis' ? `🏁 ${e.oleh} menghabiskan kepingnya, game selesai` : '🏁 Semua lewat 3 kali berturut-turut, game selesai';
    case 'tulis': return `✍️ ${e.pemain} selesai menulis${e.jumlah ? '' : ' (waktu habis, tidak menyumbang kata)'}`;
    case 'dibagikan': return `🔀 ${e.jumlah} kata dikumpulkan dan dibagikan acak. Mulai menebak!`;
    case 'ke_arena': return `🏟️ Ronde ${e.ronde}: robot masuk arena`;
    case 'ko': return `💥 KO! ${e.pemain} ${({ hancur: 'hancur', lubang: 'jatuh ke lubang', mogok: 'tidak bergerak 10 detik' } as Record<string, string>)[e.sebab] ?? e.sebab}${e.oleh ? ` (oleh ${e.oleh})` : ''}`;
    case 'terbang': return e.balik ? `🙃 ${e.pemain} dilempar ${e.oleh} sampai terbalik` : null;
    case 'tegak': return e.sendiri ? `↻ ${e.pemain} berdiri lagi` : null;
    case 'palu_arena': return (e.kena ?? []).length ? `🔨 Palu arena menghantam ${(e.kena as string[]).join(', ')}` : null;
    case 'hantam': return e.kuat >= 18 ? `${({ spinner_h: '🌀', spinner_v: '🥁', flipper: '🦘', palu: '🔨' } as Record<string, string>)[e.senjata] ?? '💢'} ${e.oleh} menghantam ${e.pemain} (${e.sisi}, ${Math.round(e.kuat)})` : null;
    case 'benturan': case 'ayun': case 'gerus': case 'terbalik': return null;
    default: return null;
  }
}

function ringkasRobot(e: any): string {
  const ko = Object.entries(e.ko ?? {}).map(([n, s]) => `${n} ${({ hancur: 'hancur', lubang: 'jatuh ke lubang', mogok: 'mogok' } as Record<string, string>)[String(s)] ?? s}`).join(', ');
  if (e.cara === 'juri') return `Ronde ${e.ronde}: ${e.pemenang} menang angka juri (${Object.entries(e.juri ?? {}).sort((a: any, b: any) => b[1] - a[1]).map(([n, x]) => `${n} ${x}`).join(' vs ')})`;
  if (e.cara === 'seri_ko') return `Ronde ${e.ronde}: semua KO, ${e.pemenang} menang karena kerusakan terbanyak`;
  return `Ronde ${e.ronde}: ${e.pemenang} menang KO dalam ${e.detik} dtk${ko ? ` (${ko})` : ''}`;
}

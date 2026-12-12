/** Ludo & Ular Tangga. Geometri papan Ludo sama persis dengan backend (g_ludo.py):
 * lengan k punya 3 kolom (c) × 6 baris (r = 0 dekat pusat); lintasan per lengan 13 petak (kolom 0 keluar, ujung luar
 * tengah, kolom 2 masuk), indeks global 13k + j. Sel (k, c, r) berpusat di (c−1)·v + (a + r + ½)·u, a = 1,5 / tan(π/n). */
import { useMemo, type ReactElement } from 'react';
import { TurnNote, type RenderProps } from './common';

export const WARNA_LUDO = ['#e5484d', '#30a46c', '#f5c518', '#3e63dd', '#8e4ec6', '#f76b15'];
const MUDA = ['#fbd5d6', '#cdeedb', '#fdf1b8', '#d3dcfa', '#e6d5f3', '#fde0cc'];

type Pt = [number, number];

function geo(n: number, rot: number) {
  const a = 1.5 / Math.tan(Math.PI / n);
  const sudut = (k: number) => ((rot + (360 / n) * k) * Math.PI) / 180;
  const uv = (k: number): [Pt, Pt] => {
    const t = sudut(k);
    return [[Math.cos(t), Math.sin(t)], [-Math.sin(t), Math.cos(t)]];
  };
  const titik = (k: number, x: number, y: number): Pt => {
    // x = sumbu samping (v), y = sumbu keluar (u)
    const [u, v] = uv(k);
    return [x * v[0] + y * u[0], x * v[1] + y * u[1]];
  };
  const pusatSel = (k: number, c: number, r: number) => titik(k, c - 1, a + r + 0.5);
  const kotak = (k: number, c: number, r: number) => {
    const x0 = c - 1.5, x1 = c - 0.5, y0 = a + r, y1 = a + r + 1;
    return [titik(k, x0, y0), titik(k, x1, y0), titik(k, x1, y1), titik(k, x0, y1)];
  };
  const selGlobal = (g: number): [number, number, number] => {
    const k = Math.floor(g / 13), j = g % 13;
    if (j < 6) return [k, 0, j];
    if (j === 6) return [k, 1, 5];
    return [k, 2, 12 - j];
  };
  const dY = n === 4 ? 6.36 : 7.4;
  const rY = n === 4 ? 2.4 : 1.8;
  const kandang = (k: number): Pt => {
    const t = sudut(k) + Math.PI / n;
    return [dY * Math.cos(t), dY * Math.sin(t)];
  };
  const R = Math.max(Math.hypot(1.5, a + 6), dY + rY) + 0.4;
  return { a, titik, pusatSel, kotak, selGlobal, kandang, rY, R };
}

const poly = (ps: Pt[]) => ps.map((p) => `${p[0].toFixed(3)},${p[1].toFixed(3)}`).join(' ');

export function MukaDadu({ d, ukuran = 56, nyala }: { d: number | null; ukuran?: number; nyala?: boolean }) {
  const pip: Record<number, Pt[]> = {
    1: [[50, 50]], 2: [[28, 28], [72, 72]], 3: [[26, 26], [50, 50], [74, 74]], 4: [[28, 28], [72, 28], [28, 72], [72, 72]],
    5: [[26, 26], [74, 26], [50, 50], [26, 74], [74, 74]], 6: [[28, 24], [72, 24], [28, 50], [72, 50], [28, 76], [72, 76]],
  };
  return (
    <svg className={`ld-dadu ${nyala ? 'nyala' : ''}`} width={ukuran} height={ukuran} viewBox="0 0 100 100" role="img" aria-label={d ? `Dadu ${d}` : 'Dadu belum dilempar'}>
      <rect x="4" y="4" width="92" height="92" rx="18" fill="#fffdf6" stroke="#2a2340" strokeWidth="4" />
      {d ? pip[d].map(([x, y], i) => <circle key={i} cx={x} cy={y} r="9" fill={d === 6 || d === 1 ? '#c62f3a' : '#2a2340'} />)
        : <text x="50" y="64" textAnchor="middle" fontSize="44" fill="#9a93b8">?</text>}
    </svg>
  );
}

export function RLudo(props: RenderProps) {
  return props.view.mode === 'ular' ? <UlarTangga {...props} /> : <PapanLudo {...props} />;
}

function Kepala({ view: v, names, me, canAct, acted, act, replay, warna }: RenderProps & { warna: string[] }) {
  const giliran = v.giliran as number;
  const sayaJalan = canAct && !replay && me != null && giliran === me;
  return (
    <div className="ld-kepala">
      <MukaDadu d={v.dadu} nyala={v.dadu === 6} />
      <div className="ld-info">
        <div><span className="ld-tanda" style={{ background: warna[giliran] }} /> <b>{names[giliran]}</b> {v.fase === 'gerak' ? 'memilih bidak' : v.fase === 'selesai' ? '' : 'melempar dadu'}</div>
        {v.enam_beruntun > 0 && v.mode === 'ludo' && <small className="hint">6 beruntun: {v.enam_beruntun}×</small>}
        <TurnNote canAct={sayaJalan} acted={acted} replay={replay} me={me}>
          {v.fase === 'gerak' ? 'Klik bidak yang berdenyut.' : 'Lempar dadu!'}
        </TurnNote>
      </div>
      {sayaJalan && v.fase === 'lempar' && <button type="button" className="btn primary big ld-lempar" onClick={() => act('lempar')}>🎲 Lempar</button>}
    </div>
  );
}

function PapanLudo(props: RenderProps) {
  const { view: v, names, me, canAct, act, replay } = props;
  const peta = v.peta;
  const n: number = peta.n;
  const L: number = peta.L;
  const lengan: number[] = peta.lengan;
  const pemilikLengan = new Map(lengan.map((k, p) => [k, p]));
  const putar = 90 - (360 / n) * lengan[me ?? 0];
  const G = useMemo(() => geo(n, putar), [n, putar]);
  const warna = WARNA_LUDO;
  const sayaGerak = canAct && !replay && me != null && v.giliran === me && v.fase === 'gerak';
  const sah: any[] = sayaGerak ? v.sah ?? [] : [];
  const sahDari = new Map<number, any>(sah.map((lg) => [lg.dari, lg]));
  const amanSet = new Set<number>(peta.aman);
  const bintang = new Set<number>(peta.bintang_semua);
  const startPemilik = new Map<number, number>(peta.start.map((g: number, p: number) => [g, p]));

  /** Titik pusat bidak pemain p di posisi relatif r (kandang: slot ke-b). */
  const titikBidak = (p: number, r: number, b: number): Pt => {
    const k = lengan[p];
    if (r < 0) {
      const [cx, cy] = G.kandang(k);
      const o = G.rY * 0.42;
      return [cx + (b % 2 ? o : -o), cy + (b >= 2 ? o : -o)];
    }
    if (r >= L + 4) return G.titik(k, 0, G.a * 0.55);
    if (r >= L - 1) return G.pusatSel(k, 1, 4 - (r - (L - 1)));
    const [kk, c, rr] = G.selGlobal((peta.start[p] + r) % L);
    return G.pusatSel(kk, c, rr);
  };
  const lalu = v.lalu;
  const bidak: number[][] = v.bidak;
  // kelompokkan bidak per titik supaya bidak bertumpuk digeser sedikit
  const kelompok = new Map<string, { p: number; b: number; r: number }[]>();
  bidak.forEach((bs, p) => bs.forEach((r, b) => {
    const key = r < 0 ? `k${p}:${b}` : r >= L + 4 ? `h${p}` : r >= L - 1 ? `l${p}:${r}` : `g${(peta.start[p] + r) % L}`;
    const arr = kelompok.get(key) ?? [];
    arr.push({ p, b, r });
    kelompok.set(key, arr);
  }));
  const tujuan = new Set(sah.map((lg) => `${lg.ke}`));

  const sel: ReactElement[] = [];
  for (let k = 0; k < n; k++) {
    const pem = pemilikLengan.get(k);
    for (let c = 0; c < 3; c++) {
      for (let r = 0; r < 6; r++) {
        let isi = '#fbfaf6';
        let g: number | null = null;
        if (c === 1 && r < 5) isi = pem != null ? MUDA[pem] : '#ece9e0';
        else {
          const j = c === 0 ? r : c === 1 ? 6 : 12 - r;
          g = 13 * k + j;
          const sp = startPemilik.get(g);
          if (sp != null) isi = warna[sp];
        }
        const jadiTujuan = sayaGerak && g != null && sah.some((lg) => lg.ke <= L - 2 && (peta.start[me!] + lg.ke) % L === g);
        const lajurTujuan = sayaGerak && c === 1 && r < 5 && pem === me && sah.some((lg) => lg.ke >= L - 1 && lg.ke < L + 4 && 4 - (lg.ke - (L - 1)) === r);
        const [px, py] = G.pusatSel(k, c, r);
        sel.push(
          <g key={`${k}-${c}-${r}`}>
            <polygon points={poly(G.kotak(k, c, r))} fill={isi} stroke="#6d6688" strokeWidth={0.05}
              className={jadiTujuan || lajurTujuan ? 'ld-tujuan' : undefined} />
            {g != null && bintang.has(g) && <text x={px} y={py + 0.28} textAnchor="middle" fontSize={0.75}>⭐</text>}
            {g != null && amanSet.has(g) && startPemilik.has(g) && <text x={px} y={py + 0.25} textAnchor="middle" fontSize={0.62} fill="#fff">▶</text>}
          </g>,
        );
      }
    }
  }
  const segitiga = Array.from({ length: n }, (_, k) => {
    const pem = pemilikLengan.get(k);
    return <polygon key={`t${k}`} points={poly([[0, 0], G.titik(k, -1.5, G.a), G.titik(k, 1.5, G.a)])} fill={pem != null ? warna[pem] : '#ddd8cc'} stroke="#6d6688" strokeWidth={0.05} />;
  });
  const kandang = lengan.map((k, p) => {
    const [cx, cy] = G.kandang(k);
    return (
      <g key={`kd${p}`}>
        <circle cx={cx} cy={cy} r={G.rY} fill={MUDA[p]} stroke={warna[p]} strokeWidth={0.18} />
        <text x={cx} y={cy + 0.22} textAnchor="middle" fontSize={0.58} fill={warna[p]} className="ld-nama-kandang">{names[p].slice(0, 10)}</text>
      </g>
    );
  });
  const jejak = lalu && lalu.dari !== lalu.ke ? (() => {
    const [x0, y0] = titikBidak(lalu.p, lalu.dari, lalu.bidak);
    const [x1, y1] = titikBidak(lalu.p, lalu.ke, lalu.bidak);
    return <line x1={x0} y1={y0} x2={x1} y2={y1} stroke={warna[lalu.p]} strokeWidth={0.14} strokeDasharray="0.3 0.2" opacity={0.85} />;
  })() : null;

  const bidakEl: ReactElement[] = [];
  kelompok.forEach((arr) => {
    arr.forEach((x, i) => {
      let [cx, cy] = titikBidak(x.p, x.r, x.b);
      if (arr.length > 1 && x.r >= 0) {
        cx += (i - (arr.length - 1) / 2) * 0.24;
        cy -= (i - (arr.length - 1) / 2) * 0.12;
      }
      const lg = x.p === me ? sahDari.get(x.r) : undefined;
      const bisa = !!lg;
      bidakEl.push(
        <g key={`b${x.p}-${x.b}`} className={`ld-bidak ${bisa ? 'bisa' : ''}`} onClick={bisa ? () => act({ gerak: lg.bidak }) : undefined}
          role={bisa ? 'button' : undefined} aria-label={bisa ? `Jalankan bidak ${x.b + 1}` : undefined}>
          <circle cx={cx} cy={cy + 0.06} r={0.4} fill="rgba(0,0,0,.35)" />
          <circle cx={cx} cy={cy} r={0.38} fill={warna[x.p]} stroke="#1b1530" strokeWidth={0.07} />
          <text x={cx} y={cy + 0.17} textAnchor="middle" fontSize={0.46} fontWeight={800} fill="#fff">{x.b + 1}</text>
        </g>,
      );
    });
  });

  return (
    <div className="game-grid ld">
      <div className="panel ld-main">
        <Kepala {...props} warna={warna} />
        <svg className="ld-papan" viewBox={`${-G.R} ${-G.R} ${2 * G.R} ${2 * G.R}`} role="img" aria-label={`Papan Ludo ${n} lengan`}>
          {kandang}
          {sel}
          {segitiga}
          {jejak}
          {bidakEl}
        </svg>
        {sayaGerak && tujuan.size > 0 && <p className="hint">Bidak yang bisa jalan berdenyut; petak tujuan ditandai.</p>}
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Pemain</h3>
          <ol className="ld-pemain">
            {names.map((nm, p) => {
              const dirumah = bidak[p].filter((r) => r >= L + 4).length;
              const dikandang = bidak[p].filter((r) => r < 0).length;
              const juara = v.selesai.indexOf(nm);
              return (
                <li key={nm} className={`${p === v.giliran ? 'giliran' : ''} ${p === me ? 'me' : ''}`}>
                  <span className="ld-tanda" style={{ background: warna[p] }} />
                  <b>{nm}</b>
                  <span className="spacer" />
                  {juara >= 0 && <span>🏆 {juara + 1}</span>}
                  <small className="hint">🏠 {dirumah} · 🔒 {dikandang}</small>
                </li>
              );
            })}
          </ol>
          <p className="hint">⭐ dan ▶ (start) = petak aman. Keluar kandang dengan 6; 6 = lempar lagi.</p>
        </div>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ Ular Tangga */
function selUlar(x: number): Pt {
  const row = Math.floor((x - 1) / 10);
  const col = row % 2 === 0 ? (x - 1) % 10 : 9 - ((x - 1) % 10);
  return [col * 10 + 5, (9 - row) * 10 + 5];
}

const WARNA_ULAR = ['#2f9e44', '#e8590c', '#7048e8', '#c2255c', '#1c7ed6', '#f08c00', '#0b7285', '#a61e4d'];

function UlarTangga(props: RenderProps) {
  const { view: v, names } = props;
  const warna = WARNA_LUDO;
  const posisi: number[] = v.posisi;
  const sel = [];
  for (let x = 1; x <= 100; x++) {
    const [cx, cy] = selUlar(x);
    const gelap = (Math.floor((x - 1) / 10) + ((x - 1) % 10)) % 2 === 0;
    sel.push(
      <g key={x}>
        <rect x={cx - 5} y={cy - 5} width={10} height={10} fill={x === 100 ? '#ffe08a' : gelap ? '#f4efe1' : '#fffaf0'} stroke="#d6cfbd" strokeWidth={0.2} />
        <text x={cx - 4.2} y={cy - 2.4} fontSize={2.4} fill="#8a826c">{x}</text>
      </g>,
    );
  }
  const tangga = (v.tangga as number[][]).map(([b, t], i) => {
    const [x0, y0] = selUlar(b);
    const [x1, y1] = selUlar(t);
    const dx = x1 - x0, dy = y1 - y0;
    const len = Math.hypot(dx, dy);
    const nx = (-dy / len) * 1.6, ny = (dx / len) * 1.6;
    const anak = Math.max(2, Math.floor(len / 4));
    return (
      <g key={`t${i}`} className="ul-tangga">
        <line x1={x0 + nx} y1={y0 + ny} x2={x1 + nx} y2={y1 + ny} stroke="#8d5a2b" strokeWidth={0.9} strokeLinecap="round" />
        <line x1={x0 - nx} y1={y0 - ny} x2={x1 - nx} y2={y1 - ny} stroke="#8d5a2b" strokeWidth={0.9} strokeLinecap="round" />
        {Array.from({ length: anak }, (_, k) => {
          const f = (k + 0.5) / anak;
          return <line key={k} x1={x0 + dx * f + nx} y1={y0 + dy * f + ny} x2={x0 + dx * f - nx} y2={y0 + dy * f - ny} stroke="#b07a3f" strokeWidth={0.6} />;
        })}
      </g>
    );
  });
  const ular = (v.ular as number[][]).map(([h, e], i) => {
    const [x0, y0] = selUlar(h);
    const [x1, y1] = selUlar(e);
    const dx = x1 - x0, dy = y1 - y0;
    const len = Math.hypot(dx, dy) || 1;
    const nx = -dy / len, ny = dx / len;
    const w = Math.min(10, len / 3);
    const d = `M${x0},${y0} C${x0 + dx * 0.3 + nx * w},${y0 + dy * 0.3 + ny * w} ${x0 + dx * 0.7 - nx * w},${y0 + dy * 0.7 - ny * w} ${x1},${y1}`;
    const c = WARNA_ULAR[i % WARNA_ULAR.length];
    return (
      <g key={`u${i}`} className="ul-ular">
        <path d={d} fill="none" stroke="#1b1530" strokeWidth={2.6} strokeLinecap="round" opacity={0.35} />
        <path d={d} fill="none" stroke={c} strokeWidth={2} strokeLinecap="round" />
        <path d={d} fill="none" stroke="#fff" strokeWidth={0.4} strokeDasharray="0.8 1.6" opacity={0.6} />
        <circle cx={x0} cy={y0} r={1.9} fill={c} stroke="#1b1530" strokeWidth={0.3} />
        <circle cx={x0 - 0.6} cy={y0 - 0.4} r={0.35} fill="#fff" /><circle cx={x0 + 0.6} cy={y0 - 0.4} r={0.35} fill="#fff" />
      </g>
    );
  });
  const perSel = new Map<number, number[]>();
  posisi.forEach((x, p) => { const a = perSel.get(x) ?? []; a.push(p); perSel.set(x, a); });
  const bidak = posisi.map((x, p) => {
    const arr = perSel.get(x)!;
    const i = arr.indexOf(p);
    let cx: number, cy: number;
    if (x <= 0) {
      cx = -3; cy = 97 - p * 4.2;
    } else {
      [cx, cy] = selUlar(x);
      if (arr.length > 1) { cx += ((i % 3) - 1) * 2.6; cy += (Math.floor(i / 3) - 0.5) * 2.8; }
    }
    return (
      <g key={`p${p}`} className="ul-bidak">
        <circle cx={cx} cy={cy + 0.4} r={2} fill="rgba(0,0,0,.35)" />
        <circle cx={cx} cy={cy} r={1.9} fill={warna[p]} stroke="#1b1530" strokeWidth={0.4} />
        <text x={cx} y={cy + 0.9} textAnchor="middle" fontSize={2.3} fontWeight={800} fill="#fff">{names[p].slice(0, 1).toUpperCase()}</text>
      </g>
    );
  });
  return (
    <div className="game-grid ld">
      <div className="panel ld-main">
        <Kepala {...props} warna={warna} />
        <svg className="ld-papan ul" viewBox="-6 -1 107 102" role="img" aria-label="Papan Ular Tangga">
          {sel}
          {tangga}
          {ular}
          {bidak}
        </svg>
      </div>
      <div className="side-stack">
        <div className="panel">
          <h3>Pemain</h3>
          <ol className="ld-pemain">
            {names.map((nm, p) => (
              <li key={nm} className={`${p === v.giliran ? 'giliran' : ''} ${p === props.me ? 'me' : ''}`}>
                <span className="ld-tanda" style={{ background: warna[p] }} /><b>{nm}</b><span className="spacer" />
                <span>petak <b>{posisi[p] || 'start'}</b></span>
              </li>
            ))}
          </ol>
          <p className="hint">🪜 naik tangga, 🐍 turun ular. Petak 100 = menang{v.selesai?.length ? '' : ''}.</p>
        </div>
      </div>
    </div>
  );
}

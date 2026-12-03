"""Tes Susun (mode Angka mengikuti A-Math, mode Kata bahasa Indonesia)."""

from collections import Counter

import pytest

from app.games.base import ActionError
from app.games.g_susun import N, Susun, buat_premi, cek_persamaan, kata_sah

G = Susun()


def mulai(mode="angka", pemain=2, **cfg):
    c = G.clean_settings({"mode": mode, **cfg})
    return G.init(c, [f"P{i}" for i in range(pemain)], 7)


_ID = [10_000]


def beri(s, p, muka):
    """Ganti rak pemain p dengan keping bermuka tertentu (id baru supaya tidak bentrok dengan kantong)."""
    nilai = {f: pt for f, _, pt in G._set(s["cfg"])["isi"]}
    rak = []
    for f in muka:
        _ID[0] += 1
        rak.append({"id": _ID[0], "f": f, "p": nilai[f]})
    s["rak"][p] = rak
    return [t["id"] for t in rak]


def pasang(s, p, sel):
    """sel: [(r, c, indeks_keping_di_rak, simbol?)]"""
    rak = s["rak"][p]
    items = [[r, c, rak[k]["id"]] + ([x[0]] if x else []) for r, c, k, *x in sel]
    a = G.validate(s, p, {"pasang": items})
    return G.apply(s, {p: a})


@pytest.mark.parametrize("syms,sah", [
    ("3 × 4 = 1 2", True), ("1 2 = 12", True), ("6 = 6", True), ("- 6 = 4 - 1 0", True), ("4 - 1 0 = - 6", True),
    ("+ 7 = 5 + 2", False), ("1 2 3 4 = 1 2 3 4", False), ("0 1 2 = 12", False), ("7 × - 6 = - 4 2", False),
    ("20 = 5 × 4 = 10 + 10", True), ("2 ÷ 4 = 4 ÷ 8", True), ("1 2", False), ("= 3 = 3", False), ("5 ÷ 0 = 0", False),
    ("0 ÷ 5 = 0", True), ("- 0 = 0", False), ("12 3 = 1 2 3", False), ("4 7 - 1 9 - 1 3 = 15 = 7 8 ÷ 13 + 9", True),
    ("3 + 4 × 2 = 11", True), ("10 - 2 × 3 = 4", True), ("3 = 4", False), ("3 + = 3", False),
])
def test_persamaan(syms, sah):
    ok, alasan, _ = cek_persamaan(syms.split())
    assert ok is sah, alasan


def test_bilangan_bulat():
    assert cek_persamaan("3 ÷ 2 = 1 ÷ 2 + 1".split())[0]
    ok, alasan, _ = cek_persamaan("3 ÷ 2 = 1 ÷ 2 + 1".split(), bulat=True)
    assert not ok and "bulat" in alasan
    assert cek_persamaan("1 2 ÷ 4 = 3".split(), bulat=True)[0]


def test_set_keping_dan_rak_awal():
    s = mulai(pemain=3)
    assert len(s["kantong"]) == 100 - 3 * 8 and all(len(r) == 8 for r in s["rak"])
    assert Counter(t["f"] for t in s["kantong"] + sum(s["rak"], []))["="] == 11
    s = mulai(set_angka="70")
    assert len(s["kantong"]) + 16 == 70
    s = mulai("kata", 4)
    assert len(s["kantong"]) == 100 - 28 and all(len(r) == 7 for r in s["rak"])
    assert s["premi"][7][7] == "E2" and mulai()["premi"][7][7] == "K3"


def test_langkah_pertama_dan_skor_petak():
    s = mulai()
    beri(s, 0, ["3", "×", "4", "=", "1", "2", "5", "5"])
    with pytest.raises(ActionError, match="bintang"):
        pasang(s, 0, [(6, 5 + k, k) for k in range(6)])
    with pytest.raises(ActionError, match="minimal 2"):
        pasang(s, 0, [(7, 7, 0)])
    ev = pasang(s, 0, [(7, 5 + k, k) for k in range(6)])
    # 3(1) ×(2) 4 di bintang K3 (2×3) =(1) 1(1) 2(1)
    assert ev[0]["skor"] == 12 and s["skor"][0] == 12 and s["giliran"] == 1
    assert len(s["rak"][0]) == 8 and s["papan"][7][7]["s"] == "4"


def test_aturan_pemasangan_dan_deret_silang():
    s = mulai()
    beri(s, 0, ["3", "×", "4", "=", "1", "2", "5", "5"])
    pasang(s, 0, [(7, 5 + k, k) for k in range(6)])      # 3×4=12 di baris 7, kolom 5..10
    beri(s, 1, ["2", "=", "8", "+", "6", "-", "?", "+/-"])
    with pytest.raises(ActionError, match="menempel"):
        pasang(s, 1, [(2, 2, 0), (2, 3, 1), (2, 4, 2)])
    with pytest.raises(ActionError, match="satu baris"):
        pasang(s, 1, [(8, 5, 1), (9, 6, 2)])
    with pytest.raises(ActionError, match="celah"):
        pasang(s, 1, [(8, 5, 1), (10, 5, 2)])
    # 3 di (7,5) dilanjutkan ke bawah: 3 = ... harus persamaan; "3=8" salah
    with pytest.raises(ActionError, match="tidak sah"):
        pasang(s, 1, [(8, 5, 1), (9, 5, 2)])
    # keping kosong wajib pilih simbol, keping +/- wajib pilih + atau -
    with pytest.raises(ActionError, match="keping kosong"):
        pasang(s, 1, [(8, 5, 1), (9, 5, 6)])
    with pytest.raises(ActionError, match="\\+ atau"):
        pasang(s, 1, [(8, 5, 1), (9, 5, 7)])
    ev = pasang(s, 1, [(8, 5, 1), (9, 5, 6, "3")])          # 3 = 3 (kosong jadi 3, nilai 0) menurun
    assert ev[0]["deret"] == ["3=3"] and ev[0]["skor"] == 1 + 1 + 0
    assert s["papan"][9][5]["f"] == "?" and s["papan"][9][5]["s"] == "3"


def test_deret_silang_ikut_dihitung_dan_dicek():
    s = mulai()
    beri(s, 0, ["6", "=", "6", "1", "1", "1", "1", "1"])
    pasang(s, 0, [(7, 6, 0), (7, 7, 1), (7, 8, 2)])          # 6=6 mendatar
    beri(s, 1, ["=", "6", "2", "2", "2", "2", "2", "2"])
    # menurun di kolom 6: 6 (lama) = 6 (baru)
    ev = pasang(s, 1, [(8, 6, 0), (9, 6, 1)])
    assert ev[0]["deret"] == ["6=6"]
    beri(s, 0, ["=", "6", "3", "3", "3", "3", "3", "3"])
    # (8,8) "=" di bawah 6 kanan & sebelah kanan ... (8,7) kosong, jadi deret mendatar baris 8: "=" sendirian? tidak:
    # pasang = dan 6 menurun di kolom 8: 6 = 6, tidak menyentuh keping baris 8 lain
    ev = pasang(s, 0, [(8, 8, 0), (9, 8, 1)])
    assert ev[0]["deret"] == ["6=6"]


def test_bingo_angka_40():
    s = mulai()
    beri(s, 0, ["3", "3", "=", "1", "1", "+", "2", "2"])
    ev = pasang(s, 0, [(7, 2 + k, k) for k in range(8)])    # 33=11+22 memakai 8 keping
    # (7,3) keping ×2, (7,7) bintang keping ×3: 1 + 1×2 + 1 + 1 + 1 + 2×3 + 1 + 1 = 14, ditambah bonus 40
    assert ev[0]["bingo"] and ev[0]["skor"] == 14 + 40 and s["bingo"][0] == 1


def test_tukar_dan_lewat_dan_akhir_lewat():
    s = mulai()
    sebelum = len(s["kantong"])
    ids = [t["id"] for t in s["rak"][0][:3]]
    G.apply(s, {0: G.validate(s, 0, {"tukar": ids})})
    assert len(s["rak"][0]) == 8 and len(s["kantong"]) == sebelum
    assert not {t["id"] for t in s["rak"][0]} & set(ids)
    s["kantong"] = s["kantong"][:4]
    with pytest.raises(ActionError, match="minimal 5"):
        G.validate(s, 1, {"tukar": [s["rak"][1][0]["id"]]})
    for _ in range(5):
        G.apply(s, {s["giliran"]: G.validate(s, s["giliran"], "lewat")})
    assert G.over(s) and s["akhir"]["cara"] == "lewat"   # 1 tukar + 5 lewat = 6 = 3 × 2 pemain
    sisa = s["akhir"]["sisa"]
    assert s["skor"] == [-sisa["P0"], -sisa["P1"]]


def test_akhir_habis_angka_dapat_dua_kali_sisa_lawan():
    s = mulai()
    s["kantong"] = []
    beri(s, 0, ["6", "=", "6"])
    beri(s, 1, ["9", "9"])            # sisa lawan 2 + 2 = 4
    pasang(s, 0, [(7, 6, 0), (7, 7, 1), (7, 8, 2)])
    assert G.over(s) and s["akhir"]["cara"] == "habis"
    awal = 2 + 1 * 3 + 2              # 6 = 6, tanda = di bintang (keping ×3)
    assert s["skor"][0] == awal + 2 * 4 and s["skor"][1] == 0


def test_mode_kata_dan_akhir_kata():
    s = mulai("kata")
    beri(s, 0, list("makan") + ["?", "e"])
    with pytest.raises(ActionError, match="tidak sah"):
        pasang(s, 0, [(7, 6, 2), (7, 7, 0), (7, 8, 1)])          # "kma" tidak ada
    ev = pasang(s, 0, [(7, 5 + k, k) for k in range(5)])          # MAKAN, (7,7) bintang E2
    assert ev[0]["deret"] == ["makan"]
    assert ev[0]["skor"] == (2 + 1 + 2 + 1 + 1) * 2
    # kata turunan & keping kosong: "dimakan" lewat keping kosong untuk huruf
    s["kantong"] = []
    beri(s, 1, ["d", "i", "?"])
    beri(s, 0, ["z"])
    ev = pasang(s, 1, [(7, 3, 0), (7, 4, 1)])                    # di + makan -> dimakan
    assert ev[0]["deret"] == ["dimakan"] and ev[0]["skor"] == 3 * 2 + 1 + 7


def test_mode_kata_kamus():
    assert kata_sah("dimainkan", False) and not kata_sah("dimainkan", True)
    assert kata_sah("rumahnya", False) and kata_sah("rumah", True)
    assert not kata_sah("qwerty", False)


def test_mode_tantang():
    s = mulai("kata", tantang=True)
    beri(s, 0, list("bcdaeio"))
    pasang(s, 0, [(7, 6, 0), (7, 7, 1), (7, 8, 2)])              # "bcd" diterima tanpa cek
    assert s["skor"][0] > 0 and s["terakhir"]["salah"] == ["bcd"]
    v1 = G.observe(s, 1)
    assert v1["bisa_tantang"] and "salah" not in v1["terakhir"]
    sebelum_kantong = [t["id"] for t in s["kantong"]]
    G.apply(s, {1: G.validate(s, 1, {"tantang": True})})
    assert s["skor"][0] == 0 and all(s["papan"][7][c] is None for c in (6, 7, 8))
    assert sorted(t["f"] for t in s["rak"][0]) == sorted("bcdaeio")
    assert len(s["kantong"]) == len(sebelum_kantong) + 3
    assert s["giliran"] == 1                                    # penantang lanjut
    # tantangan gagal: penantang kehilangan giliran
    beri(s, 1, list("rumahku"))
    pasang(s, 1, [(7, 5 + k, k) for k in range(5)])            # RUMAH
    G.apply(s, {0: G.validate(s, 0, {"tantang": True})})
    assert s["papan"][7][5]["s"] == "r" and s["giliran"] == 1
    with pytest.raises(ActionError):
        G.validate(s, 1, {"tantang": True})                      # tidak bisa menantang langkah sendiri


def test_tantang_kantong_kembali_utuh():
    s = mulai("kata", tantang=True)
    beri(s, 0, list("bcdaeio"))
    kantong = [t["id"] for t in s["kantong"]]
    pasang(s, 0, [(7, 6, 0), (7, 7, 1), (7, 8, 2)])
    G.apply(s, {1: G.validate(s, 1, {"tantang": True})})
    assert [t["id"] for t in s["kantong"]] == kantong


def test_tantang_langkah_penutup():
    s = mulai("kata", tantang=True)
    s["kantong"] = []
    beri(s, 0, list("rumah"))
    beri(s, 1, list("ab"))
    pasang(s, 0, [(7, 5 + k, k) for k in range(5)])
    assert not G.over(s) and s["tunggu_tantang"] and s["giliran"] == 1
    with pytest.raises(ActionError, match="tantang atau terima"):
        G.validate(s, 1, {"pasang": [[8, 5, s["rak"][1][0]["id"]]]})
    G.apply(s, {1: G.default(s, 1)})
    assert G.over(s) and s["akhir"]["oleh"] == "P0"


def test_misi_dan_papan_acak():
    s = mulai(misi=True, papan_acak=True)
    assert s["misi"] and s["misi"]["id"]
    sama = mulai(misi=True, papan_acak=True)
    assert sama["premi"] == s["premi"] and sama["misi"] == s["misi"]
    hitung = Counter(x for row in s["premi"] for x in row)
    assert hitung == Counter(x for row in buat_premi("angka") for x in row)
    for r in range(N):
        for c in range(N):
            assert s["premi"][r][c] == s["premi"][c][r] == s["premi"][N - 1 - r][c]
    # misi "pakai ÷" terpenuhi
    s["misi"] = {"id": "bagi", "teks": "", "bonus": 10}
    beri(s, 0, ["8", "÷", "4", "=", "2", "1", "1", "1"])
    ev = pasang(s, 0, [(7, 5 + k, k) for k in range(5)])
    assert ev[0]["misi"] == 10


def test_tim_dan_tampilan_rahasia():
    s = mulai(pemain=4, tim=True)
    s["skor"] = [5, 1, 7, 2]
    assert G.scores(s) == [12, 3, 12, 3]
    v = G.observe(s, 0)
    assert "rak" in v and "rak_semua" not in v and "rak_semua" in G.full_view(s)
    assert sum(v["sisa"].values()) == 100 - 8          # kantong + rak lawan, tanpa rak sendiri


def test_main_lewat_sampai_selesai_dengan_default():
    s = mulai("kata", 3)
    langkah = 0
    while not G.over(s) and langkah < 50:
        p = G.pending(s)[0]
        G.apply(s, {p: G.default(s, p)})
        langkah += 1
    assert G.over(s) and langkah == 9


# ------------------------------------------------------------------ lewat room (WebSocket)
@pytest.fixture()
def client(tmp_path):
    from fastapi.testclient import TestClient

    from app.config import Config
    from app.main import create_app
    from app.trading.accounts import AccountDB
    from app.trading.api import create_trading
    from app.trading.store import CandleStore
    svc = create_trading(CandleStore(tmp_path / "pasar"), AccountDB(tmp_path / "akun.db"))
    app = create_app(Config(match_workers=0), trading=svc)
    with TestClient(app) as c:
        yield c


def test_room_susun_rak_rahasia_error_dan_lewat(client):
    from .test_hub import until
    with client.websocket_connect("/ws/main") as a, client.websocket_connect("/ws/main") as b:
        a.send_json({"type": "buat", "game": "susun", "nama": "Ani", "settings": {"mode": "angka"}})
        kode = until(a, "masuk")["kode"]
        b.send_json({"type": "gabung", "kode": kode, "nama": "Budi"})
        until(b, "masuk")
        a.send_json({"type": "mulai"})
        ua = until(a, "update")
        ub = until(b, "update")
        giliran, lain = (a, b) if ua["my_turn"] else (b, a)
        u = ua if ua["my_turn"] else ub
        v = u["view"]
        assert len(v["rak"]) == 8 and v["kantong"] == 84 and v["premi"][7][7] == "K3"
        assert "rak_semua" not in v
        # langkah tidak sah: satu keping di papan kosong
        t = v["rak"][0]
        sym = {"+/-": "+", "×/÷": "×"}.get(t["f"], "1")      # keping pilihan butuh simbolnya sendiri
        giliran.send_json({"type": "aksi", "step": u["step"], "aksi": {"pasang": [[7, 7, t["id"], sym]]}})
        assert "minimal 2" in until(giliran, "error")["message"]
        giliran.send_json({"type": "aksi", "step": u["step"], "aksi": "lewat"})
        u2 = until(lain, "update", pred=lambda m: m["my_turn"])
        assert u2["view"]["riwayat"][-1]["jenis"] == "lewat"


def test_angka_aneh_tidak_membuat_error_lain():
    """1e400 / NaN / string aneh harus ditolak dengan ActionError (dulu OverflowError memutus koneksi pemain)."""
    from app.games.base import as_int
    for x in (float("inf"), float("nan"), "1e400", "abc", None, True):
        with pytest.raises(ActionError):
            as_int(x)
    assert as_int("12.6") == 13 and as_int(7) == 7
    s = mulai()
    with pytest.raises(ActionError):
        G.validate(s, 0, {"pasang": [[float("inf"), 7, 1]]})
    assert G.clean_settings({"mode": "angka", "set_angka": float("inf")})["set_angka"] == "100"


def _sim_acak(cfg_raw, n, seed, coba):
    """Main acak sampai selesai; cek keping kekal, id unik, skor cocok dengan event, dan view bisa di-JSON-kan."""
    import json
    import random
    rnd = random.Random(seed)
    cfg = G.clean_settings(cfg_raw)
    names = [f"P{i}" for i in range(n)]
    s = G.init(cfg, names, seed)
    total = Counter({f: j for f, j, _ in G._set(cfg)["isi"]})
    exp, akhir_pasang, langkah, hit = [0] * n, None, 0, Counter()
    while not G.over(s):
        langkah += 1
        assert langkah < 500
        p = G.pending(s)[0]
        v = G.observe(s, p)
        a = None
        if v.get("bisa_tantang") and rnd.random() < 0.5:
            a = G.validate(s, p, {"tantang": True})
        elif s["tunggu_tantang"]:
            a = G.validate(s, p, "terima")
        else:
            papan, rak = s["papan"], s["rak"][p]
            kosong = all(x is None for row in papan for x in row)
            jangkar = [(7, c) for c in range(3, 12)] + [(r, 7) for r in range(3, 12)] if kosong else [
                (r, c) for r in range(N) for c in range(N) if papan[r][c] is None and any(
                    0 <= r + dr < N and 0 <= c + dc < N and papan[r + dr][c + dc] is not None
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            for _ in range(coba):
                r, c = rnd.choice(jangkar)
                dr, dc = rnd.choice([(0, 1), (1, 0)])
                k = rnd.randint(1, min(4, len(rak)))
                if kosong and s["mode"] == "angka":     # langkah pertama: coba 3 keping melewati bintang (mis. 4=4)
                    r, c, dr, dc, k = 7, 6, 0, 1, 3
                for _ in range(rnd.randint(0, k - 1)):
                    if 0 <= r - dr < N and 0 <= c - dc < N and papan[r - dr][c - dc] is None:
                        r, c = r - dr, c - dc
                sel = []
                while len(sel) < k and 0 <= r < N and 0 <= c < N:
                    if papan[r][c] is None:
                        sel.append((r, c))
                    r, c = r + dr, c + dc
                items = []
                for (r, c), t in zip(sel, rnd.sample(rak, len(sel))):
                    pil = {"?": v["pilihan_kosong"], "+/-": ["+", "-"], "×/÷": ["×", "÷"]}.get(t["f"])
                    items.append([r, c, t["id"]] + ([rnd.choice(pil)] if pil else []))
                try:
                    a = G.validate(s, p, {"pasang": items})
                    break
                except ActionError:
                    a = None
            if a is None:
                if len(s["kantong"]) >= v["tukar_min"] and rnd.random() < 0.5:
                    a = G.validate(s, p, {"tukar": [t["id"] for t in rak[:rnd.randint(1, len(rak))]]})
                else:
                    a = G.validate(s, p, "lewat")
        for e in G.apply(s, {p: a}):
            hit[e["jenis"]] += 1
            if e["jenis"] == "sn_pasang":
                exp[p] += e["skor"]
                akhir_pasang = (p, e["skor"])
            elif e["jenis"] == "sn_tantang" and e["hasil"] == "batal":
                exp[akhir_pasang[0]] -= akhir_pasang[1]
            elif e["jenis"] == "sn_akhir":
                for nm, x in e["ubah"].items():
                    exp[names.index(nm)] += x
        hitung = Counter(t["f"] for t in s["kantong"])
        for r in s["rak"]:
            hitung.update(t["f"] for t in r)
        hitung.update(x["f"] for row in s["papan"] for x in row if x)
        assert hitung == total
        ids = [t["id"] for t in s["kantong"]] + [t["id"] for r in s["rak"] for t in r]
        assert len(ids) == len(set(ids))
        assert s["skor"] == exp
        json.dumps(G.full_view(s))
        for q in range(n):
            json.dumps(G.observe(s, q))
    json.dumps(G.reveal(s))
    return hit


def test_simulasi_acak_kata_tantang():
    hit = _sim_acak({"mode": "kata", "tantang": True, "misi": True}, 3, 5, 150)
    assert hit["sn_pasang"] > 20 and hit["sn_tantang"] > 0 and hit["sn_akhir"] == 1


def test_simulasi_acak_angka_tim():
    hit = _sim_acak({"mode": "angka", "tim": True, "papan_acak": True, "pecahan": False}, 4, 3, 400)
    assert hit["sn_pasang"] > 3 and hit["sn_akhir"] == 1


def test_jam_catur_bank_darurat_dan_denda():
    s = mulai(jam_catur=1)
    assert G.batas_waktu(s, 0) == 60.0
    G.pakai_waktu(s, {0: 45.5})
    assert s["jam"][0] == 14.5 and G.batas_waktu(s, 0) == 14.5
    G.pakai_waktu(s, {0: 14.5})
    assert s["jam"][0] == 0 and G.batas_waktu(s, 0) == G.DARURAT      # bank habis: 30 detik per giliran
    G.pakai_waktu(s, {0: 30})
    G.pakai_waktu(s, {0: 31})
    assert s["lewat"][0] == 61 and G.denda_waktu(61) == -20 and G.denda_waktu(60) == -10 and G.denda_waktu(0) == 0
    v = G.public(s)
    assert v["jam"] == {"P0": 0, "P1": 60.0} and v["lewat"] == {"P0": 61}
    sisa = [sum(t["p"] for t in r) for r in s["rak"]]
    ev = []
    G._selesai(s, "lewat", ev)
    assert s["skor"] == [-sisa[0] - 20, -sisa[1]] and s["akhir"]["denda_waktu"] == {"P0": -20}
    assert mulai()["jam"] is None and G.batas_waktu(mulai(), 0) is None


def test_jam_catur_ikut_replay_sudut_pandang():
    from app.games.runner import sudut_sync
    cfg = G.clean_settings({"mode": "angka", "jam_catur": 1})
    s = G.init(cfg, ["A", "B"], 11)
    langkah = []
    for t in (20.0, 61.0, 7.5):
        p = G.pending(s)[0]
        a = G.validate(s, p, "lewat")
        langkah.append({str(p): a, "_jam": {str(p): t}})
        G.pakai_waktu(s, {p: t})
        G.apply(s, {p: a})
    frames = sudut_sync("susun", cfg, ["A", "B"], 11, langkah, 0)
    assert frames[-1]["view"]["jam"] == G.observe(s, 0)["jam"] == {"A": 32.5, "B": 0.0}
    assert frames[-1]["view"]["lewat"] == {}


def test_room_jam_catur_mengganti_timer_giliran(client):
    from .test_hub import until
    with client.websocket_connect("/ws/main") as a, client.websocket_connect("/ws/main") as b:
        a.send_json({"type": "buat", "game": "susun", "nama": "Ani", "settings": {"mode": "angka", "jam_catur": 2}})
        kode = until(a, "masuk")["kode"]
        b.send_json({"type": "gabung", "kode": kode, "nama": "Budi"})
        until(b, "masuk")
        a.send_json({"type": "mulai"})
        ua = until(a, "update")
        ub = until(b, "update")
        giliran, lain, u = (a, b, ua) if ua["my_turn"] else (b, a, ub)
        assert 115 <= u["deadline"] - u["now"] <= 120.5          # bank 2 menit, bukan timer giliran 150 detik
        nama = u["view"]["nama_saya"]
        import time
        time.sleep(0.4)
        giliran.send_json({"type": "aksi", "step": u["step"], "aksi": "lewat"})
        u2 = until(lain, "update", pred=lambda m: m["my_turn"])
        assert 110 <= u2["view"]["jam"][nama] <= 119.7


def test_mahir_persamaan():
    ok = lambda t, bulat=False: cek_persamaan(list(t), bulat)[0]       # noqa: E731
    assert ok(["2", "^", "3", "=", "8"]) and ok(["√", "1", "6", "=", "4"]) and ok(["(", "2", "+", "3", ")", "×", "4", "=", "20"])
    assert ok(["2", "^", "3", "^", "2", "=", "5", "1", "2"])                 # pangkat kanan dulu
    assert ok(["-", "2", "^", "2", "=", "-", "4"]) and ok(["(", "-", "2", ")", "^", "2", "=", "4"])
    akar = ["√", "(", "9", "÷", "4", ")", "=", "3", "÷", "2"]
    assert ok(akar) and not ok(akar, True)
    for t, alasan in ((["2", "(", "3", ")", "=", "6"], "perlu tanda operasi"), (["√", "8", "=", "2"], "tidak menghasilkan"),
                      (["(", "2", "=", "2"], "kurung tidak ditutup"), (["2", ")", "=", "2"], "tidak seimbang"),
                      (["(", ")", "=", "1"], "kurung kosong"), (["0", "^", "0", "=", "1"], "0 tidak boleh"),
                      (["9", "^", "4", "0", "=", "1"], "terlalu besar"), (["2", "^", "-", "1", "=", "1"], "berdampingan")):
        hasil = cek_persamaan(t)
        assert not hasil[0] and alasan in hasil[1], (t, hasil)
    assert cek_persamaan(["2", "^", "(", "-", "1", ")", "=", "1", "÷", "2"], True)[1] == "hasil pangkat harus bilangan bulat"


def test_mahir_keping_dan_langkah():
    s = mulai(mahir=True)
    st = G._set(s["cfg"])
    assert sum(j for _, j, _ in st["isi"]) == 112 and "^" in st["kosong"] and "√" in st["kosong"]
    assert sum(j for _, j, _ in G._set(G.clean_settings({"mode": "angka", "set_angka": "70", "mahir": True}))["isi"]) == 78
    assert "^" not in G._set(mulai()["cfg"])["kosong"]
    p = G.pending(s)[0]
    ids = beri(s, p, ["2", "^", "3", "=", "8"])
    a = G.validate(s, p, {"pasang": [[7, 5 + k, i] for k, i in enumerate(ids)]})
    ev = G.apply(s, {p: a})
    pas = [e for e in ev if e["jenis"] == "sn_pasang"][0]
    assert pas["skor"] > 0 and s["papan"][7][6]["s"] == "^"
    # keping kosong boleh jadi simbol Mahir+, tapi tidak di mode biasa
    s2 = mulai()
    q = G.pending(s2)[0]
    kosong = beri(s2, q, ["?", "1", "6", "=", "4"])
    with pytest.raises(ActionError):
        G.validate(s2, q, {"pasang": [[7, 5, kosong[0], "√"]] + [[7, 6 + k, i] for k, i in enumerate(kosong[1:])]})

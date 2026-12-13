"""Tes Catur: mesin langkah (perft), aturan khusus, akhir game."""

import pytest

from app.games import catur_mesin as cm
from app.games.base import ActionError
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["catur"]


def fen(f):
    """FEN biasa atau Shredder-FEN (hak rokade ditulis huruf kolom benteng, untuk Catur960)."""
    bag = f.split()
    papan = [""] * 8
    for r, row in enumerate(bag[0].split("/")):
        papan[7 - r] = "".join("." * int(ch) if ch.isdigit() else ch for ch in row)
    papan = "".join(papan)
    hak, bt, c960 = "", dict(cm.BENTENG_STANDAR), False
    for ch in bag[2]:
        if ch == "-":
            continue
        if ch in "KQkq":
            hak += ch
            continue
        c960, putih = True, ch.isupper()
        f_ = "abcdefgh".index(ch.lower())
        raja = papan.index("K" if putih else "k") % 8
        h = "K" if f_ > raja else "Q"
        h = h if putih else h.lower()
        hak += h
        bt[h] = (0 if putih else 56) + f_
    return {"papan": papan, "jalan": bag[1], "rokade": "".join(x for x in "KQkq" if x in hak),
            "ep": None if bag[3] == "-" else cm.indeks(bag[3]), "setengah": int(bag[4]), "langkah_ke": int(bag[5]),
            "benteng": bt, "c960": c960}


def perft(pos, d):
    ms = cm.langkah_sah(pos)
    return len(ms) if d == 1 else sum(perft(cm.jalankan(pos, m), d - 1) for m in ms)


@pytest.mark.parametrize("f,hasil", [
    ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", [20, 400, 8902]),
    ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", [48, 2039]),
    ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", [14, 191, 2812]),
    ("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", [6, 264, 9467]),
    ("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", [44, 1486]),
    # Catur960 (Shredder-FEN, daftar perft Scharnagl)
    ("bqnb1rkr/pp3ppp/3ppn2/2p5/5P2/P2P4/NPP1P1PP/BQ1BNRKR w HFhf - 2 9", [21, 528, 12189]),
    ("2nnrbkr/p1qppppp/8/1ppb4/6PP/3PP3/PPP2P2/BQNNRBKR w HEhe - 1 9", [21, 807, 18002]),
    ("b1q1rrkb/pppppppp/3nn3/8/P7/1PPP4/4PPPP/BQNNRKRB w GE - 1 9", [20, 479, 10471]),
])
def test_perft(f, hasil):
    assert [perft(fen(f), d + 1) for d in range(len(hasil))] == hasil


def test_san_dan_notasi_khusus():
    pos = fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    assert cm.san(pos, "e1g1") == "O-O" and cm.san(pos, "e1c1") == "O-O-O"
    pos = fen("4k3/8/8/8/8/8/8/R3K2R w - - 0 1")
    assert cm.san(pos, "a1a8") == "Ra8+" and cm.san(pos, "h1h8") == "Rh8+"
    pos = fen("7k/5Q2/8/8/8/8/8/R6K w - - 0 1")
    assert cm.san(pos, "a1a8") == "Ra8#"
    pos = fen("4k3/1P6/8/8/8/8/8/4K3 w - - 0 1")
    assert cm.san(pos, "b7b8q") == "b8=Q+"
    pos = fen("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1")
    assert "e5d6" in cm.langkah_sah(pos) and cm.san(pos, "e5d6") == "exd6"
    pos = fen("4k3/8/8/8/8/8/8/N1N1K3 w - - 0 1")
    assert cm.san(pos, "a1b3") == "Nab3"


def jalan(s, *ms):
    for m in ms:
        p = G._p_jalan(s)
        G.apply(s, {p: {"langkah": m}})


def test_perft_kedalaman_4():
    assert perft(cm.posisi_awal(), 4) == 197_281


def baru(**cfg):
    return G.init(G.clean_settings({"putih": "pertama", **cfg}), ["A", "B"], 1)


def test_skakmat_kilat_dan_skor():
    s = baru()
    jalan(s, "f2f3", "e7e5", "g2g4", "d8h4")
    assert G.over(s) and s["hasil"] == {"jenis": "skakmat", "pemenang": 1} and G.scores(s) == [0.0, 1.0]
    assert s["riwayat"] == ["f3", "e5", "g4", "Qh4#"]


def test_warna_kedua_dan_validasi():
    s = G.init(G.clean_settings({"putih": "kedua"}), ["A", "B"], 1)
    assert G.pending(s) == [1]
    with pytest.raises(ActionError):
        G.validate(s, 1, {"langkah": "e2e5"})
    assert G.validate(s, 1, "E2E4") == {"langkah": "e2e4"}
    assert "sah" in G.observe(s, 1) and "sah" not in G.observe(s, 0)


def test_promosi_tanpa_huruf_jadi_ratu_dan_menyerah():
    s = baru()
    s["pos"] = fen("8/1P5k/8/8/8/8/8/4K3 w - - 0 1")
    assert G.validate(s, 0, {"langkah": "b7b8"}) == {"langkah": "b7b8q"}
    G.apply(s, {0: {"langkah": "b7b8"}})
    assert s["pos"]["papan"][cm.indeks("b8")] == "Q"
    G.apply(s, {1: {"menyerah": True}})
    assert s["hasil"] == {"jenis": "menyerah", "pemenang": 0}


def test_remis_pat_materi_ulang():
    s = baru()
    s["pos"] = fen("7k/5Q2/8/8/8/8/8/6K1 w - - 0 1")
    jalan(s, "f7g6")
    assert s["hasil"]["jenis"] == "pat" and G.scores(s) == [0.5, 0.5]
    s = baru()
    s["pos"] = fen("7k/8/8/8/8/8/6n1/4K3 w - - 0 1")
    jalan(s, "e1f2", "h8g8", "f2g2")                             # raja makan kuda → materi kurang
    assert s["hasil"]["jenis"] == "materi"
    s = baru()
    jalan(s, "g1f3", "g8f6", "f3g1", "f6g8", "g1f3", "g8f6", "f3g1", "f6g8")
    assert s["hasil"]["jenis"] == "ulang"


def test_bot_dan_default():
    codes = [G.templates[0]["kode"], G.templates[2]["kode"]]
    a = play_sync("catur", {}, ["A", "B"], codes, 3)
    b = play_sync("catur", {}, ["A", "B"], codes, 3)
    assert a["result"] == b["result"] and not [e for lg in a["logs"] for e in lg if "error" in e]
    assert G.over(run_defaults(G, {}, ["A", "B"]))



def test_putih_acak_dari_rng():
    warna = {G.init(G.clean_settings({}), ["A", "B"], seed)["putih"] for seed in range(12)}
    assert warna == {0, 1}
    assert G.clean_settings({})["putih"] == "acak"
    assert G.init(G.clean_settings({}), ["A", "B"], 7)["putih"] == G.init(G.clean_settings({}), ["A", "B"], 7)["putih"]


def test_catur960_susunan_unik_dan_sah():
    semua = {cm.susunan_960(n) for n in range(960)}
    assert len(semua) == 960 and cm.susunan_960(518) == "RNBQKBNR"
    for s in semua:
        assert sorted(s) == sorted("RNBQKBNR")
        g = [i for i, c in enumerate(s) if c == "B"]
        assert g[0] % 2 != g[1] % 2                                # gajah di warna kotak berbeda
        assert s.index("R") < s.index("K") < s.rindex("R")         # raja di antara benteng
    st = G.init(G.clean_settings({"c960": True}), ["A", "B"], 3)
    assert st["pos"]["c960"] and 0 <= st["nomor960"] < 960
    assert st["pos"]["papan"][:8] == cm.susunan_960(st["nomor960"]) and st["pos"]["papan"][56:] == cm.susunan_960(st["nomor960"]).lower()


def test_catur960_rokade():
    # raja b1, benteng a1 & g1: O-O-O = "b1a1" (raja c1, benteng d1); O-O = "b1g1" (raja g1, benteng f1)
    pos = fen("1k6/8/8/8/8/8/8/RK4R1 w GA - 0 1")
    sah = cm.langkah_sah(pos)
    assert "b1a1" in sah and "b1g1" in sah
    a = cm.jalankan(pos, "b1a1")
    assert a["papan"][:8] == "..KR..R." and a["rokade"] == "" and cm.san(pos, "b1a1") == "O-O-O"
    b = cm.jalankan(pos, "b1g1")
    assert b["papan"][:8] == "R....RK." and cm.san(pos, "b1g1") == "O-O"
    # raja sudah di g1, benteng h1: rokade pendek hanya memindah benteng ke f1
    pos = fen("6k1/8/8/8/8/8/8/6KR w H - 0 1")
    assert "g1h1" in cm.langkah_sah(pos)
    assert cm.jalankan(pos, "g1h1")["papan"][:8] == ".....RK."
    # kotak tujuan raja diserang → tidak boleh rokade
    pos = fen("1k4r1/8/8/8/8/8/8/RK4R1 w GA - 0 1")
    assert "b1g1" not in cm.langkah_sah(pos) and "b1a1" in cm.langkah_sah(pos)
    # lewat game: rokade 960 lewat aksi dan hak rokade hilang setelah benteng bergerak
    s = baru(c960=True)
    s["pos"] = fen("rk4r1/pppppppp/8/8/8/8/PPPPPPPP/RK4R1 w GAga - 0 1")
    G.apply(s, {0: {"langkah": "b1g1"}})
    assert s["pos"]["papan"][:8] == "R....RK." and s["riwayat"][-1] == "O-O"
    G.apply(s, {1: {"langkah": "g8h8"}})
    assert "q" in s["pos"]["rokade"] and "k" not in s["pos"]["rokade"]


def test_jam_catur_tambahan_dan_waktu_habis():
    s = baru(jam="3+2")
    assert s["jam"] == [180.0, 180.0] and G.batas_waktu(s, 0) == 180.0
    G.pakai_waktu(s, {0: 10.0})
    G.apply(s, {0: {"langkah": "e2e4"}})
    assert s["jam"][0] == 172.0                                     # 180 − 10 + 2
    G.pakai_waktu(s, {1: 180.0})                                    # bank hitam habis
    G.apply(s, {1: {"langkah": "e7e5"}})
    assert s["hasil"] == {"jenis": "waktu", "pemenang": 0} and G.scores(s) == [1.0, 0.0] and s["riwayat"] == ["e4"]
    # waktu habis tapi lawan tinggal raja → remis
    s = baru(jam="10+0")
    s["pos"] = fen("4k3/8/8/8/8/8/PPPP4/4K3 w - - 0 1")
    G.pakai_waktu(s, {0: 700.0})
    G.apply(s, {0: {"langkah": "a2a3"}})
    assert s["hasil"] == {"jenis": "waktu_remis", "pemenang": None}
    # tanpa jam: timer room biasa
    s = baru(jam="tanpa")
    assert s["jam"] is None and G.batas_waktu(s, 0) is None
    assert G.clean_settings({})["jam"] == "10+0"


def test_tawaran_remis():
    s = baru()
    with pytest.raises(ActionError):
        G.validate(s, 0, {"remis": "terima"})                        # belum ada tawaran
    G.apply(s, {0: {"langkah": "e2e4", "remis": "tawar"}})
    assert s["tawaran"] == 0 and G.observe(s, 1)["tawaran"] == 0
    with pytest.raises(ActionError):
        G.validate(s, 1, {"remis": "tawar"})                         # tawaran lawan belum dijawab
    G.apply(s, {1: {"langkah": "e7e5"}})                             # melangkah = menolak
    assert s["tawaran"] is None
    G.apply(s, {0: {"remis": "tawar"}})                              # tawar saja, giliran tetap
    assert G.pending(s) == [0] and s["tawaran"] == 0
    G.apply(s, {0: {"langkah": "g1f3"}})
    G.apply(s, {1: {"remis": "tolak"}})
    assert s["tawaran"] is None and G.pending(s) == [1]
    G.apply(s, {1: {"langkah": "b8c6", "remis": "tawar"}})
    G.apply(s, {0: {"remis": "terima"}})
    assert s["hasil"] == {"jenis": "sepakat", "pemenang": None} and G.scores(s) == [0.5, 0.5]
    s = baru()
    s["tawar_sisa"][0] = 0
    with pytest.raises(ActionError):
        G.validate(s, 0, {"remis": "tawar"})


def test_default_promosi_ratu():
    s = baru()
    s["pos"] = fen("7k/1P6/8/8/8/8/8/K7 w - - 0 1")
    assert G.default(s, 0) == {"langkah": "b7b8q"}


def test_bot_minimax_menemukan_skakmat():
    s = baru()
    s["pos"] = fen("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
    lib = G.bot_library(s, 0, G.observe(s, 0))
    assert lib["terbaik"](2)["langkah"] == "a1a8" and lib["terbaik"](3)["langkah"] == "a1a8"
    assert lib["langkah_legal"]() == lib["langkah_sah"]() and lib["evaluasi"]() > 400
    assert lib["coba"]("a1a8")["skakmat"] and not lib["tawaran"]()
    assert [t["id"] for t in G.templates] == ["mudah", "sedang", "rakus"]

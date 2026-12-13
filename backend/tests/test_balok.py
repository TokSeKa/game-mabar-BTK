"""Tes Balok Runtuh (sisi server: serangan, antrean sampah, sasaran, kalah, validasi)."""

import pytest

from app.games.base import ActionError
from app.games.g_balok import serangan, tinggi_tumpukan
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["balok"]
KOSONG = "." * 200


def papan_tinggi(h):
    return "." * (200 - 10 * h) + "G" * (10 * h)


def lap(hapus=0, papan=KOSONG, terima=0, dari=0):
    return {"papan": papan, "hapus": hapus, "terima": terima, "dari": dari}


def baru(n=3, **cfg):
    return G.init(G.clean_settings(cfg), [chr(65 + i) for i in range(n)], 5)


def test_rumus_serangan_dan_combo():
    assert [serangan(h, 1) for h in range(5)] == [0, 0, 1, 2, 4]
    assert serangan(1, 2) == 1 and serangan(4, 3) == 5 and serangan(0, 5) == 0
    s = baru(2)
    G.apply(s, {0: {"kunci": [lap(1), lap(1), lap(2)]}})           # combo 1, 2, 3 → 0 + 1 + 2
    assert s["kirim"][0] == 3 and s["masuk"][1] == 3 and s["combo"][0] == 3
    G.apply(s, {0: {"kunci": lap(0)}})
    assert s["combo"][0] == 0


def test_antrean_sampah_dikurangi_serangan_sendiri():
    s = baru(2)
    G.apply(s, {0: {"kunci": lap(4)}})                              # A kirim 4 ke B
    assert len(s["sampah"][1]) == 4 and len(set(s["sampah"][1])) == 1  # satu lubang per kiriman
    G.apply(s, {1: {"kunci": lap(3)}})                              # B hapus 3 → 2 menahan 2 sampah, tidak menyerang
    assert len(s["sampah"][1]) == 2 and s["keluar"][1] == 2 and s["kirim"][1] == 0
    G.apply(s, {1: {"kunci": lap(4)}})                              # 4 → tahan 2, sisa 2 ke A (combo ke-2 → +1 = 5 − 2 = 3)
    assert s["sampah"][1] == [] and s["masuk"][0] == 3
    v = G.observe(s, 0)
    assert v["antre"]["mulai"] == 0 and len(v["antre"]["lubang"]) == 3 and v["penyerang"] == 1


def test_terima_sampah_pakai_indeks_global():
    s = baru(2)
    G.apply(s, {0: {"kunci": lap(4)}})
    assert s["masuk"][1] == 4
    G.apply(s, {1: {"kunci": lap(0, terima=3, dari=0)}})
    assert s["keluar"][1] == 3 and len(s["sampah"][1]) == 1 and s["terima"][1] == 3
    G.apply(s, {1: {"kunci": lap(0, terima=3, dari=0)}})            # laporan ganda: tidak membuang lagi
    assert s["keluar"][1] == 3
    G.apply(s, {1: {"kunci": lap(0, terima=5, dari=3)}})            # melebihi antrean: dibatasi
    assert s["keluar"][1] == 4 and s["sampah"][1] == []


def test_mode_sasaran():
    s = baru(4)
    s["papan"][2] = papan_tinggi(15)
    s["papan"][3] = papan_tinggi(5)
    G.apply(s, {0: {"sasaran": "terlemah"}})
    G.apply(s, {0: {"kunci": lap(2)}})
    assert s["masuk"][2] == 1
    G.apply(s, {3: {"kunci": lap(2)}})                              # D menyerang (acak)
    korban = s["sasaran_akhir"][3]
    G.apply(s, {korban: {"sasaran": "penyerang"}})
    G.apply(s, {korban: {"kunci": lap(4)}})
    assert s["sasaran_akhir"][korban] == 3
    with pytest.raises(ActionError):
        G.validate(s, 0, {"sasaran": "semua"})
    a = baru(4)
    tujuan = set()
    for _ in range(12):
        G.apply(a, {0: {"kunci": lap(2)}})
        tujuan.add(a["sasaran_akhir"][0])
    assert tujuan <= {1, 2, 3} and len(tujuan) >= 2                # acak dari rng, tidak ke diri sendiri


def test_kalah_peringkat_dan_selesai():
    s = baru(3)
    G.apply(s, {1: {"kalah": True}})
    assert not s["hidup"][1] and G.pending(s) == [0, 2]
    with pytest.raises(ActionError):
        G.validate(s, 1, {"kunci": lap()})
    G.apply(s, {0: {"kunci": [lap(2)], "kalah_setelah": True}})
    assert G.over(s) and s["kalah_urut"] == [1, 0]
    assert G.scores(s) == [2.0, 1.0, 3.0] and G._peringkat(s) == [2, 3, 1]


def test_solo_skor_baris():
    s = baru(1)
    G.apply(s, {0: {"kunci": [lap(4), lap(1)]}})
    assert not G.over(s) and s["kirim"][0] == 0
    G.apply(s, {0: {"kalah": True}})
    assert G.over(s) and G.scores(s) == [5.0]


def test_validasi_laporan():
    s = baru(2)
    for a in ({}, {"kunci": {}}, {"kunci": lap(papan="x" * 200)}, {"kunci": lap(papan="." * 199)}, {"kunci": lap(5)},
              {"kunci": [lap()] * 13}, {"kunci": lap(terima=-1)}, {"kunci": []}, {"sasaran": None}):
        with pytest.raises(ActionError):
            G.validate(s, 0, a)
    assert G.validate(s, 0, {"kunci": lap(2)})["kunci"][0]["hapus"] == 2
    assert tinggi_tumpukan(papan_tinggi(7)) == 7 and tinggi_tumpukan(KOSONG) == 0


def test_default_pengaman_kalah():
    s = baru(2)
    for _ in range(4):
        G.apply(s, {0: G.default(s, 0)})
    assert s["hidup"][0]
    G.apply(s, {0: {"kunci": lap()}})                               # aksi biasa mengatur ulang hitungan diam
    for _ in range(5):
        G.apply(s, {0: G.default(s, 0)})
    assert not s["hidup"][0] and G.over(s)
    assert G.over(run_defaults(G, G.clean_settings({}), ["A", "B", "C"]))


def test_benih_sama_untuk_semua_dan_deterministik():
    a, b = baru(3), baru(3)
    assert a["benih"] == b["benih"] and 0 <= a["benih"] < 2**31
    assert G.observe(a, 0)["benih"] == G.observe(a, 2)["benih"]
    assert G.mandiri and not G.bot and G.sembunyi_timer

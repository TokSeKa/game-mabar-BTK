"""Tes kanvas bersama + Coret Berantai (gaya Gartic Phone)."""

import json

import pytest

from app.games.base import ActionError
from app.games.g_coret import TIDAK_MENEBAK, bank_kalimat
from app.games.kanvas import bersihkan_ops
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["coret"]
GARIS = {"t": "g", "w": 0, "s": 1, "p": [10, 10, 200, 150, 400.4, 300]}


def mulai(n=4, cfg=None):
    return G.init(G.clean_settings(cfg or {}), [f"P{i}" for i in range(n)], 5)


# ---------------------------------------------------------------- kanvas
def test_kanvas_ops_sah_dirapikan():
    ops = bersihkan_ops([GARIS, {"t": "i", "w": 5, "x": 100, "y": 80}, {"t": "h"}], 60_000)
    assert ops == [{"t": "g", "w": 0, "s": 1, "p": [10, 10, 200, 150, 400, 300]}, {"t": "i", "w": 5, "x": 100, "y": 80},
                   {"t": "h"}]
    assert bersihkan_ops([], 100) == []


@pytest.mark.parametrize("buruk", [
    "x", [None], [{"t": "z"}], [{"t": "g", "w": 0, "s": 1, "p": [1]}], [{"t": "g", "w": 99, "s": 1, "p": [1, 2]}],
    [{"t": "g", "w": 0, "s": 3, "p": [1, 2]}], [{"t": "g", "w": 0, "s": 0, "p": [801, 2]}], [{"t": "g", "w": 0, "s": 0, "p": [1, 601]}],
    [{"t": "g", "w": 0, "s": 0, "p": [-1, 2]}], [{"t": "g", "w": 0, "s": 0, "p": ["a", 2]}], [{"t": "g", "w": 0, "s": 0, "p": [True, 2]}],
    [{"t": "g", "w": 0, "s": 0, "p": [float("nan"), 2]}], [{"t": "i", "w": 0, "x": 900, "y": 1}], [{"t": "i", "w": None, "x": 1, "y": 1}],
])
def test_kanvas_menolak_op_rusak(buruk):
    assert bersihkan_ops(buruk, 60_000) is None


def test_kanvas_batas_ukuran_dan_jumlah_op():
    besar = [{"t": "g", "w": 0, "s": 0, "p": list(range(0, 600)) * 2}] * 30
    assert len(json.dumps(besar)) > 60_000 and bersihkan_ops(besar, 60_000) is None
    assert bersihkan_ops([{"t": "h"}] * 2001, 10**7) is None
    assert bersihkan_ops([{"t": "h"}] * 2000, 10**7) is not None


# ---------------------------------------------------------------- rotasi & langkah
@pytest.mark.parametrize("n", range(4, 13))
def test_rotasi_tidak_pernah_rantai_sendiri(n):
    total = G.total_langkah(G.clean_settings({}), n)
    assert total == n
    for j in range(total):
        dipegang = [G.rantai_dipegang(n, p, j) for p in range(n)]
        assert sorted(dipegang) == list(range(n))          # tiap rantai dipegang tepat satu orang
        if j >= 1:
            assert all(dipegang[p] != p for p in range(n))


def test_jenis_langkah_selang_seling_dan_jumlah_bisa_dikurangi():
    assert [G.jenis(j) for j in range(6)] == ["tulis", "gambar", "tebak", "gambar", "tebak", "gambar"]
    assert G.total_langkah(G.clean_settings({"langkah": "setengah"}), 9) == 5
    assert G.total_langkah(G.clean_settings({"langkah": "setengah"}), 4) == 3
    assert G.total_langkah(G.clean_settings({"langkah": "3"}), 8) == 3
    assert G.total_langkah(G.clean_settings({"langkah": "12"}), 5) == 5


def test_alur_lengkap_dan_waktu_per_jenis():
    s = mulai(4, {"waktu_tulis": 30, "waktu_gambar": 70, "waktu_tebak": 25, "waktu_album": 100})
    assert G.batas_waktu(s, 0) == 30
    G.apply(s, {p: {"teks": f"kalimat {p}"} for p in range(4)})
    assert s["j"] == 1 and G.batas_waktu(s, 0) == 70
    v = G.observe(s, 1)
    assert v["tugas"] == "gambar" and v["sumber"] == {"jenis": "tulis", "isi": "kalimat 0"}
    G.apply(s, {p: {"gambar": [GARIS]} for p in range(4)})
    assert G.batas_waktu(s, 0) == 25 and G.observe(s, 2)["sumber"]["jenis"] == "gambar"
    G.apply(s, {p: {"teks": f"tebakan {p}"} for p in range(4)})
    G.apply(s, {p: {"gambar": []} for p in range(4)})
    assert s["fase"] == "album" and G.batas_waktu(s, 0) == 100
    assert [len(r) for r in s["rantai"]] == [4, 4, 4, 4]
    assert [it["oleh"] for it in s["rantai"][0]] == [0, 1, 2, 3]


def test_default_dari_bank_kalimat_dan_tidak_menebak():
    s = mulai(4)
    a = G.default(s, 2)
    assert a["teks"] in bank_kalimat() and len(bank_kalimat()) >= 140
    G.apply(s, {0: {"teks": "   "}, 1: {"teks": "abc"}})       # kosong/tidak mengirim → kalimat bank
    assert s["rantai"][0][0]["isi"] in bank_kalimat() and s["rantai"][1][0]["isi"] == "abc"
    G.apply(s, {})
    assert G.default(s, 0) == {"teks": TIDAK_MENEBAK}
    G.apply(s, {})
    assert s["rantai"][0][2]["isi"] == TIDAK_MENEBAK and s["rantai"][0][1]["isi"] == []


def test_validasi_teks_dan_gambar():
    s = mulai(4)
    with pytest.raises(ActionError):
        G.validate(s, 0, {"teks": ""})
    with pytest.raises(ActionError):
        G.validate(s, 0, "halo")
    assert len(G.validate(s, 0, {"teks": "x" * 200})["teks"]) == 80
    assert G.validate(s, 0, {"teks": "  a   b "})["teks"] == "a b"
    G.apply(s, {})
    with pytest.raises(ActionError):
        G.validate(s, 0, {"gambar": [{"t": "z"}]})
    assert G.validate(s, 0, {"gambar": [GARIS]})["gambar"][0]["p"][4] == 400


def test_privasi_observe_tidak_membocorkan_rantai_lain():
    s = mulai(5)
    G.apply(s, {p: {"teks": f"rahasia {p}"} for p in range(5)})
    v = G.observe(s, 3)
    teks = json.dumps(v)
    assert "rahasia 2" in teks and all(f"rahasia {k}" not in teks for k in (0, 1, 3, 4))
    assert "rantai" not in G.public(s) and "rantai" in G.full_view(s)
    assert "rantai" not in G.frame_view(s)


def _sampai_album(n=4):
    s = mulai(n)
    while s["fase"] == "main":
        G.apply(s, {p: G.default(s, p) for p in range(n)})
    return s


def test_suka_aturan_skor_dan_tiebreak():
    s = _sampai_album(4)
    # rantai 0: item 0 oleh P0, item 1 oleh P1, item 2 oleh P2, item 3 oleh P3
    for buruk in [{"suka": [[0, 0]]}, {"suka": [[0, 1], [0, 1]]}, {"suka": [[9, 0]]}, {"suka": [[0, 1], [0, 2], [0, 3], [1, 0]]},
                  {"suka": "x"}, {"suka": [[0]]}]:
        with pytest.raises(ActionError):
            G.validate(s, 0, buruk)
    G.apply(s, {0: {"suka": [[0, 1], [0, 2], [1, 1]]}, 1: {"suka": [[0, 2]]}, 2: {"suka": [[0, 1]]}, 3: {"suka": []}})
    assert G.over(s)
    # [1, 1] = rantai 1 item 1 → oleh P2
    assert s["skor"] == [0, 2, 3, 0]
    r = G.result(s)
    assert r["ranking"] == [2, 1, 0, 3]                 # seri 0 poin: urutan kursi
    assert G.reveal(s)["suka_item"] == {"0:1": 2, "0:2": 2, "1:1": 1}
    assert G.public(s)["suka_item"]["0:2"] == 2


@pytest.mark.parametrize("n", [4, 7, 12])
def test_aksi_bawaan_menyelesaikan_game(n):
    s = run_defaults(G, {}, [f"P{i}" for i in range(n)])
    assert s["selesai"] and len(s["rantai"][0]) == n

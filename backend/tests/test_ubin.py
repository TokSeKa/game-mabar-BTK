"""Tes Ubin Keraton (gaya Azul)."""

import pytest

from app.games.base import ActionError
from app.games.g_ubin import bonus_akhir, kolom, poin_pasang
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["ubin"]


def mulai(n=2):
    return G.init(G.clean_settings({}), [f"P{i}" for i in range(n)], 6)


def kosong():
    return [[False] * 5 for _ in range(5)]


def test_awal_pabrik_dan_pola_dinding():
    for n, f in ((2, 5), (3, 7), (4, 9)):
        s = mulai(n)
        assert len(s["pabrik"]) == f and all(len(x) == 4 for x in s["pabrik"]) and len(s["kantong"]) == 100 - 4 * f
    assert [kolom(0, w) for w in range(5)] == [0, 1, 2, 3, 4] and [kolom(1, w) for w in range(5)] == [1, 2, 3, 4, 0]


def test_poin_sambungan():
    d = kosong()
    assert poin_pasang(d, 2, 2) == 1
    d[2][1] = d[2][3] = True
    assert poin_pasang(d, 2, 2) == 3
    d[1][2] = True
    assert poin_pasang(d, 2, 2) == 3 + 2
    d2 = kosong()
    d2[0][4] = d2[1][4] = True
    assert poin_pasang(d2, 2, 4) == 3


def test_ambil_dari_pabrik_sisa_ke_tengah_dan_token():
    s = mulai()
    s["pabrik"][0] = [0, 0, 1, 3]
    G.apply(s, {0: {"dari": 0, "warna": 0, "ke": 1}})
    assert s["pm"][0]["pola"][1] == [0, 2] and sorted(s["tengah"]) == [1, 3] and s["pabrik"][0] == []
    G.apply(s, {1: {"dari": "tengah", "warna": 1, "ke": 0}})
    assert s["pm"][1]["lantai"] == ["token"] and not s["token_di_tengah"] and s["pembuka"] == 1
    assert s["tengah"] == [3]


def test_validasi_baris_dan_ubin_jatuh():
    s = mulai()
    s["pabrik"][0] = [2, 2, 2, 4]
    pm = s["pm"][0]
    pm["pola"][1] = [1, 1]
    pm["dinding"][3][kolom(3, 2)] = True
    for ke in (1, 3):
        with pytest.raises(ActionError):
            G.validate(s, 0, {"dari": 0, "warna": 2, "ke": ke})
    with pytest.raises(ActionError):
        G.validate(s, 0, {"dari": 0, "warna": 0, "ke": 0})
    G.apply(s, {0: {"dari": 0, "warna": 2, "ke": 0}})
    assert pm["pola"][0] == [2, 1] and pm["lantai"] == [2, 2]


def test_akhir_ronde_skor_lantai_minimal_nol():
    s = mulai()
    pm = s["pm"][0]
    pm["pola"][0] = [0, 1]
    pm["pola"][2] = [3, 3]
    pm["lantai"] = ["token", 1, 1]
    pm["skor"] = 0
    s["pabrik"] = [[] for _ in s["pabrik"]]
    s["tengah"] = [4]
    G.apply(s, {s["giliran"]: {"dari": "tengah", "warna": 4, "ke": "lantai"}})
    # P0 memasang 2 ubin terpisah (1 + 1 = 2 poin), lantai −1 −1 −2 = −4 → skor 0 (bukan negatif)
    assert pm["dinding"][0][0] and pm["dinding"][2][kolom(2, 3)] and pm["skor"] == 0
    assert pm["pola"][0] == [None, 0] and pm["lantai"] == [] and s["ronde"] == 2
    assert s["kotak"].count(3) == 2 and s["kotak"].count(1) == 2


def test_akhir_game_dan_bonus():
    d = kosong()
    d[0] = [True] * 5
    for r in range(5):
        d[r][0] = True
        d[r][kolom(r, 2)] = True
    assert bonus_akhir(d) == (1, 1, 1, 2 + 7 + 10)
    s = mulai()
    pm = s["pm"][1]
    pm["dinding"][4] = [True, True, True, True, False]
    w = next(w for w in range(5) if kolom(4, w) == 4)
    pm["pola"][4] = [w, 5]
    s["pabrik"] = [[] for _ in s["pabrik"]]
    s["tengah"] = [0]
    G.apply(s, {s["giliran"]: {"dari": "tengah", "warna": 0, "ke": "lantai"}})
    assert G.over(s) and s["riwayat"][-1]["rekap"][1]["bonus"]["baris"] == 1


def test_isi_ulang_dari_kotak():
    s = mulai()
    s["kotak"], s["kantong"] = [1, 2, 3, 4, 0] * 4, [0, 1]
    s["pabrik"] = [[] for _ in s["pabrik"]]
    s["tengah"] = [2]
    G.apply(s, {s["giliran"]: {"dari": "tengah", "warna": 2, "ke": "lantai"}})
    assert sum(len(f) for f in s["pabrik"]) == 20 and s["n_kocok"] == 1


@pytest.mark.parametrize("n", [2, 3, 4])
def test_bot_dan_default(n):
    codes = [G.templates[i % 3]["kode"] for i in range(n)]
    a = play_sync("ubin", {}, [f"B{i}" for i in range(n)], codes, 5)
    b = play_sync("ubin", {}, [f"B{i}" for i in range(n)], codes, 5)
    assert a["result"] == b["result"] and not [e for lg in a["logs"] for e in lg if "error" in e]
    assert G.over(run_defaults(G, {}, [f"P{i}" for i in range(n)]))

"""Tes Congklak."""

import pytest

from app.games.base import ActionError
from app.games.g_congklak import lumbung, seberang, simulasi
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["congklak"]


def papan(p0, s0, p1, s1):
    return list(p0) + [s0] + list(p1) + [s1]


def test_awal_dan_seberang():
    s = G.init(G.clean_settings({}), ["A", "B"], 1)
    assert s["papan"] == [7] * 7 + [0] + [7] * 7 + [0]
    assert seberang(0) == 14 and seberang(6) == 8 and lumbung(0) == 7 and lumbung(1) == 15


def test_berakhir_di_lumbung_main_lagi():
    b, lagi, c = simulasi(papan([0, 0, 0, 0, 0, 0, 1], 0, [1] * 7, 0), 0, 6, True, True)
    assert lagi and b[7] == 1 and c[-1]["akhir"] == "lumbung"


def test_lumbung_lawan_dilewati():
    b, lagi, _ = simulasi(papan([0] * 6 + [9], 0, [0] * 7, 5), 0, 6, False, False)
    # 9 biji: lumbung P0 + 7 lubang P1 + (lumbung P1 dilewati) lubang P0 nomor 0
    assert b[15] == 5 and b[7] == 1 and b[8:15] == [1] * 7 and b[0] == 1 and not lagi


def test_berantai_dan_tembak():
    # P0 main dari lubang 0 (1 biji) → jatuh di lubang 1 berisi 2 → ambil 3, sebar ke 2,3,4 → lubang 4 kosong milik P0 → tembak seberang (10)
    awal = papan([1, 2, 0, 0, 0, 0, 0], 0, [0, 0, 0, 0, 0, 0, 0], 0)
    awal[seberang(4)] = 5
    b, lagi, c = simulasi(awal, 0, 0, True, True)
    assert [x["akhir"] for x in c] == ["berantai", "tembak"] and b[7] == 6 and b[4] == 0 and b[seberang(4)] == 0 and not lagi
    b2, _, c2 = simulasi(awal, 0, 0, False, True)                 # tanpa berantai: berhenti di lubang 1 yang berisi
    assert c2[-1]["akhir"] == "mati" and b2[1] == 3


def test_validasi_dan_akhir_game():
    s = G.init(G.clean_settings({}), ["A", "B"], 1)
    with pytest.raises(ActionError):
        G.validate(s, 1, {"lubang": 0})
    s["papan"] = papan([0] * 6 + [1], 40, [0] * 7, 50)
    s["papan"][8] = 7
    with pytest.raises(ActionError):
        G.validate(s, 0, {"lubang": 0})
    G.apply(s, {0: {"lubang": 6}})                                # masuk lumbung, main lagi, tapi lubang P0 kosong → selesai
    assert G.over(s) and G.scores(s) == [41.0, 57.0]


def test_bot_dan_default():
    for cfg in ({}, {"berantai": False}, {"biji": 4, "tembak": False}):
        codes = [G.templates[0]["kode"], G.templates[1]["kode"]]
        a = play_sync("congklak", cfg, ["A", "B"], codes, 3)
        assert sum(a["result"]["skor"]) == 14 * G.clean_settings(cfg)["biji"]
        assert not [e for lg in a["logs"] for e in lg if "error" in e]
        assert G.over(run_defaults(G, cfg, ["A", "B"]))


def test_tembak_seberang_kosong_tidak_terjadi():
    # biji terakhir di lubang kosong milik sendiri tapi lubang seberang kosong → giliran selesai, biji tetap di situ
    awal = papan([1, 0, 0, 0, 0, 0, 0], 0, [0] * 7, 0)
    b, lagi, c = simulasi(awal, 0, 0, True, True)
    assert c[-1]["akhir"] == "mati" and b[1] == 1 and b[7] == 0 and not lagi
    assert c[-1]["jejak"] == [1]


def test_multi_ronde_dan_bergantian():
    s = G.init(G.clean_settings({"ronde": 2}), ["A", "B"], 1)
    s["papan"] = papan([0] * 6 + [1], 40, [0] * 6 + [7], 50)
    G.apply(s, {0: {"lubang": 6}})
    assert not G.over(s) and s["ronde"] == 2 and s["giliran"] == 1 and s["total"] == [41, 57]
    assert s["papan"] == [7] * 7 + [0] + [7] * 7 + [0]
    v = G.observe(s, 1)
    assert v["ronde"] == 2 and v["ronde_maks"] == 2 and v["sah"] == list(range(7))


def test_template_sulit_mengalahkan_mudah():
    T = {t["id"]: t["kode"] for t in G.templates}
    assert [t["id"] for t in G.templates] == ["mudah", "sedang", "sulit"]
    menang = 0
    for seed in (1, 2, 3):
        a = play_sync("congklak", {}, ["A", "B"], [T["sulit"], T["mudah"]], seed)
        assert not [e for lg in a["logs"] for e in lg if "error" in e]
        menang += a["result"]["skor"][0] > a["result"]["skor"][1]
    assert menang >= 2

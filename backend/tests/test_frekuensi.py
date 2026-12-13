"""Tes Satu Frekuensi (gaya Wavelength)."""

import json

import pytest

from app.games.base import ActionError
from app.games.g_frekuensi import bank_skala, bersih_skala, poin_jarak
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["frekuensi"]


def mulai(n=4, **cfg):
    return G.init(G.clean_settings(cfg), [f"P{i}" for i in range(n)], 9)


def test_zona_poin_dan_tepiannya():
    assert [poin_jarak(50, x) for x in (50, 54, 46, 55, 62, 63, 70, 71, 0)] == [4, 4, 4, 3, 3, 2, 2, 0, 0]


def test_bank_dan_skala_kustom():
    assert len(bank_skala()) >= 150 and all(len(x) == 2 for x in bank_skala())
    assert bersih_skala("Dingin | Panas\nrusak\nA|B\nDingin | Panas\n" + "x" * 40 + " | y") == "Dingin | Panas\nA | B"
    s = mulai(sumber="kustom", skala="Kecil | Besar\nLambat | Cepat\nSepi | Ramai")
    assert sorted(map(tuple, s["urut_skala"])) == [("Kecil", "Besar"), ("Lambat", "Cepat"), ("Sepi", "Ramai")]


def test_mode_otomatis_dan_tim_rata():
    assert mulai(3)["koop"] and not mulai(4)["koop"]
    s = mulai(7)
    assert sorted(len(t) for t in s["tim"]) == [3, 4] and sorted(sum(s["tim"], [])) == list(range(7))
    assert mulai(6, mode="koop")["koop"] and mulai(3, mode="tim")["koop"]       # tim butuh ≥ 4 pemain
    assert G.result(run_defaults(G, {}, ["A", "B", "C"])).get("koop") is True
    assert "koop" not in G.result(run_defaults(G, {}, ["A", "B", "C", "D"]))


def jalan_ronde(s, petunjuk, posisi, arah=None):
    G.apply(s, {s["pemberi"]: {"petunjuk": petunjuk}})
    peneb = G._penebak(s)
    G.apply(s, {peneb[0]: {"geser": posisi}})
    G.apply(s, {peneb[-1]: {"kunci": True}})
    for i, q in enumerate(G._lawan(s)):
        G.apply(s, {q: {"arah": (arah or [None])[i % len(arah or [None])]}})


def test_satu_ronde_tim_poin_dan_arah_lawan():
    s = mulai(4)
    t, pemberi = s["giliran_tim"], s["pemberi"]
    target = s["target"]
    assert G.pending(s) == [pemberi] and "target" in G.observe(s, pemberi)
    lain = [p for p in range(4) if p != pemberi]
    assert all("target" not in G.observe(s, p) for p in lain) and '"target":' not in json.dumps(G.public(s))
    with pytest.raises(ActionError):
        G.validate(s, lain[0], {"geser": 10})
    pos = min(100, target + 8)
    salah_arah = "kiri" if target < pos else "kanan"
    jalan_ronde(s, "kopi tubruk", pos, ["kanan" if salah_arah == "kiri" else "kiri"])
    r = s["riwayat"][-1]
    assert r["poin"] == poin_jarak(target, pos) and r["petunjuk"] == "kopi tubruk"
    assert s["skor_tim"][t] == r["poin"] and s["skor_tim"][1 - t] == 0 and not r["arah_benar"]
    assert s["giliran_tim"] == 1 - t and s["ronde"] == 2 and s["fase"] == "petunjuk"


def test_lawan_benar_dapat_satu_dan_jarum_bersama():
    s = mulai(4)
    t, target = s["giliran_tim"], s["target"]
    G.apply(s, {s["pemberi"]: {"petunjuk": "x"}})
    peneb = G._penebak(s)
    pos = 0 if target > 50 else 100
    G.apply(s, {peneb[0]: {"geser": 30}})
    G.apply(s, {peneb[0]: {"geser": pos}})
    assert s["jarum"] == pos and s["penggeser"] == peneb[0]
    G.apply(s, {peneb[0]: {"kunci": True}})
    assert s["fase"] == "arah" and sorted(G.pending(s)) == sorted(s["tim"][1 - t])
    benar = "kiri" if target < pos else "kanan"
    for q in G._lawan(s):
        G.apply(s, {q: {"arah": benar}})
    assert s["skor_tim"][1 - t] == 1 and s["riwayat"][-1]["arah_benar"]


def test_rotasi_pemberi_dan_menang_tim():
    s = mulai(4, target_poin=5)
    pemberi = []
    while not G.over(s):
        pemberi.append(s["pemberi"])
        jalan_ronde(s, "x", s["target"])          # tepat → 4 poin
    assert len(set(pemberi)) >= 2 and max(s["skor_tim"]) >= 5 and s["skor_tim"][0] != s["skor_tim"][1]
    r = G.result(s)
    assert r["skor"][r["ranking"][0]] >= 5


def test_koop_dua_pemain_menang_kalah():
    s = mulai(2, ronde_koop=3)
    assert s["koop"] and G._lawan(s) == []
    pem = []
    while not G.over(s):
        pem.append(s["pemberi"])
        jalan_ronde(s, "x", s["target"])
    assert pem == [pem[0], 1 - pem[0], pem[0]] and s["menang"] is True and G.result(s)["skor_tim"] == 12
    s = mulai(2, ronde_koop=3)
    while not G.over(s):
        jalan_ronde(s, "x", 0 if s["target"] > 50 else 100)
    assert s["menang"] is False and G.result(s)["menang"] is False


def test_default_menyelesaikan_game():
    for n in (2, 3, 4, 7, 12):
        assert G.over(run_defaults(G, {}, [f"P{i}" for i in range(n)]))

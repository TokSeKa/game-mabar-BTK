"""Tes Adu Ketik."""

import pytest

from app.games.base import ActionError
from app.games.g_ketik import daftar_kalimat, daftar_kata, kecepatan, ketepatan
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["ketik"]


def mulai(n=3, **cfg):
    s = G.init(G.clean_settings(cfg), [f"P{i}" for i in range(n)], 4)
    for p in range(n):
        G.apply(s, {p: {"siap": True}})
    return s


def test_data_dan_teks_deterministik():
    assert len(daftar_kata()) >= 900 and len(set(daftar_kata())) == len(daftar_kata())
    assert len(daftar_kalimat()) >= 50 and all(140 <= len(k) <= 260 for k in daftar_kalimat())
    a, b = mulai(), mulai()
    assert a["teks"] == b["teks"] and len(a["teks"].split()) == 40
    assert mulai(mode="kalimat")["teks"] in daftar_kalimat()
    assert any(ch.isdigit() for ch in mulai(mode="angka")["teks"])


def test_rumus_kecepatan_dan_ketepatan():
    assert kecepatan(300, 60000) == 60.0 and kecepatan(150, 30000) == 60.0
    assert ketepatan(90, 100) == 90.0 and ketepatan(0, 0) == 0.0


def test_siap_lalu_jalan():
    s = G.init(G.clean_settings({}), ["A", "B"], 1)
    assert s["fase"] == "siap"
    G.apply(s, {0: {"siap": True}})
    assert G.pending(s) == [1]
    G.apply(s, {1: {"siap": True}})
    assert s["fase"] == "jalan" and G.pending(s) == [0, 1]


def test_validasi_maju_dan_selesai():
    s = mulai(2)
    L = len(s["teks"])
    G.apply(s, {0: {"maju": 30, "ms": 5000}})
    assert s["progres"][0] == 30
    for buruk in ({"maju": 10, "ms": 1}, {"maju": L + 1, "ms": 1}, {"selesai": 100, "ketik": L}):
        with pytest.raises(ActionError):
            G.validate(s, 0, buruk)
    assert G.validate(s, 0, {"selesai": 999999, "ketik": 10, "maju": 40})["selesai"] == 90000


def test_poin_urutan_selesai_dan_progres():
    s = mulai(4)
    L = len(s["teks"])
    G.apply(s, {2: {"selesai": 30000, "salah": 2, "ketik": L + 2}})
    G.apply(s, {0: {"selesai": 40000, "salah": 0, "ketik": L}})
    G.apply(s, {1: {"maju": 50, "ms": 90000}})                    # waktu habis di browser → selesai dengan progres
    G.apply(s, {3: {"maju": 80, "ms": 60000}})
    G.apply(s, {3: {"selesai": 90000, "ketik": 90, "maju": 80}})
    r = s["riwayat"][-1]
    assert r["urut"] == [2, 0, 3, 1] and s["poin"] == [7, 4, 10, 5]
    h = r["hasil"]["2"]
    assert h["kpm"] == kecepatan(L, 30000) and h["tepat"] == ketepatan(L, L + 2)
    assert s["ronde"] == 2 and s["fase"] == "siap"


def test_default_menyelesaikan_game():
    for n in (1, 2, 12):
        s = run_defaults(G, {"ronde": 2}, [f"P{i}" for i in range(n)])
        assert G.over(s) and len(s["riwayat"]) == 2

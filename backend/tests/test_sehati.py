"""Tes Sehati (gaya The Mind): kerja sama, real-time (mode mandiri)."""

import json

from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["sehati"]


def meja(tangan, nyawa=2, bintang=1, level=1):
    n = len(tangan)
    s = G.init(G.clean_settings({}), [f"P{i}" for i in range(n)], 3)
    s.update(tangan=[sorted(t) for t in tangan], fase="main", nyawa=nyawa, bintang=bintang, level=level)
    return s


def test_awal_level_wajib_siap_dan_target():
    s = G.init(G.clean_settings({}), ["A", "B", "C"], 1)
    assert s["target"] == 10 and s["nyawa"] == 3 and s["bintang"] == 1 and s["fase"] == "siap"
    assert [len(t) for t in s["tangan"]] == [1, 1, 1]
    G.apply(s, {0: {"siap": True}})
    assert G.pending(s) == [1, 2]
    G.apply(s, {1: {"siap": True}})
    G.apply(s, {2: {"taruh": True}})              # salah fase → aksi bawaan "siap"
    assert s["fase"] == "main"


def test_urutan_benar_naik_level_dan_bonus():
    s = meja([[10, 40], [20, 30]], level=2)
    for p in (0, 1, 1, 0):
        G.apply(s, {p: {"taruh": True}})
    assert s["level"] == 3 and s["bintang"] == 2 and s["nyawa"] == 2 and s["fase"] == "siap"
    assert s["riwayat"][-1] == {"level": 2, "salah": 0, "bonus": "bintang"}


def test_salah_urutan_buang_kartu_kecil_dan_nyawa():
    s = meja([[10, 50], [20, 30, 90]], nyawa=2)
    ev = G.apply(s, {1: {"taruh": True}})         # 20 padahal 10 masih di tangan P0
    assert s["nyawa"] == 1 and s["meja"] == 20 and s["tangan"][0] == [50]
    assert ev[0]["jenis"] == "sh_salah" and ev[0]["dibuang"] == [{"p": "P0", "kartu": 10}]
    G.apply(s, {0: {"taruh": True}})              # 50 padahal 30 masih ada → nyawa habis
    assert G.over(s) and s["menang"] is False
    r = G.result(s)
    assert r["koop"] and r["menang"] is False and r["skor_tim"] == 0


def test_bintang_semua_setuju_dan_batal():
    s = meja([[10, 50], [20, 30]])
    G.apply(s, {0: {"bintang": True}})
    assert s["usul"] == [0]
    G.apply(s, {1: {"taruh": True}})              # menaruh kartu membatalkan usulan
    assert s["usul"] == []
    s = meja([[10, 50], [20, 30]])
    G.apply(s, {0: {"bintang": True}})
    G.apply(s, {1: {"bintang": False}})
    assert s["usul"] == [] and s["bintang"] == 1
    G.apply(s, {1: {"bintang": True}})
    G.apply(s, {0: {"bintang": True}})
    assert s["bintang"] == 0 and s["tangan"] == [[50], [30]] and len(s["dibuang"]) == 2
    G.apply(s, {0: {"bintang": True}})            # bintang habis → aksi bawaan (taruh 50: salah, 30 dibuang)
    assert s["nyawa"] == 1


def test_fokus_dan_pemain_tanpa_kartu_tidak_pending():
    s = meja([[10], [20, 30]])
    G.apply(s, {0: {"taruh": True}})
    assert G.pending(s) == [1]
    G.apply(s, {1: {"fokus": True}})
    assert s["fase"] == "jeda" and G.pending(s) == [0, 1]
    G.apply(s, {0: {"siap": True}})
    G.apply(s, {1: {"siap": True}})
    assert s["fase"] == "main"


def test_menang_di_target():
    s = meja([[5], [6]], level=12)
    G.apply(s, {0: {"taruh": True}})
    G.apply(s, {1: {"taruh": True}})
    assert G.over(s) and s["menang"] is True and G.result(s)["menang"] and G.result(s)["skor_tim"] == 12


def test_privasi_dan_urutan_tiba_menentukan():
    s = meja([[10, 77], [20, 88]])
    teks = json.dumps(G.observe(s, 1))
    assert "77" not in teks and "semua_tangan" not in teks and "88" in teks
    a, b = meja([[10], [20]]), meja([[10], [20]])
    G.apply(a, {0: {"taruh": True}})
    G.apply(a, {1: {"taruh": True}})
    G.apply(b, {1: {"taruh": True}})
    assert a["nyawa"] == 2 and b["nyawa"] == 1


def test_aksi_bawaan_menyelesaikan_game():
    for n in (2, 3, 4):
        s = run_defaults(G, {}, [f"P{i}" for i in range(n)])
        assert s["menang"] is not None
    out = play_sync("sehati", {}, ["A", "B"], [None, None], 4)
    assert out["result"]["koop"]

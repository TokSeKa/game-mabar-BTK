"""Tes Tebak Titik Nusantara."""

import pytest

from app.games.base import ActionError
from app.games.g_titik import BUJUR, LINTANG, bank_titik, jarak_km, poin_jarak
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["titik"]


def test_haversine_jarak_dikenal():
    jakarta, surabaya, medan, jayapura = (-6.2146, 106.8451), (-7.2492, 112.7508), (3.5833, 98.6667), (-2.5337, 140.7181)
    assert jarak_km(jakarta, jakarta) == 0
    assert 650 < jarak_km(jakarta, surabaya) < 670                # ±663 km
    assert 1400 < jarak_km(jakarta, medan) < 1440                 # ±1.420 km
    assert 3700 < jarak_km(jakarta, jayapura) < 3800              # ±3.750 km
    assert abs(jarak_km(jakarta, surabaya) - jarak_km(surabaya, jakarta)) < 1e-9


def test_rumus_poin():
    assert poin_jarak(0) == 5000
    assert 4400 <= poin_jarak(50) <= 4420
    assert poin_jarak(400) == 1839
    assert 400 <= poin_jarak(1000) <= 415
    assert poin_jarak(10_000) == 0


def test_data_sah():
    d = bank_titik()
    assert len(d) >= 240
    assert len({x["nama"] for x in d}) == len(d)
    assert [x["id"] for x in d] == list(range(len(d)))
    for x in d:
        assert LINTANG[0] <= x["lat"] <= LINTANG[1] and BUJUR[0] <= x["lon"] <= BUJUR[1], x["nama"]
        assert x["jenis"] in ("kota", "gunung", "wisata", "kuliner") and x["tingkat"] in ("mudah", "sedang", "sulit")
        assert x["ket"] and x["nama"]
        if x["jenis"] == "kuliner":
            assert x["asal"]
    kota = {x["nama"] for x in d if x["jenis"] == "kota" and x["tingkat"] == "mudah"}
    assert len(kota) == 38 and {"Jakarta", "Jayapura", "Banda Aceh", "Sofifi", "Tanjung Selor"} <= kota


@pytest.mark.parametrize("mode", ["campur", "kota", "wisata", "gunung", "kuliner"])
@pytest.mark.parametrize("tingkat", ["mudah", "sedang", "sulit"])
def test_filter_mode_tingkat(mode, tingkat):
    cfg = G.clean_settings({"mode": mode, "tingkat": tingkat, "ronde": 15})
    s = G.init(cfg, ["A"], 3)
    soal = [bank_titik()[i] for i in s["soal"]]
    assert len(soal) == 15 and len(set(s["soal"])) == 15
    if mode != "campur":
        assert all(x["jenis"] == mode for x in soal)
    boleh = ["mudah", "sedang", "sulit"][: ["mudah", "sedang", "sulit"].index(tingkat) + 1]
    pas = [x for x in bank_titik() if (mode == "campur" or x["jenis"] == mode) and x["tingkat"] in boleh]
    if len(pas) >= 15:
        assert all(x["tingkat"] in boleh for x in soal)


def test_validasi_privasi_dan_skor():
    s = G.init(G.clean_settings({"ronde": 5}), ["A", "B", "C"], 7)
    for a in ({}, {"titik": [1]}, {"titik": ["x", 2]}, {"titik": [20, 110]}, {"titik": [0, 150]}, {"titik": [float("nan"), 100]}):
        with pytest.raises(ActionError):
            G.validate(s, 0, a)
    assert G.validate(s, 0, {"titik": [-6.123456, 106.98765]}) == {"titik": [-6.12, 106.99]}
    v = G.observe(s, 1)
    assert "kunci" not in v and "lat" not in v["soal"] and "lon" not in v["soal"]
    assert "kunci" not in G.public(s) and "kunci" in G.full_view(s)
    x = bank_titik()[s["soal"][0]]
    ev = G.apply(s, {0: {"titik": [x["lat"], x["lon"]]}, 1: {"titik": [x["lat"] + 1, x["lon"]]}, 2: {"titik": None}})
    h = s["hasil"]
    assert h["poin"][0] >= 4990 and 3750 < h["poin"][1] < 3820 and h["poin"][2] == 0
    assert h["jarak"][2] is None and 110 < h["jarak"][1] < 112
    assert ev[0]["jenis"] == "tt_hasil" and ev[0]["terdekat"] == "A" and ev[1]["jenis"] == "tt_ronde"
    assert G.scores(s)[0] == h["poin"][0] and G.tiebreak(s)[2] < G.tiebreak(s)[1]


def test_default_selesai_dan_jeda():
    s = run_defaults(G, G.clean_settings({"ronde": 5}), ["A", "B"])
    assert G.over(s) and G.scores(s) == [0.0, 0.0] and len(s["riwayat"]) == 5
    assert G.jeda_pada == ("tt_hasil",)

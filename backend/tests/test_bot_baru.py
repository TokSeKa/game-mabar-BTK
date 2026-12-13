"""Tes bot untuk 12 game yang baru diberi bot (13 Des 2026): pustaka bot & template di berbagai jumlah pemain/pengaturan."""

import pytest

from app.games.runtime import compile_for
from app.games.registry import GAMES
from app.games.runner import play_sync

BARU = ["dadu", "lauk", "tirai", "blok", "pagar", "kudeta", "bom", "dewan", "saham", "diplomasi", "rempah", "susun"]


def tanpa_error(out):
    return [e for lg in out["logs"] for e in lg if "error" in e]


@pytest.mark.parametrize("gid", BARU)
def test_bot_aktif_dan_panduan(gid):
    g = GAMES[gid]
    assert g.bot and len(g.templates) >= 2 and g.lib_docs and g.format_info
    for t in g.templates:
        compile_for(g, t["kode"])
    lib = g.bot_library(g.init(g.clean_settings({}), [f"P{i}" for i in range(max(g.min_pemain, 2))], 1), 0, {})
    assert {d["nama"] for d in g.lib_docs} <= set(lib)


@pytest.mark.parametrize("gid,cfg", [
    ("dadu", {"joker": False}), ("lauk", {"lihat_tangan": True}), ("tirai", {"tawaran": False}), ("bom", {"tingkat": "neraka"}),
    ("saham", {"saham_rahasia": True}), ("diplomasi", {"tahun": 3}), ("susun", {"mode": "kata", "tantang": True}),
    ("susun", {"set_angka": "70", "pecahan": False}),
])
def test_template_dengan_pengaturan_lain(gid, cfg):
    g = GAMES[gid]
    n = max(g.min_pemain, 3 if g.max_pemain >= 3 else 2)
    codes = [g.templates[i % len(g.templates)]["kode"] for i in range(n)]
    out = play_sync(gid, cfg, [f"B{i}" for i in range(n)], codes, 5)
    assert not tanpa_error(out)


@pytest.mark.parametrize("gid", ["dewan", "kudeta", "dadu"])
def test_template_jumlah_pemain_maksimal(gid):
    g = GAMES[gid]
    n = g.max_pemain
    codes = [g.templates[i % len(g.templates)]["kode"] for i in range(n)]
    assert not tanpa_error(play_sync(gid, {}, [f"B{i}" for i in range(n)], codes, 8))


def test_dadu_peluang():
    g = GAMES["dadu"]
    s = g.init(g.clean_settings({}), ["A", "B"], 1)
    s["lempar"] = [[1, 3, 3, 5, 6], [2, 2, 4, 4, 6]]
    lib = g.bot_library(s, 0, {})
    assert lib["punya"](3) == 3 and lib["peluang"](3, 3) == 1.0 and lib["peluang"](11, 3) == 0.0
    assert 0 < lib["peluang"](5, 3) < 1 and lib["harapan"](3) == round(3 + 5 * 2 / 6, 2)
    assert lib["naik_minimal"](1) is None                         # tawaran pembuka tidak boleh angka 1 (joker)


def test_blok_dan_pagar_calon_sah():
    g = GAMES["blok"]
    s = g.init(g.clean_settings({}), ["A", "B"], 1)
    for c in g.bot_library(s, 0, {})["calon_langkah"]()[:10]:
        g.validate(s, 0, c["aksi"])
    pg = GAMES["pagar"]
    s = pg.init(pg.clean_settings({}), ["A", "B"], 1)
    s["pos"][1] = [2, 4]
    lib = pg.bot_library(s, 0, {})
    p = lib["pagar_terbaik"]()
    assert p is not None and p["tambah_lawan"] > 0
    pg.validate(s, 0, p["aksi"])
    pg.validate(s, 0, lib["langkah_terbaik"]())


def test_kudeta_peluang_masuk_akal():
    g = GAMES["kudeta"]
    s = g.init(g.clean_settings({}), ["A", "B", "C"], 1)
    lib = g.bot_library(s, 0, {})
    for peran in ("Bendahara", "Duta"):
        assert 0.0 <= lib["peluang_punya"](1, peran) <= 1.0
    assert lib["lawan_hidup"]() == [1, 2] and lib["koin"]() == 2


def test_bom_perkiraan_dan_menang_latihan():
    g = GAMES["bom"]
    kode = g.templates[0]["kode"]
    menang = sum(bool(play_sync("bom", {"tingkat": "latihan"}, ["A", "B"], [kode, kode], seed)["result"]["menang"]) for seed in range(6))
    assert menang >= 4


def test_susun_calon_selalu_sah():
    g = GAMES["susun"]
    for mode in ("angka", "kata"):
        s = g.init(g.clean_settings({"mode": mode}), ["A", "B"], 3)
        calon = g.bot_library(s, 0, {})["langkah_calon"]()
        assert calon, mode
        for c in calon[:5]:
            assert g.validate(s, 0, c["aksi"])


def test_rempah_bot_bisa_menang():
    g = GAMES["rempah"]
    codes = [t["kode"] for t in g.templates]
    out = play_sync("rempah", {}, ["A", "B", "C"], codes, 11)
    assert max(out["result"]["skor"]) >= g.clean_settings({})["target"]

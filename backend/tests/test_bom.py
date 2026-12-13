"""Tes dukungan game kerja sama (koop) + Jinakkan Bom."""

import asyncio
import json

import pytest

from app.games.base import ActionError
from app.games.registry import GAMES
from app.games.rooms import GameRoom

from .test_games import run_defaults

G = GAMES["bom"]


def mulai(n=3, tingkat="latihan", seed=3):
    return G.init(G.clean_settings({"tingkat": tingkat}), [f"P{i}" for i in range(n)], seed)


def atur_rak(s, rak):
    """rak: list per pemain berisi (nilai, warna)."""
    s["rak"] = [[{"nilai": float(v), "warna": w, "putus": False, "info": None} for v, w in r] for r in rak]
    s["fase"], s["giliran"], s["detonator"] = "main", 0, 0


B = "biru"


# ---------------------------------------------------------------- koop umum
def test_meta_dan_result_koop():
    assert G.meta()["koop"] is True and GAMES["poker"].meta()["koop"] is False
    s = mulai(2)
    s["menang"], s["fase"] = True, "selesai"
    r = G.result(s)
    assert r["koop"] and r["menang"] and "ranking" in r and r["skor_tim"] == r["skor"][0]
    assert "koop" not in GAMES["duapertiga"].result(run_defaults(GAMES["duapertiga"], {"ronde": 1}, ["A", "B"]))


async def _kirim(msg):
    return None


@pytest.mark.parametrize("menang", [True, False])
def test_klasemen_sesi_koop_dan_liga_dilewati(menang):
    asyncio.run(_klasemen(menang))


async def _klasemen(menang):
    dipanggil = []
    room = GameRoom("ABCDE", G, {}, 30, 0.4, on_finish=lambda r, res: dipanggil.append(res) or None)
    for i in range(3):
        room.join(f"P{i}", None, _kirim, False)
    result = {"ranking": [0, 1, 2], "skor": [5.0] * 3, "label_skor": "x", "pemenang": 0, "koop": True, "menang": menang}
    await room._finish(result, {})
    poin = [room.sesi[f"P{i}"]["poin"] for i in range(3)]
    juara = [room.sesi[f"P{i}"]["juara"] for i in range(3)]
    assert [room.sesi[f"P{i}"]["main"] for i in range(3)] == [1, 1, 1]
    assert poin == ([2, 2, 2] if menang else [0, 0, 0]) and juara == ([1, 1, 1] if menang else [0, 0, 0])


def test_on_finish_liga_melewati_koop(tmp_path):
    from app.games.api import make_on_finish
    from app.trading.accounts import AccountDB

    class Kosong:
        seats, members = [], {}
        game = G
    assert make_on_finish(AccountDB(tmp_path / "a.db"))(Kosong(), {"koop": True, "ranking": [], "skor": []}) is None


# ---------------------------------------------------------------- Jinakkan Bom
@pytest.mark.parametrize("tingkat,jumlah", [("latihan", 48), ("normal", 51), ("sulit", 54), ("neraka", 55)])
def test_pembagian_dan_urutan_rak(tingkat, jumlah):
    s = mulai(3, tingkat)
    semua = [k for r in s["rak"] for k in r]
    assert len(semua) == jumlah
    assert sum(1 for k in semua if k["warna"] == "biru") == 48
    for r in s["rak"]:
        assert [k["nilai"] for k in r] == sorted(k["nilai"] for k in r)
    sisa = jumlah % 3
    assert len(s["rak"][0]) == jumlah // 3 + sisa and len(s["rak"][1]) == jumlah // 3
    assert s["batas"] == {"latihan": 8, "normal": 6, "sulit": 5, "neraka": 4}[tingkat]


def test_info_awal_serentak_dan_default_biru_paling_kiri():
    s = mulai(2, "normal")
    assert G.pending(s) == [0, 1]
    i = next(k for k, w in enumerate(s["rak"][1]) if w["warna"] == "biru")
    G.apply(s, {0: {"info": 3}})
    assert s["fase"] == "main" and s["rak"][0][3]["info"] == int(s["rak"][0][3]["nilai"])
    assert s["rak"][1][i]["info"] is not None
    with pytest.raises(ActionError):
        G.validate(mulai(2, "normal"), 0, {"info": 99})


def test_potong_benar_dan_salah():
    s = mulai(2)
    atur_rak(s, [[(3, B), (5, B), (9, B)], [(3, B), (7, B), (9, B)]])
    ev = G.apply(s, {0: {"potong": [1, 0], "nilai": 3}})
    assert s["rak"][1][0]["putus"] and s["rak"][0][0]["putus"] and ev[-1]["benar"] and s["giliran"] == 1
    G.apply(s, {1: {"potong": [0, 1], "nilai": 7}})        # kabel itu bernilai 5 → salah
    assert s["detonator"] == 1 and s["rak"][0][1]["info"] == 5 and not s["rak"][0][1]["putus"]
    with pytest.raises(ActionError):
        G.validate(s, 0, {"potong": [1, 1], "nilai": 4})     # tidak punya nilai 4
    with pytest.raises(ActionError):
        G.validate(s, 0, {"potong": [0, 1], "nilai": 5})     # kabel sendiri
    with pytest.raises(ActionError):
        G.validate(s, 0, {"potong": [1, 0], "nilai": 5})     # sudah terpotong


def test_kabel_merah_langsung_meledak_dan_detonator_penuh():
    s = mulai(2)
    atur_rak(s, [[(3, B), (5, B)], [(4.5, "merah"), (7, B)]])
    ev = G.apply(s, {0: {"potong": [1, 0], "nilai": 3}})
    assert G.over(s) and s["menang"] is False and ev[-1]["jenis"] == "bm_ledak"
    s = mulai(2)
    atur_rak(s, [[(3, B), (5, B)], [(4, B), (7, B)]])
    s["batas"] = 1
    G.apply(s, {0: {"potong": [1, 0], "nilai": 3}})
    assert G.over(s) and not G.result(s)["menang"]


def test_potong_sendiri_kuning_dan_buka_merah():
    s = mulai(2)
    atur_rak(s, [[(2, B), (2, B), (6.1, "kuning"), (8, B)], [(6.1 - 3, "kuning"), (8, B), (9.5, "merah")]])
    assert G.observe(s, 0)["bisa_sendiri"] == [2]
    G.apply(s, {0: {"sendiri": 2}})
    assert s["rak"][0][0]["putus"] and s["rak"][0][1]["putus"]
    with pytest.raises(ActionError):
        G.validate(s, 1, {"sendiri": 8})                      # kabel 8 juga ada di rak teman
    G.apply(s, {1: {"potong": [0, 2], "nilai": "kuning"}})   # kuning dianggap satu nilai
    assert s["rak"][0][2]["putus"] and s["rak"][1][0]["putus"]
    ev = G.apply(s, {0: {"potong": [1, 1], "nilai": 8}})
    assert G.over(s) and s["menang"] and ev[-1]["jenis"] == "bm_menang"   # kabel merah tidak perlu dipotong
    s = mulai(2)
    atur_rak(s, [[(4.5, "merah")], [(3, B), (3, B)]])
    assert G.observe(s, 0)["hanya_merah"]
    with pytest.raises(ActionError):
        G.validate(s, 1, {"merah": True})
    G.apply(s, {0: {"merah": True}})
    assert s["rak"][0][0]["putus"] and not G.over(s) and s["giliran"] == 1
    G.apply(s, {1: {"sendiri": 3}})
    assert G.over(s) and s["menang"]


def test_pemain_tanpa_kabel_dilewati():
    s = mulai(3)
    atur_rak(s, [[(3, B)], [(3, B), (5, B)], [(5, B), (1, B), (1, B)]])
    G.apply(s, {0: {"potong": [1, 0], "nilai": 3}})
    assert s["giliran"] == 1
    G.apply(s, {1: {"potong": [2, 0], "nilai": 5}})
    assert s["giliran"] == 2
    G.apply(s, {2: {"sendiri": 1}})
    assert G.over(s) and s["menang"]


def test_privasi_observe():
    s = mulai(3, "normal")
    G.apply(s, {})
    v = G.observe(s, 0)
    assert all(k["nilai"] is not None for k in v["rak"][0])
    assert all(k["nilai"] is None and k["warna"] is None for k in v["rak"][1] if not k["putus"])
    assert all(k["nilai"] is None for k in G.public(s)["rak"][2] if not k["putus"])
    assert all(k["nilai"] is not None for k in G.full_view(s)["rak"][2])
    json.dumps(v)


@pytest.mark.parametrize("n", range(2, 6))
@pytest.mark.parametrize("tingkat", ["latihan", "neraka"])
def test_aksi_bawaan_menyelesaikan_game(n, tingkat):
    s = run_defaults(G, {"tingkat": tingkat}, [f"P{i}" for i in range(n)], seed=n)
    assert G.over(s) and s["menang"] in (True, False)

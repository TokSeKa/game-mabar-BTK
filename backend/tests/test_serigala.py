"""Tes Serigala Semalam (gaya One Night Ultimate Werewolf)."""

import json

import pytest

from app.games.base import ActionError
from app.games.g_serigala import set_peran
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["serigala"]


def meja(kartu, cfg=None):
    """Kartu: n pemain + 3 tengah (urut). Mulai di fase malam."""
    n = len(kartu) - 3
    s = G.init(G.clean_settings(cfg or {}), [f"P{i}" for i in range(n)], 1)
    s["kartu_awal"], s["kartu"], s["fase"] = list(kartu), list(kartu), "malam"
    return s


def sampai_vote(s, aksi_malam):
    n = s["n"]
    G.apply(s, aksi_malam)
    G.apply(s, {p: {"siap": True} for p in range(n)})
    assert s["fase"] == "vote"


def test_set_peran_per_jumlah_pemain():
    cfg = G.clean_settings({})
    assert set_peran(cfg, 3) == ["serigala", "serigala", "peramal", "pencuri", "onar", "warga"]
    assert "pemabuk" in set_peran(cfg, 5) and "insomnia" not in set_peran(cfg, 5)
    assert {"kaki", "badut"} <= set(set_peran(cfg, 8)) and len(set_peran(cfg, 10)) == 13
    semua = G.clean_settings({"pemabuk": "ya", "insomnia": "ya", "kaki": "ya", "badut": "ya", "serigala": 1})
    assert len(set_peran(semua, 3)) == 6
    assert "badut" not in set_peran(G.clean_settings({"badut": "tidak"}), 9)


def test_urutan_resolusi_dan_info_pribadi():
    #        P0 peramal  P1 pencuri  P2 onar   P3 pemabuk  P4 insomnia  P5 serigala | tengah: warga, serigala, warga
    s = meja(["peramal", "pencuri", "onar", "pemabuk", "insomnia", "serigala", "warga", "serigala", "warga"])
    aksi = {0: {"lihat_pemain": 1}, 1: {"curi": 4}, 2: {"tukar": [0, 5]}, 3: {"tengah": 0}, 4: {"tidur": True}, 5: {"intip": 1}}
    G.apply(s, aksi)
    info = s["info"]
    assert "Pencuri" in info["0"][0]                         # peramal melihat sebelum dicuri
    assert "Insomnia" in info["1"][0]                        # pencuri melihat kartu barunya
    assert "Kartu tengah 2: Serigala" in info["5"][0]       # serigala tunggal mengintip
    assert "Pencuri" in info["4"][0]                         # insomnia melihat kartu akhirnya (kartu pencuri)
    assert s["kartu"][:6] == ["serigala", "insomnia", "onar", "warga", "pencuri", "peramal"]
    assert s["kartu"][6] == "pemabuk"
    v = G.observe(s, 0)
    assert v["peran_saya"] == "peramal" and v["info_saya"] == info["0"]
    assert "kartu" not in v and "Pencuri" not in json.dumps(G.observe(s, 2)["info_saya"])
    assert "kartu" in G.full_view(s)


def test_dua_serigala_saling_kenal_kaki_tangan_tahu():
    s = meja(["serigala", "serigala", "kaki", "warga", "warga", "warga"])
    G.apply(s, {})
    assert "Serigala lain: P1" in s["info"]["0"][0] and "P0, P1" in s["info"]["2"][0]
    with pytest.raises(ActionError):
        G.validate(meja(["serigala", "serigala", "kaki", "warga", "warga", "warga"]), 0, {"intip": 0})


def test_validasi_aksi_malam():
    s = meja(["peramal", "pencuri", "onar", "warga", "warga", "warga"])
    for p, buruk in [(0, {"lihat_tengah": [1, 1]}), (0, {"lihat_pemain": 0}), (1, {"curi": 1}), (2, {"tukar": [2, 1]}),
                     (2, {"tukar": [1, 1]}), (0, {"tidur": True}), (1, "x")]:
        with pytest.raises(ActionError):
            G.validate(s, p, buruk)
    assert G.default(s, 0) == {"lihat_tengah": [0, 1]} and G.default(s, 2) == {"tukar": None}


def _vote(kartu, suara, aksi=None):
    s = meja(kartu)
    sampai_vote(s, aksi or {})
    G.apply(s, {p: {"pilih": q} for p, q in suara.items()})
    return s


def test_warga_menang_kalau_serigala_mati_dan_seri_suara():
    s = _vote(["serigala", "warga", "warga", "warga", "serigala", "peramal", "pencuri"], {1: 0, 2: 0, 3: 1, 0: 1})
    # P0 dan P1 sama-sama 2 suara → keduanya mati; serigala mati → warga menang
    assert s["mati"] == [0, 1] and s["hasil"]["tim"] == ["warga"] and s["skor"] == [0, 1, 1, 1]


def test_serigala_menang_dan_minimal_dua_suara():
    s = _vote(["serigala", "warga", "warga", "warga", "peramal", "pencuri", "onar"], {1: 2, 2: 3})
    assert s["mati"] == [] and s["hasil"]["tim"] == ["serigala"] and s["skor"] == [1, 0, 0, 0]


def test_tanpa_serigala_di_pemain():
    s = _vote(["warga", "warga", "peramal", "serigala", "serigala", "pencuri"], {})
    assert s["hasil"]["tim"] == ["warga"] and s["skor"] == [1, 1, 1]
    s = _vote(["warga", "warga", "peramal", "serigala", "serigala", "pencuri"], {0: 1, 2: 1})
    assert s["mati"] == [1] and s["hasil"]["tim"] == [] and s["skor"] == [0, 0, 0]


def test_badut_dan_kaki_tangan():
    s = _vote(["badut", "serigala", "warga", "warga", "warga", "peramal", "pencuri"], {1: 0, 2: 0})
    assert s["hasil"]["tim"] == ["badut"] and s["skor"] == [1, 0, 0, 0]          # badut mati → serigala kalah
    s = _vote(["kaki", "warga", "warga", "serigala", "serigala", "peramal"], {0: 1, 2: 1})
    assert s["skor"] == [1, 0, 0] and "kaki" in s["hasil"]["tim"]                # kaki tanpa serigala, orang lain mati


def test_multi_malam_skor_dan_privasi_hasil():
    s = G.init(G.clean_settings({"malam": 2}), ["A", "B", "C", "D"], 3)
    assert G.public(s).get("hasil") is None
    for _ in range(4):
        G.apply(s, {})
    assert s["fase"] == "hasil" and "hasil" in G.public(s)
    G.apply(s, {})
    assert s["malam_ke"] == 2 and s["fase"] == "kartu"
    for _ in range(4):
        G.apply(s, {})
    assert G.over(s) and len(s["riwayat"]) == 2


@pytest.mark.parametrize("n", [3, 6, 10])
def test_aksi_bawaan_menyelesaikan_game(n):
    assert run_defaults(G, {}, [f"P{i}" for i in range(n)])["selesai"]

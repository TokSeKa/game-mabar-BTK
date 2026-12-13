"""Tes Ikut Arus (gaya Herd Mentality)."""

import pytest

from app.games.base import ActionError
from app.games.g_arus import bank_soal, bersih_soal, norm
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["arus"]


def mulai(n=4, cfg=None):
    return G.init(G.clean_settings(cfg or {}), [f"P{i}" for i in range(n)], 2)


def jawab(s, teks):
    return G.apply(s, {p: {"jawab": t} for p, t in enumerate(teks)})


def test_bank_normalisasi_dan_cleaner():
    assert len(bank_soal()) >= 200
    assert norm("  Semangka!! ") == "semangka" and norm("Ês  Teh") == "es teh"
    assert bersih_soal("abc\nSebut buah merah\nSebut buah merah\n" + "x" * 90) == "Sebut buah merah"


def test_kelompok_otomatis_mayoritas_tunggal_dan_kambing():
    s = mulai(5)
    assert s["juri"] == 0 and G.pending(s) == [0, 1, 2, 3, 4]
    jawab(s, ["Semangka", "semangka!", "apel", "SEMANGKA", "mangga"])
    assert s["fase"] == "rapikan" and G.pending(s) == [0]
    assert sorted(len(g["anggota"]) for g in s["kelompok"]) == [1, 1, 3]
    G.apply(s, {0: {"selesai": True}})
    assert s["skor"] == [1, 1, 0, 1, 0]
    assert s["kambing"] is None                   # dua orang beda sendiri → kambing tidak pindah
    assert s["ronde"] == 2 and s["juri"] == 1


def test_gabung_pisah_seri_dan_kambing_pindah():
    s = mulai(5)
    jawab(s, ["kucing", "kucing", "anjing", "anjing", "ikan"])
    ids = {g["label"]: g["id"] for g in s["kelompok"]}
    with pytest.raises(ActionError):
        G.validate(s, 1, {"selesai": True})       # bukan juri
    G.apply(s, {0: {"pisah": [ids["kucing"], 1]}})
    G.apply(s, {0: {"gabung": [ids["kucing"], [g["id"] for g in s["kelompok"] if g["anggota"] == [1]][0]]}})
    G.apply(s, {0: {"selesai": True}})            # 2-2-1 → seri, tidak ada poin; ikan sendirian → kambing
    assert s["skor"] == [0] * 5 and s["kambing"] == 4
    jawab(s, ["teh", "teh", "teh", "kopi", "susu"])
    G.apply(s, {1: {"gabung": [s["kelompok"][1]["id"], s["kelompok"][2]["id"]]}})   # kopi + susu
    G.apply(s, {1: {"selesai": True}})
    assert s["skor"] == [1, 1, 1, 0, 0] and s["kambing"] == 4      # tidak ada yang sendirian → kambing tetap


def test_jawaban_kosong_tidak_ikut_dan_privasi():
    s = mulai(4)
    G.apply(s, {0: {"jawab": "nasi"}, 1: {"jawab": "   "}, 2: {"jawab": "nasi"}})
    assert s["riwayat"][-1]["poin"] == ["P0", "P2"] and s["skor"] == [1, 0, 1, 0]   # satu kelompok → langsung hasil
    s = mulai(4)
    v = G.observe(s, 0)
    assert v["kelompok"] == [] and v["jawaban"] == {}


def test_menang_tidak_boleh_memegang_kambing_dan_ronde_maks():
    s = mulai(4, {"target": 5})
    s["skor"] = [5, 5, 0, 0]
    s["kambing"] = 0
    jawab(s, ["a", "b", "c", "d"])                 # semua beda (seri ukuran 1) → kambing tetap
    G.apply(s, {0: {"selesai": True}})
    assert G.over(s) and G.result(s)["pemenang"] == 1
    s = mulai(3, {"ronde_maks": 5})
    s["ronde"] = 5
    jawab(s, ["x", "x", "y"])
    G.apply(s, {0: {"selesai": True}})
    assert G.over(s) and G.result(s)["ranking"][0] in (0, 1)


def test_soal_kustom():
    s = mulai(3, {"sumber": "kustom", "pertanyaan": "Sebut warna\nSebut buah\nSebut kota"})
    assert s["soal"] in ("Sebut warna", "Sebut buah", "Sebut kota")


@pytest.mark.parametrize("n", [3, 8, 20])
def test_aksi_bawaan_menyelesaikan_game(n):
    s = run_defaults(G, {}, [f"P{i}" for i in range(n)])
    assert s["selesai"]

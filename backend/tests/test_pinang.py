"""Tes Panjat Pinang (gaya Can't Stop)."""

import pytest

from app.games.base import ActionError
from app.games.g_pinang import pasangan
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["pinang"]


def mulai(n=2, **cfg):
    return G.init(G.clean_settings(cfg), [f"P{i}" for i in range(n)], 4)


def test_tiga_cara_memasangkan_dadu():
    assert pasangan([1, 4, 3, 6]) == [(5, 9), (4, 10), (7, 7)]
    s = mulai()
    assert G._pilihan(s, [1, 4, 3, 6]) == [[4, 10], [5, 9], [7, 7]]


def test_batas_tiga_penanda_dan_satu_jumlah():
    s = mulai()
    s["sementara"] = {"5": 1, "9": 1, "7": 2}
    # 2+2=4 & 3+3=6 butuh penanda baru → tidak ada; 2+3=5 & 2+3=5 memakai tiang 5 dua kali
    assert G._pilihan(s, [2, 2, 3, 3]) == [[5, 5]]
    assert G._pilihan(s, [1, 1, 2, 2]) == []                  # 2, 3, 4 semuanya butuh penanda baru → jatuh
    s["sementara"] = {"5": 1, "9": 1}
    # penanda tinggal satu: 4+10 dua tiang baru → pilih salah satu
    pil = G._pilihan(s, [1, 3, 4, 6])
    assert [4] in pil and [10] in pil and [4, 10] not in pil


def test_tiang_tertutup_dan_puncak():
    s = mulai(pendek=True)
    assert s["tinggi"]["2"] == 1 and s["tinggi"]["7"] == 11
    s["milik"]["7"] = 1
    assert G._pilihan(s, [3, 4, 3, 4]) == [[6, 8]]             # 7+7 tidak bisa: tiang 7 tertutup
    s["sementara"] = {"2": 1}
    assert G._pilihan(s, [1, 1, 1, 1]) == []                   # 2+2: penanda sudah di puncak tiang 2


def lempar_dengan(s, dadu, monkeypatch):
    monkeypatch.setattr("app.games.g_pinang.rng", lambda *_: type("R", (), {"randint": iter(dadu).__next__ and (lambda self, a, b, it=iter(dadu): next(it))})())


def test_jatuh_kehilangan_kemajuan(monkeypatch):
    s = mulai()
    s["sementara"] = {"5": 2, "9": 1, "8": 1}
    s["fase"] = "lanjut"
    lempar_dengan(s, [1, 1, 1, 1], monkeypatch)               # 2+2 → tiang 2 butuh penanda baru → jatuh
    ev = G.apply(s, {0: {"lanjut": True}})
    assert ev[-1]["jenis"] == "pp_jatuh" and s["giliran"] == 1 and s["sementara"] == {} and s["posisi"][0]["5"] == 0


def test_berhenti_mengamankan_dan_klaim(monkeypatch):
    s = mulai(pendek=True)
    s["posisi"][1]["12"] = 0
    s["posisi"][1]["3"] = 2
    lempar_dengan(s, [1, 2, 6, 6], monkeypatch)               # pilihan 3 + 12
    G.apply(s, {0: {"lempar": True}})
    assert s["fase"] == "pilih" and [3, 12] in s["pilihan"]
    with pytest.raises(ActionError):
        G.validate(s, 0, {"pilih": [4]})
    G.apply(s, {0: {"pilih": [12, 3]}})
    assert s["sementara"] == {"3": 1, "12": 1} and s["fase"] == "lanjut"
    G.apply(s, {0: {"berhenti": True}})
    assert s["milik"] == {"12": 0} and s["posisi"][0]["3"] == 1 and s["giliran"] == 1
    s["sementara"], s["fase"] = {"3": 3}, "lanjut"
    G.apply(s, {1: {"berhenti": True}})                       # P1 menguasai tiang 3: bidak P0 di tiang 3 turun
    assert s["milik"]["3"] == 1 and s["posisi"][0]["3"] == 0


def test_menang_tiga_tiang():
    s = mulai()
    s["milik"] = {"2": 0, "12": 0}
    s["sementara"], s["fase"] = {"3": 5}, "lanjut"
    G.apply(s, {0: {"berhenti": True}})
    assert G.over(s) and G.result(s)["pemenang"] == 0 and G.scores(s) == [3.0, 0.0]


def test_peluang_jatuh_masuk_akal():
    s = mulai()
    assert G._peluang_jatuh(s) == 0.0
    s["sementara"] = {"7": 1, "6": 1, "8": 1}
    assert 0.05 < G._peluang_jatuh(s) < 0.15                 # 6-7-8 terkenal ±8% jatuh


@pytest.mark.parametrize("n", [2, 3, 4])
def test_bot_dan_default(n):
    codes = [G.templates[i % 3]["kode"] for i in range(n)]
    a = play_sync("pinang", {}, [f"B{i}" for i in range(n)], codes, 8)
    b = play_sync("pinang", {}, [f"B{i}" for i in range(n)], codes, 8)
    assert a["result"] == b["result"] and max(a["result"]["skor"]) == 3
    assert not [e for lg in a["logs"] for e in lg if "error" in e]
    run_defaults(G, {"pendek": True}, [f"P{i}" for i in range(n)])

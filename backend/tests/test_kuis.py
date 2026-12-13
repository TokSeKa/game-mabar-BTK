"""Tes Kuis Kilat."""

import json

import pytest

from app.games.base import ActionError
from app.games.g_kuis import bank_kuis, bersih_soal_host, poin_benar
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["kuis"]
HOST = "\n".join(f"Soal {i}? | benar{i} | a{i} | b{i} | c{i}" for i in range(5))


def mulai(n=3, **cfg):
    return G.init(G.clean_settings(cfg), [f"P{i}" for i in range(n)], 2)


def test_bank_soal_valid():
    bank = bank_kuis()
    assert len(bank) >= 300
    assert {x["k"] for x in bank} == {"umum", "indonesia", "sains", "olahraga", "hiburan", "bahasa"}
    for x in bank:
        assert x["q"] and len({x["a"], *x["s"]}) == 4 and len(x["s"]) == 3, x
    assert len({(x["q"], x["a"]) for x in bank}) == len(bank)


def test_rumus_poin_dan_clamp():
    assert poin_benar(0, 20000) == 1000 and poin_benar(20000, 20000) == 500 and poin_benar(10000, 20000) == 750
    assert poin_benar(-50, 20000) == 1000 and poin_benar(99999, 20000) == 500
    s = mulai()
    assert G.validate(s, 0, {"jawab": 1, "ms": -5})["ms"] == 0
    assert G.validate(s, 0, {"jawab": 1, "ms": 999999})["ms"] == 20000
    assert G.validate(s, 0, {"jawab": 2})["ms"] == 20000
    with pytest.raises(ActionError):
        G.validate(s, 0, {"jawab": 4})


def test_cleaner_soal_host_dan_sumber():
    t = bersih_soal_host("A? | 1 | 2 | 3 | 4\nrusak | 1\nB? | x | x | y | z\nA? | 1 | 2 | 3 | 4\n  C?|a|b |c| d ")
    assert t == "A? | 1 | 2 | 3 | 4\nC? | a | b | c | d"
    s = mulai(sumber="kustom", soal_host=HOST, jumlah=10)
    assert len(s["soal"]) == 5 and all(x["k"] == "host" for x in s["soal"])
    s = mulai(sumber="campur", soal_host=HOST, jumlah=30)
    assert len(s["soal"]) == 30
    s = mulai(sumber="kustom", soal_host="", jumlah=5)          # tanpa soal host → bank
    assert len(s["soal"]) == 5 and all(x["k"] != "host" for x in s["soal"])


def test_filter_kategori_dan_acak_deterministik():
    cfg = {f"kat_{k}": k == "sains" for k in ("umum", "indonesia", "sains", "olahraga", "hiburan", "bahasa")}
    s = mulai(**cfg)
    assert {x["k"] for x in s["soal"]} == {"sains"}
    a, b = mulai(), mulai()
    assert a["soal"] == b["soal"]
    x = a["soal"][0]
    asli = next(y for y in bank_kuis() if y["q"] == x["q"])
    assert x["pilihan"][x["benar"]] == asli["a"]


def test_skor_beruntun_sebaran_dan_privasi():
    s = mulai(2)
    assert '"kunci":' not in json.dumps(G.observe(s, 0)) and "kunci" in G.full_view(s)
    for no in range(4):
        b = s["soal"][s["no"]]["benar"]
        G.apply(s, {0: {"jawab": b, "ms": 0}, 1: {"jawab": (b + 1) % 4, "ms": 0}})
        assert s["hasil"]["sebaran"][b] == 1 and s["hasil"]["sebaran"][(b + 1) % 4] == 1
    assert s["skor"] == [1000 + 1000 + 1100 + 1100, 0] and s["beruntun"] == [4, 0]
    G.apply(s, {0: {"jawab": None}})
    assert s["beruntun"][0] == 0 and s["hasil"]["poin"] == [0, 0]
    assert s["hasil"]["top"][0] == [0, 4200]


def test_selesai_dan_default():
    s = mulai(1, jumlah=5)
    for _ in range(5):
        G.apply(s, {})
    assert G.over(s) and G.scores(s) == [0.0]
    for n in (1, 2, 20):
        assert G.over(run_defaults(G, {}, [f"P{i}" for i in range(n)]))

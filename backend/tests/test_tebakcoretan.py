"""Tes Tebak Coretan (gaya skribbl.io, mode detak)."""

import json

import pytest

from app.games.base import ActionError
from app.games.g_tebakcoretan import DETAK, bank_kata, bersih_kustom, detak_dari, levenshtein, norm
from app.games.registry import GAMES

from .test_games import run_defaults

G = GAMES["tebakcoretan"]
GARIS = {"t": "g", "w": 0, "s": 1, "p": [10, 10, 200, 150]}


def mulai(n=3, cfg=None, seed=4):
    return G.init(G.clean_settings(cfg or {}), [f"P{i}" for i in range(n)], seed)


def detak(s, acts=None, k=1):
    ev = []
    for _ in range(k):
        ev += G.apply(s, acts or {})
        acts = None
    return ev


def ke_gambar(s, pilih=0):
    pg = G._penggambar(s)
    detak(s, {pg: {"pilih": pilih}})
    assert s["fase"] == "gambar"
    return pg


def test_rotasi_penggambar_kali_ronde_dan_bank_kata():
    s = mulai(3, {"ronde": 2})
    assert s["urutan"] == [0, 1, 2, 0, 1, 2] and G._penggambar(s) == 0
    assert len(bank_kata()) >= 400 and all(k == k.lower() for k in bank_kata())
    assert len(s["pilihan"]) == 3 and len(set(s["pilihan"])) == 3


def test_pilih_kata_dan_default_kata_pertama_saat_waktu_habis():
    s = mulai(3)
    pilihan = list(s["pilihan"])
    with pytest.raises(ActionError):
        G.validate(s, 1, {"pilih": 0})               # bukan penggambar
    detak(s, {0: {"pilih": 2}})
    assert s["kata"] == pilihan[2] and s["fase"] == "gambar"
    s = mulai(3)
    pilihan = list(s["pilihan"])
    detak(s, k=detak_dari(15))
    assert s["fase"] == "gambar" and s["kata"] == pilihan[0]


def test_petunjuk_huruf_di_50_dan_75_persen_deterministik():
    s = mulai(2, {"waktu_gambar": 60})
    ke_gambar(s)
    kata = s["kata"]
    huruf = sum(1 for c in kata if c not in " -")
    lama = detak_dari(60)
    assert G.observe(s, 1)["pola"].count("_") == huruf
    detak(s, k=lama // 2)
    terbuka = G.observe(s, 1)["pola"]
    assert terbuka.count("_") == huruf - min(1, huruf - 1)
    detak(s, k=lama // 4 + 1)
    assert G.observe(s, 1)["pola"].count("_") == huruf - min(2, huruf - 1)
    s2 = mulai(2, {"waktu_gambar": 60})
    ke_gambar(s2)
    detak(s2, k=lama // 2)
    assert G.observe(s2, 1)["pola"] == terbuka            # seed sama → huruf sama
    s3 = mulai(2, {"waktu_gambar": 60, "petunjuk": False})
    ke_gambar(s3)
    detak(s3, k=lama - 1)
    assert G.observe(s3, 1)["pola"].count("_") == huruf


def test_tebakan_benar_salah_hampir_dan_privasi():
    s = mulai(3, {"kata_kustom": "kucing\nsepeda\ngajah", "hanya_kustom": True})
    pg = ke_gambar(s)
    kata = s["kata"]
    a, b = [p for p in range(3) if p != pg]
    hampir = kata[:-1] + ("x" if kata[-1] != "x" else "y")
    detak(s, {a: {"tebak": "bukan ini", "no": 1}, b: {"tebak": hampir, "no": 1}})
    va, vb = G.observe(s, a), G.observe(s, b)
    assert [u["teks"] for u in va["umpan"]] == ["bukan ini"]          # salah: terlihat semua
    assert vb["hampir"] == hampir and "hampir" not in va              # hampir: hanya penebaknya
    assert all(u.get("teks") != hampir for u in va["umpan"])
    assert va["kata"] is None and G.observe(s, pg)["kata"] == kata
    assert G.public(s)["kata"] is None and kata not in json.dumps(G.public(s))
    ev = detak(s, {a: {"tebak": kata.upper() + "!", "no": 2}})
    assert any(e["jenis"] == "tc_benar" for e in ev)
    va = G.observe(s, a)
    assert va["kata"] == kata and va["benar"] == [a]
    assert va["umpan"][-1] == {"jenis": "benar", "nama": f"P{a}"}
    assert kata not in json.dumps(G.observe(s, b)["umpan"])
    with pytest.raises(ActionError):
        G.validate(s, a, {"tebak": "lagi", "no": 3})                 # sudah benar
    with pytest.raises(ActionError):
        G.validate(s, pg, {"tebak": "x", "no": 1})                   # penggambar tidak menebak


def test_poin_menurut_waktu_penggambar_dapat_poin_dan_selesai_lebih_cepat():
    s = mulai(3, {"waktu_gambar": 60})
    pg = ke_gambar(s)
    kata = s["kata"]
    a, b = [p for p in range(3) if p != pg]
    lama = detak_dari(60)
    detak(s, {a: {"tebak": kata, "no": 1}})
    poin_a = s["skor"][a]
    assert poin_a == 50 + round(250 * (lama - 1) / lama) and s["skor"][pg] == 40
    detak(s, k=lama // 2)
    ev = detak(s, {b: {"tebak": kata, "no": 1}})
    assert s["skor"][b] < poin_a and s["skor"][pg] == 80
    assert s["fase"] == "lihat" and any(e["jenis"] == "tc_kata" and e["semua"] for e in ev)
    assert G.observe(s, b)["kata"] == kata and G.public(s)["kata"] == kata
    detak(s, k=detak_dari(5))
    assert s["fase"] == "pilih" and G._penggambar(s) == 1 and s["benar"] == {}


def test_nomor_tebakan_lama_diabaikan():
    s = mulai(2)
    ke_gambar(s)
    detak(s, {1: {"tebak": "satu", "no": 5}})
    detak(s, {1: {"tebak": "dua", "no": 5}})
    assert [u["teks"] for u in s["umpan"]] == ["satu"] and G.observe(s, 1)["no_tebak"] == 5


def test_ops_dari_idempoten_jendela_dan_keyframe():
    s = mulai(2)
    pg = ke_gambar(s)
    detak(s, {pg: {"ops_dari": 0, "ops": [GARIS] * 3}})
    assert len(s["ops"]) == 3
    # perintah yang tertimpa di antrean tidak menghilangkan op: perintah berikutnya membawa semua op sejak k
    detak(s, {pg: {"ops_dari": 3, "ops": [GARIS] * 4}})
    detak(s, {pg: {"ops_dari": 3, "ops": [GARIS] * 4}})              # dikirim ulang: hasil sama
    assert len(s["ops"]) == 7
    detak(s, {pg: {"ops_dari": 5, "ops": []}})                         # undo dua op
    assert len(s["ops"]) == 5
    for _ in range(12):
        detak(s, {pg: {"ops_dari": len(s["ops"]), "ops": [GARIS]}})
    v = G.observe(s, 1)
    assert v["ops_n"] == 17 and v["ops_awal"] == 17 - 8 and len(v["ops_jendela"]) == 8
    keyframe = [G.observe(s, 1) for _ in range(1)]
    while s["t"] % 10:
        detak(s)
    assert G.observe(s, 1)["ops_semua"] == s["ops"]
    detak(s)
    assert "ops_semua" not in G.observe(s, 1) or s["t"] % 10 == 0
    with pytest.raises(ActionError):
        G.validate(s, pg, {"ops_dari": 99, "ops": []})
    with pytest.raises(ActionError):
        G.validate(s, 1, {"ops_dari": 0, "ops": []})                  # bukan penggambar
    with pytest.raises(ActionError):
        G.validate(s, pg, {"ops_dari": 0, "ops": [{"t": "z"}]})
    assert keyframe


def test_rekonstruksi_klien_dari_jendela_dan_keyframe_sama_dengan_server():
    s = mulai(2)
    pg = ke_gambar(s)
    lokal: list = []
    for i in range(40):
        n = len(s["ops"])
        if i % 7 == 6:
            detak(s, {pg: {"ops_dari": max(0, n - 2), "ops": []}})
        else:
            op = {"t": "g", "w": i % 14, "s": i % 3, "p": [i, i, i + 5, i + 9]}
            detak(s, {pg: {"ops_dari": n, "ops": [op]}})
        v = G.observe(s, 1)
        if "ops_semua" in v:
            lokal = list(v["ops_semua"])
        elif v["ops_awal"] <= len(lokal):
            lokal = lokal[: v["ops_awal"]] + v["ops_jendela"]
        assert lokal == s["ops"]


def test_ukuran_pesan_rata_rata_kecil_saat_menggambar():
    s = mulai(3)
    pg = ke_gambar(s)
    total = 0
    for i in range(60):
        op = {"t": "g", "w": 0, "s": 1, "p": [x % 800 for x in range(i, i + 120)]}
        detak(s, {pg: {"ops_dari": len(s["ops"]), "ops": [op]}})
        total += len(json.dumps(G.observe(s, 1)))
    assert total / 60 < 15_000


def test_kata_kustom_dan_hanya_kustom():
    assert bersih_kustom("Kucing\n  sepeda motor \nx\nangka123\nkucing\n" + "a" * 30) == "kucing\nsepeda motor"
    s = mulai(2, {"kata_kustom": "alfa\nbravo\ncharlie", "hanya_kustom": True})
    assert sorted(s["pilihan"]) == ["alfa", "bravo", "charlie"]
    s = mulai(2, {"kata_kustom": "alfa\nbravo", "hanya_kustom": True})      # kurang dari 3 → bank tetap dipakai
    assert set(s["pilihan"]) <= set(bank_kata()) | {"alfa", "bravo"}


def test_normalisasi_dan_levenshtein():
    assert norm("  Kura-Kura!! ") == "kura kura" and norm("És  Krim") == "es krim"
    assert levenshtein("kucing", "kucinx") == 1 and levenshtein("kucing", "kuc") == 2


def test_game_selesai_setelah_semua_giliran():
    s = run_defaults(G, {"ronde": 1, "waktu_gambar": 30, "waktu_pilih": 5}, ["A", "B"])
    assert s["selesai"] and len(s["galeri"]) == 2
    assert G.observe(s, 0)["fase"] == "selesai"
    assert G.detak(G.clean_settings({})) == DETAK

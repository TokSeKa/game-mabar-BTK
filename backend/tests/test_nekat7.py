"""Tes aturan Nekat 7 (gaya Flip 7)."""

import collections

import pytest

from app.games.base import ActionError
from app.games.g_nekat7 import komposisi, poin_dari
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["nekat7"]


def meja(n=3, dek=(), cfg=None, **atur):
    """State di awal putaran dengan tangan kosong; ``dek`` = kartu yang akan ditarik berurutan."""
    s = G.init(G.clean_settings(cfg or {}), [f"P{i}" for i in range(n)], 11)
    s["pm"] = [G._pemain_baru() for _ in range(n)]
    s["fase"], s["antre"], s["akhir_awal"], s["pembagi"] = "putaran", [], False, 0
    s["dek"] = ["5"] * 30 + list(reversed(list(dek)))     # cadangan di bawah supaya tidak habis
    s["buang"] = []
    for k, v in atur.items():
        s[k] = v
    return s


def tangan(s, p, angka=(), ubah=(), nyawa=False):
    pm = s["pm"][p]
    pm["angka"], pm["ubah"], pm["nyawa"] = list(angka), list(ubah), nyawa
    G._hitung(s, p)


def test_dek_94_kartu():
    d = komposisi()
    c = collections.Counter(d)
    assert len(d) == 94 and c["0"] == 1 and c["12"] == 12 and c["7"] == 7
    assert sum(c[str(v)] for v in range(13)) == 79
    assert sum(c[k] for k in ["+2", "+4", "+6", "+8", "+10", "x2"]) == 6
    assert c["beku"] == c["tiga"] == c["nyawa"] == 3
    assert len(komposisi(False, False)) == 79 and len(komposisi(True, False)) == 85


def test_pembagian_awal_satu_kartu_tiap_pemain():
    s = G.init(G.clean_settings({"aksi": False}), ["A", "B", "C", "D"], 3)
    assert s["ronde"] == 1 and s["pembagi"] == 0
    for pm in s["pm"]:
        assert len(pm["angka"]) + len(pm["ubah"]) == 1
    assert len(s["dek"]) == 79 + 6 - 4


def test_putaran_serentak_berhenti_dan_ambil():
    s = meja(3, dek=["4", "9"])
    tangan(s, 0, [3])
    tangan(s, 1, [2])
    tangan(s, 2, [11])
    ev = G.apply(s, {0: "ambil", 1: "berhenti", 2: {"ambil": True}})
    assert s["pm"][1]["status"] == "berhenti" and s["pm"][1]["poin_ronde"] == 2
    assert s["pm"][0]["angka"] == [3, 4] and s["pm"][2]["angka"] == [11, 9]
    assert [e["jenis"] for e in ev].count("n7_kartu") == 2
    assert sorted(G.pending(s)) == [0, 2]


def test_kembar_hangus_dan_nyawa_menyelamatkan():
    s = meja(3, dek=["3", "6"])
    tangan(s, 0, [3, 5])
    tangan(s, 1, [6], nyawa=True)
    tangan(s, 2, [1])
    ev = G.apply(s, {0: "ambil", 1: "ambil", 2: "berhenti"})
    assert s["pm"][0]["status"] == "hangus" and s["pm"][0]["poin_ronde"] == 0 and s["pm"][0]["kembar"] == "3"
    assert s["pm"][1]["status"] == "aktif" and not s["pm"][1]["nyawa"] and s["pm"][1]["angka"] == [6]
    assert {"n7_hangus", "n7_nyawa"} <= {e["jenis"] for e in ev}
    assert "nyawa" in s["buang"] and "6" in s["buang"]


def test_nyawa_kelebihan_harus_diberikan_atau_dibuang():
    s = meja(4, dek=["nyawa", "8", "9", "10"])
    tangan(s, 0, [3], nyawa=True)
    tangan(s, 1, [4], nyawa=True)
    tangan(s, 2, [5])
    tangan(s, 3, [6])
    G.apply(s, {0: "ambil", 1: "ambil", 2: "ambil", 3: "ambil"})
    assert s["fase"] == "sasaran" and G.pending(s) == [0] and G.public(s)["sasaran_sah"] == [2, 3]
    s = meja(2, dek=["nyawa", "8"])
    tangan(s, 0, [3], nyawa=True)
    tangan(s, 1, [4], nyawa=True)
    ev = G.apply(s, {0: "ambil", 1: "ambil"})
    assert any(e["jenis"] == "n7_buang" for e in ev) and s["fase"] == "putaran" and "nyawa" in s["buang"]


def test_nyawa_diberikan_ke_pemain_tanpa_nyawa():
    s = meja(3, dek=["nyawa", "8", "9"])
    tangan(s, 0, [3], nyawa=True)
    tangan(s, 1, [4])
    tangan(s, 2, [6])
    G.apply(s, {0: "ambil", 1: "ambil", 2: "ambil"})
    assert s["fase"] == "sasaran" and G.pending(s) == [0] and s["antre"][0]["jenis"] == "nyawa"
    with pytest.raises(ActionError):
        G.validate(s, 0, {"sasaran": 0})              # tidak boleh diri sendiri
    G.apply(s, {0: {"sasaran": 2}})
    assert s["pm"][2]["nyawa"] and s["fase"] == "putaran"


def test_beku_menghentikan_sasaran():
    s = meja(3, dek=["beku", "8", "9"])
    tangan(s, 0, [3])
    tangan(s, 1, [4, 10])
    tangan(s, 2, [6])
    G.apply(s, {0: "ambil", 1: "ambil", 2: "ambil"})
    assert s["fase"] == "sasaran" and G.pending(s) == [0] and G.public(s)["sasaran_sah"] == [0, 1, 2]
    assert G.default(s, 0) == {"sasaran": 2}            # bawaan: lawan dengan poin ronde terendah
    ev = G.apply(s, {0: {"sasaran": 1}})
    assert s["pm"][1]["status"] == "berhenti" and s["pm"][1]["poin_ronde"] == 4 + 10 + 8
    assert any(e["jenis"] == "n7_aksi" and e["kartu"] == "beku" for e in ev)
    assert s["fase"] == "putaran" and sorted(G.pending(s)) == [0, 2]


def test_sasaran_tunggal_dijalankan_otomatis():
    s = meja(2, dek=["beku"])
    tangan(s, 0, [3])
    tangan(s, 1, [4])
    G.apply(s, {0: "ambil", 1: "berhenti"})
    # hanya kursi 0 yang aktif → Beku otomatis ke dirinya sendiri → ronde selesai
    assert s["riwayat"][-1]["poin"] == [3, 4]


def test_ambil_tiga_biasa_hangus_dan_aksi_ditunda():
    s = meja(3, dek=["tiga", "8", "1", "2", "4"])
    tangan(s, 0, [3])
    tangan(s, 1, [5])
    tangan(s, 2, [6])
    G.apply(s, {0: "ambil", 1: "ambil", 2: "ambil"})     # 0: tiga, 1: 8, 2: 1
    G.apply(s, {0: {"sasaran": 1}})                       # 1 menerima 2, 4, lalu 5 (kembar) → hangus
    assert s["pm"][1]["angka"] == [5, 8, 2, 4] and s["pm"][1]["status"] == "hangus"

    s = meja(3, dek=["tiga", "8", "1", "beku", "2", "10"])
    tangan(s, 0, [3])
    tangan(s, 1, [5])
    tangan(s, 2, [6])
    G.apply(s, {0: "ambil", 1: "ambil", 2: "ambil"})
    G.apply(s, {0: {"sasaran": 1}})                       # 1 menerima beku (ditunda), 2, 10
    assert s["pm"][1]["angka"] == [5, 8, 2, 10] and s["pm"][1]["status"] == "aktif"
    assert s["fase"] == "sasaran" and s["antre"][0] == {"dari": 1, "jenis": "beku"}
    G.apply(s, {1: {"sasaran": 0}})
    assert s["pm"][0]["status"] == "berhenti"


def test_tujuh_angka_bonus_dan_ronde_berhenti_untuk_semua():
    s = meja(3, dek=["7", "9"])
    tangan(s, 0, [0, 1, 2, 3, 4, 5])
    tangan(s, 1, [12])
    tangan(s, 2, [10, 11], ubah=["x2", "+4"])
    ev = G.apply(s, {0: "ambil", 1: "ambil", 2: "ambil"})
    r = s["riwayat"][-1]
    assert r["status"][0] == "tujuh" and r["poin"][0] == 22 + 15
    assert r["poin"][1] == 12                           # pembagian berhenti: kursi 1 tidak sempat menerima kartu
    assert r["poin"][2] == (10 + 11) * 2 + 4
    assert s["tujuh"][0] == 1 and s["ronde"] == 2
    assert any(e["jenis"] == "n7_tujuh" for e in ev)


def test_poin_pengubah():
    assert poin_dari([3, 4], ["x2", "+10"]) == 24
    assert poin_dari([], ["+2"]) == 2
    assert poin_dari([12], []) == 12


def test_kocok_ulang_saat_dek_habis_kartu_meja_tidak_ikut():
    s = meja(2)
    tangan(s, 0, [3])
    tangan(s, 1, [4])
    s["dek"], s["buang"] = [], ["9", "10", "11"]
    ev = G.apply(s, {0: "ambil", 1: "ambil"})
    assert any(e["jenis"] == "n7_kocok" for e in ev) and s["n_kocok"] == 1
    assert len(s["dek"]) == 1 and s["buang"] == []
    assert sorted(s["pm"][0]["angka"] + s["pm"][1]["angka"]) in ([3, 4, 9, 10], [3, 4, 9, 11], [3, 4, 10, 11])


def test_tidak_ada_pemain_aktif_akhir_ronde_dan_kartu_ke_buang():
    s = meja(2)
    tangan(s, 0, [3, 8])
    tangan(s, 1, [4])
    G.apply(s, {0: "berhenti", 1: "berhenti"})
    assert s["riwayat"][-1]["poin"] == [11, 4] and s["total"] == [11, 4]
    assert {"3", "8", "4"} <= set(s["buang"])
    assert s["ronde"] == 2 and s["pembagi"] == 1


def test_akhir_di_target_peringkat_dan_tiebreak():
    s = meja(3, total=[195, 199, 150], tujuh=[0, 0, 0], hangus=[2, 1, 0])
    tangan(s, 0, [5])
    tangan(s, 1, [1])
    tangan(s, 2, [12])
    G.apply(s, {0: "berhenti", 1: "berhenti", 2: "berhenti"})
    assert G.over(s) and s["total"] == [200, 200, 162]
    r = G.result(s)
    assert r["ranking"] == [1, 0, 2]                    # seri 200: lebih sedikit hangus menang
    s["tujuh"] = [1, 0, 0]
    assert G.result(s)["ranking"][0] == 0                # lebih banyak ronde 7 angka menang


def test_peluang_hangus_benar():
    s = meja(2, cfg={"peluang": True})
    s["dek"] = ["3", "3", "5", "9"]
    tangan(s, 0, [3, 9])
    tangan(s, 1, [4])
    assert G.peluang_hangus(s, 0) == 3 / 4 and G.peluang_hangus(s, 1) == 0
    v = G.observe(s, 0)
    assert v["peluang"] == [0.75, 0.0] and "urutan_dek" not in v
    assert v["sisa_angka"]["3"] == 2 and "urutan_dek" in G.full_view(s)
    assert G.public(meja(2))["peluang"] is None


def test_validasi_aksi():
    s = meja(2)
    tangan(s, 0, [1])
    tangan(s, 1, [2])
    for buruk in [None, 5, "x", {"ambil": "ya"}, [], {"sasaran": 0}]:
        with pytest.raises(ActionError):
            G.validate(s, 0, buruk)
    assert G.validate(s, 0, {"ambil": False}) == "berhenti"
    s["pm"][1]["status"] = "berhenti"
    with pytest.raises(ActionError):
        G.validate(s, 1, "ambil")


@pytest.mark.parametrize("n", range(2, 13))
def test_aksi_bawaan_menyelesaikan_game(n):
    s = run_defaults(G, {"target": "100"}, [f"P{i}" for i in range(n)], seed=n)
    assert max(s["total"]) >= 100


def test_bot_lawan_bot_semua_template_dan_deterministik():
    kode = [t["kode"] for t in G.templates]
    names = [f"B{i}" for i in range(6)]
    a = play_sync("nekat7", {"target": "100"}, names, [kode[i % 3] for i in range(6)], 42)
    b = play_sync("nekat7", {"target": "100"}, names, [kode[i % 3] for i in range(6)], 42)
    assert a["result"] == b["result"] and a["frames"][-1] == b["frames"][-1]
    assert not [e for lg in a["logs"] for e in lg if "error" in e]
    c = play_sync("nekat7", {"target": "100"}, names, [kode[i % 3] for i in range(6)], 43)
    assert c["frames"][-1] != a["frames"][-1]

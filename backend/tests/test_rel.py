"""Tes Rel Nusantara."""

import pytest

from app.games.base import ActionError
from app.games.g_rel import LOKO, POIN, WARNA, jalur_list, peta, rute_terpanjang, tersambung, tiket_list
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["rel"]


def jid(a, b, ganda=False):
    for j in jalur_list():
        if {j["a"], j["b"]} == {a, b} and ((j["ganda"] is not None and j["ganda"] < j["id"]) == ganda):
            return j["id"]
    raise KeyError((a, b))


def siap(n=2):
    """Lewati fase awal: semua menyimpan 2 tiket pertama."""
    s = G.init(G.clean_settings({}), [chr(65 + i) for i in range(n)], 4)
    G.apply(s, {p: {"simpan": [0, 1]} for p in range(n)})
    assert s["fase"] == "main"
    return s


def beri(s, p, **kartu):
    s["pm"][p]["kartu"] = {w: 0 for w in WARNA + [LOKO]}
    s["pm"][p]["kartu"].update(kartu)


def test_data_peta_sah():
    d = peta()
    kota = {k["id"] for k in d["kota"]}
    assert len(kota) == len(d["kota"]) == 31
    adj = {k: set() for k in kota}
    for j in d["jalur"]:
        assert j["a"] in kota and j["b"] in kota and 1 <= j["panjang"] <= 6 and j["warna"] in WARNA + ["abu"]
        adj[j["a"]].add(j["b"])
        adj[j["b"]].add(j["a"])
        if j["ganda"] is not None:
            k = d["jalur"][j["ganda"]]
            assert k["ganda"] == j["id"] and {k["a"], k["b"]} == {j["a"], j["b"]} and k["panjang"] == j["panjang"]
            assert k["warna"] != j["warna"] or j["warna"] == "abu"
    lihat, tumpuk = {"aceh"}, ["aceh"]
    while tumpuk:
        for t in adj[tumpuk.pop()] - lihat:
            lihat.add(t)
            tumpuk.append(t)
    assert lihat == kota
    assert [j["id"] for j in d["jalur"]] == list(range(len(d["jalur"])))
    assert len(d["tiket"]) == 30 and all(t["a"] in kota and t["b"] in kota and 5 <= t["nilai"] <= 20 for t in d["tiket"])
    assert 0 < sum(1 for j in d["jalur"] if j["ket"].startswith("feri"))


def test_awal_kartu_tiket_dan_privasi():
    s = G.init(G.clean_settings({}), ["A", "B", "C"], 1)
    assert s["fase"] == "awal" and G.pending(s) == [0, 1, 2]
    assert all(sum(pm["kartu"].values()) == 4 and len(pm["tawaran"]) == 3 for pm in s["pm"])
    assert len(s["terbuka"]) == 5 and len(s["dek"]) + 5 + 12 == 110
    assert s["pm"][0]["gerbong"] == 30 and G.init(G.clean_settings({}), list("ABCD"), 1)["pm"][0]["gerbong"] == 25
    with pytest.raises(ActionError):
        G.validate(s, 0, {"simpan": [1]})                         # minimal 2 di awal
    v = G.observe(s, 1)
    assert v["simpan_min"] == 2 and len(v["tawaran"]) == 3 and "kartu" in v
    assert isinstance(v["pemain"][0]["kartu"], int) and "tiket" not in G.public(s) and "semua_tiket" in G.full_view(s)
    G.apply(s, {0: {"simpan": [0, 1, 2]}, 1: {"simpan": [0, 2]}, 2: {"simpan": [1, 2]}})
    assert s["fase"] == "main" and len(s["pm"][0]["tiket"]) == 3 and len(s["tdek"]) == 30 - 9 + 2


def test_bayar_klaim():
    s = siap(2)
    p = s["giliran"]
    merah = next(j for j in jalur_list() if j["warna"] == "merah" and j["panjang"] == 2)
    beri(s, p, merah=1, biru=2, loko=1)
    for bayar in ({"merah": 2}, {"biru": 2}, {"merah": 1}, {"merah": 1, "biru": 1}, {"ungu": 2}, {"merah": -1, "loko": 3}, "x"):
        with pytest.raises(ActionError):
            G.validate(s, p, {"klaim": merah["id"], "bayar": bayar})
    G.apply(s, {p: {"klaim": merah["id"], "bayar": {"merah": 1, "loko": 1}}})
    assert s["milik"][merah["id"]] == p and s["pm"][p]["skor"] == POIN[2] and s["pm"][p]["gerbong"] == 28
    assert s["pm"][p]["kartu"]["merah"] == 0 and s["buang"][-2:] == ["merah", "loko"]
    q = s["giliran"]
    assert q != p
    abu = next(j for j in jalur_list() if j["warna"] == "abu" and j["panjang"] == 2 and j["id"] not in s["milik"] and j["ganda"] is None)
    beri(s, q, hijau=1, kuning=1, loko=0)
    with pytest.raises(ActionError):
        G.validate(s, q, {"klaim": abu["id"], "bayar": {"hijau": 1, "kuning": 1}})   # abu-abu harus seragam
    beri(s, q, hijau=2)
    assert G.validate(s, q, {"klaim": abu["id"], "bayar": {"hijau": 2}})["bayar"] == {"hijau": 2}


def test_jalur_ganda_menurut_jumlah_pemain():
    a = jid("jakarta", "bandung")
    b = jid("jakarta", "bandung", ganda=True)
    s = siap(2)
    s["milik"][a] = 1 - s["giliran"]
    with pytest.raises(ActionError, match="4–5 pemain"):
        G.validate(s, s["giliran"], {"klaim": b, "bayar": {"loko": 5}})
    s = siap(4)
    p = s["giliran"]
    beri(s, p, loko=10)
    s["milik"][a] = p
    with pytest.raises(ActionError, match="kembaran"):
        G.validate(s, p, {"klaim": b, "bayar": {"loko": jalur_list()[b]["panjang"]}})
    s["milik"][a] = (p + 1) % 4
    assert G.validate(s, p, {"klaim": b, "bayar": {"loko": jalur_list()[b]["panjang"]}})


def test_ambil_kartu_dua_langkah_dan_lokomotif():
    s = siap(2)
    p = s["giliran"]
    s["terbuka"] = ["merah", LOKO, "biru", "hijau", "kuning"]
    n0 = sum(s["pm"][p]["kartu"].values())
    G.apply(s, {p: {"ambil": 0}})
    assert s["fase"] == "ambil_kedua" and s["giliran"] == p
    s["terbuka"][1] = LOKO
    with pytest.raises(ActionError):
        G.validate(s, p, {"ambil": 1})                            # lokomotif terbuka bukan kartu kedua
    with pytest.raises(ActionError):
        G.validate(s, p, {"tiket": True})
    G.apply(s, {p: {"ambil": "tumpukan"}})
    assert s["fase"] == "main" and s["giliran"] != p and sum(s["pm"][p]["kartu"].values()) == n0 + 2
    q = s["giliran"]
    s["terbuka"] = [LOKO, "merah", "biru", "hijau", "kuning"]
    G.apply(s, {q: {"ambil": 0}})                                 # lokomotif terbuka = 2 kartu, giliran selesai
    assert s["giliran"] == p and s["pm"][q]["kartu"][LOKO] >= 1


def test_tiga_lokomotif_terbuka_diganti():
    s = siap(2)
    s["terbuka"] = [LOKO, LOKO, LOKO, "merah"]
    s["dek"] = ["biru"] * 10 + s["dek"]
    G._isi_terbuka(s)
    assert s["terbuka"].count(LOKO) < 3 and len(s["terbuka"]) == 5 and s["buang"][-5:].count(LOKO) == 3


def test_tiket_tersambung_dan_rute_terpanjang():
    j1, j2, j3 = jid("jakarta", "bandung"), jid("bandung", "cirebon"), jid("cirebon", "semarang")
    assert tersambung([j1, j2, j3], "jakarta", "semarang") and not tersambung([j1, j3], "jakarta", "semarang")
    p1, p2, p3 = (jalur_list()[x]["panjang"] for x in (j1, j2, j3))
    assert rute_terpanjang([j1, j2, j3]) == p1 + p2 + p3 and rute_terpanjang([]) == 0
    cab = jid("cirebon", "purwokerto")
    assert rute_terpanjang([j1, j2, j3, cab]) == p1 + p2 + max(p3, jalur_list()[cab]["panjang"])


def test_tiket_tambahan_dan_putaran_terakhir():
    s = siap(2)
    p = s["giliran"]
    G.apply(s, {p: {"tiket": True}})
    assert s["fase"] == "pilih_tiket" and G.observe(s, p)["simpan_min"] == 1 and G.pending(s) == [p]
    G.apply(s, {p: {"simpan": [2]}})
    assert len(s["pm"][p]["tiket"]) == 3 and s["giliran"] != p
    q = s["giliran"]
    jalur = next(j for j in jalur_list() if j["panjang"] == 2 and j["id"] not in s["milik"])
    s["pm"][q]["gerbong"] = 4
    beri(s, q, loko=2)
    G.apply(s, {q: {"klaim": jalur["id"], "bayar": {"loko": 2}}})
    assert s["sisa_terakhir"] == 2 and not G.over(s)
    G.apply(s, {p: {"ambil": "tumpukan"}})
    G.apply(s, {p: {"ambil": "tumpukan"}})
    assert s["sisa_terakhir"] == 1 and not G.over(s)
    G.apply(s, {q: {"ambil": "tumpukan"}})
    G.apply(s, {q: {"ambil": "tumpukan"}})
    assert G.over(s) and s["hasil"] and len(s["hasil"]) == 2
    r = s["hasil"][q]
    assert r["total"] == r["jalur"] + r["tiket_plus"] - r["tiket_minus"] + r["bonus"] and r["bonus"] == 10
    assert G.reveal(s)["tiket"][p]


def test_bot_vs_bot_dan_default():
    T = {t["id"]: t["kode"] for t in G.templates}
    for n, seed in ((2, 1), (3, 2), (5, 3)):
        codes = [T["rute"], T["panjang"]] * 3
        a = play_sync("rel", {}, [chr(65 + i) for i in range(n)], codes[:n], seed)
        b = play_sync("rel", {}, [chr(65 + i) for i in range(n)], codes[:n], seed)
        assert a["result"] == b["result"] and not [e for lg in a["logs"] for e in lg if "error" in e]
        assert a["frames"][-1]["view"]["selesai"]
    for n in (2, 4):
        assert G.over(run_defaults(G, G.clean_settings({}), [chr(65 + i) for i in range(n)]))


def test_pustaka_bot():
    s = siap(2)
    p = s["giliran"]
    beri(s, p, loko=6)
    lib = G.bot_library(s, p, G.observe(s, p))
    sah = lib["jalur_sah"]()
    assert sah and all(sum(j["bayar"].values()) == j["panjang"] for j in sah)
    rute = lib["jalur_terpendek"]("aceh", "denpasar")
    assert rute and len(lib["peta"]()["jalur"]) == len(jalur_list())
    s["milik"][rute[0]] = 1 - p                                     # jalur milik lawan tidak dipakai
    assert rute[0] not in lib["jalur_terpendek"]("aceh", "denpasar")
    assert lib["tiket"]() and lib["kartu"]()[LOKO] == 6
    with pytest.raises(ActionError):
        lib["jalur_terpendek"]("aceh", "atlantis")
    assert tiket_list()[0]["nilai"] >= 5

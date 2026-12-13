"""Tes Kartu Remi Nusantara: Capsa Banting, Remi 41, Cangkulan."""

import asyncio
import json

import pytest

from app.games.base import ActionError
from app.games.g_remi import kalahkan, kombinasi, skor41
from app.games.registry import GAMES
from app.games.rooms import GameRoom, RoomError
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["remi"]


def mulai(mode, n=3, **cfg):
    return G.init(G.clean_settings({"mode": mode, **cfg}), [f"P{i}" for i in range(n)], 5)


def jenis(kk):
    k = kombinasi(kk)
    return k and k["jenis"]


# ---------------------------------------------------------------- Capsa: kombinasi
def test_pengenalan_kombinasi():
    assert jenis(["3d"]) == "tunggal" and jenis(["Kd", "Ks"]) == "pasang" and jenis(["7d", "7h", "7s"]) == "tris"
    assert jenis(["Kd", "Qs"]) is None and jenis(["7d", "7h", "8s"]) is None and jenis(["3d", "4d", "5d", "6d"]) is None
    assert jenis(["Ad", "2c", "3h", "4s", "5d"]) == "straight"          # A rendah
    assert jenis(["Td", "Jc", "Qh", "Ks", "Ad"]) == "straight"          # A tinggi
    assert jenis(["2d", "3c", "4h", "5s", "6d"]) == "straight"
    assert jenis(["Jd", "Qc", "Kh", "As", "2d"]) is None                # tidak berputar
    assert jenis(["Qd", "Kc", "Ah", "2s", "3d"]) is None
    assert jenis(["3h", "7h", "9h", "Jh", "Kh"]) == "flush"
    assert jenis(["9d", "9c", "9h", "4s", "4d"]) == "full house"
    assert jenis(["9d", "9c", "9h", "9s", "4d"]) == "empat"
    assert jenis(["5s", "6s", "7s", "8s", "9s"]) == "straight flush"


def test_perbandingan_kombinasi():
    k = kombinasi
    assert kalahkan(k(["3s"]), k(["3d"])) and not kalahkan(k(["Ad"]), k(["Ks", "Kh"]))
    assert kalahkan(k(["2d"]), k(["As"])) and kalahkan(k(["Ks", "Kh"]), k(["Kd", "Kc"]))
    sedang = k(["9d", "Tc", "Jh", "Qs", "Kd"])
    assert kalahkan(k(["Td", "Jc", "Qh", "Ks", "Ad"]), sedang)
    assert kalahkan(sedang, k(["Ad", "2c", "3h", "4s", "5d"]))           # A2345 straight terendah
    assert kalahkan(k(["3h", "7h", "9h", "Jh", "Kh"]), k(["Td", "Jc", "Qh", "Ks", "Ad"]))   # flush > straight
    assert kalahkan(k(["4d", "4c", "4h", "3s", "3d"]), k(["3h", "7h", "9h", "Jh", "2h"]))  # full house > flush
    assert kalahkan(k(["3d", "3c", "3h", "3s", "4d"]), k(["2d", "2c", "2h", "As", "Ad"]))  # empat > full house
    assert kalahkan(k(["5s", "6s", "7s", "8s", "9s"]), k(["2d", "2c", "2h", "2s", "4d"]))  # straight flush > empat


def test_bom_mengalahkan_dua():
    bom = kombinasi(["3d", "3c", "3h", "3s", "4d"])
    assert kalahkan(bom, kombinasi(["2d"]), ["2d"]) and kalahkan(bom, kombinasi(["2d", "2s"]), ["2d", "2s"])
    assert not kalahkan(bom, kombinasi(["As"]), ["As"])
    assert not kalahkan(kombinasi(["9d", "9c", "9h", "4s", "4d"]), kombinasi(["2d"]), ["2d"])


# ---------------------------------------------------------------- Capsa: alur
def meja_capsa(tangan):
    n = len(tangan)
    s = mulai("capsa", n)
    s["tangan"] = [list(t) for t in tangan]
    s["buka"] = min((c for t in tangan for c in t), key=lambda c: "3456789TJQKA2".index(c[0]) * 4 + "dchs".index(c[1]))
    s["giliran"] = next(p for p in range(n) if s["buka"] in tangan[p])
    s["meja"], s["lewat"], s["sudah_keluar"] = None, [], [False] * n
    return s


def test_pembagian_capsa():
    s = mulai("capsa", 3)
    assert sorted(len(t) for t in s["tangan"]) == [17, 17, 18] and s["buka"] == "3d"
    assert "3d" in s["tangan"][s["giliran"]]
    s = mulai("capsa", 2)
    assert [len(t) for t in s["tangan"]] == [13, 13] and s["buka"] in s["tangan"][s["giliran"]]
    assert [len(t) for t in mulai("capsa", 4)["tangan"]] == [13] * 4


def test_aturan_buka_dan_lewat_semua():
    s = meja_capsa([["3d", "3s", "9h"], ["5d", "Kc", "2s"], ["4c", "8d", "Ah"]])
    with pytest.raises(ActionError):
        G.validate(s, 0, {"keluar": ["9h"]})                 # harus berisi 3♦
    with pytest.raises(ActionError):
        G.validate(s, 0, {"lewat": True})                    # meja kosong
    G.apply(s, {0: {"keluar": ["3s", "3d"]}})
    assert s["buka"] is None and s["giliran"] == 1
    with pytest.raises(ActionError):
        G.validate(s, 1, {"keluar": ["Kc"]})                 # ukuran beda
    G.apply(s, {1: {"lewat": True}})
    G.apply(s, {2: {"lewat": True}})
    assert s["meja"] is None and s["giliran"] == 0           # semua lewat → P0 bebas
    G.apply(s, {0: {"keluar": ["9h"]}})
    G.apply(s, {1: {"keluar": ["Kc"]}})
    assert s["giliran"] == 2
    G.apply(s, {2: {"lewat": True}})
    G.apply(s, {0: {"lewat": True}}) if s["giliran"] == 0 else None
    assert s["giliran"] == 1 and s["meja"] is None           # P2 & P0 lewat → P1 bebas


def test_minus_kali_dua_dan_tiga():
    s = meja_capsa([["3d"], ["4d"] + [f"{a}c" for a in "56789TJQK"], ["4s", "5s"]])
    G.apply(s, {0: {"keluar": ["3d"]}})                      # P0 habis
    r = s["riwayat"][-1]
    assert r["poin"] == [0, -30, -6]                          # P1: 10 kartu ×3 (belum keluar); P2: 2 ×3
    s = meja_capsa([["3d", "9s"], ["4d", "Ac"] + [f"{a}c" for a in "56789TJQK"], ["4s", "5s"]])
    G.apply(s, {0: {"keluar": ["3d"]}})
    G.apply(s, {1: {"keluar": ["4d"]}})
    G.apply(s, {2: {"keluar": ["5s"]}})
    G.apply(s, {0: {"keluar": ["9s"]}})
    assert s["riwayat"][-1]["poin"] == [0, -20, -1]          # P1: sisa 10 kartu ×2; P2: 1 kartu ×1


def test_sah_capsa_untuk_tampilan():
    s = meja_capsa([["3d", "3s", "4h", "5c", "6d", "7s"], ["9d"], ["Kc"]])
    v = G.observe(s, 0)
    assert v["sah"]["3d"] == "Tunggal 3♦" and "3d,3s" in v["sah"] and "3d,4h,5c,6d,7s" in v["sah"]
    assert "3s" not in v["sah"]                               # tanpa 3♦ belum boleh
    assert "sah" not in G.observe(s, 1) and "tangan" in v and v["tangan"] == s["tangan"][0]
    assert "semua_tangan" not in G.public(s) and "semua_tangan" in G.full_view(s)


# ---------------------------------------------------------------- Remi 41
def test_skor41():
    assert skor41(["Ah", "Kh", "Qh", "Jh"]) == 41
    assert skor41(["Ah", "Kh", "Qh", "2s"]) == 29
    assert skor41(["2h", "3s", "4d", "5c"]) == 5 - 9
    assert skor41(["Ts", "9s", "Ah", "Kh"]) == 21 - 19


def meja41(tangan, tumpukan, giliran=0):
    s = mulai("41", len(tangan))
    s["tangan"] = [list(t) for t in tangan]
    s["tumpukan"], s["giliran"], s["fase"], s["ketuk"] = list(tumpukan), giliran, "ambil", None
    s["buang"] = [[] for _ in tangan]
    return s


def test_41_ambil_buang_dan_tepat_41():
    s = meja41([["Ah", "Kh", "Qh", "2s"], ["3c", "4c", "5c", "6c"]], ["9d", "Jh"])
    with pytest.raises(ActionError):
        G.validate(s, 0, {"ambil": "buangan"})               # belum ada buangan
    G.apply(s, {0: {"ambil": "tumpukan"}})
    assert "Jh" in s["tangan"][0] and s["fase"] == "buang"
    G.apply(s, {0: {"buang": "2s"}})
    assert s["ronde"] == 2 and s["riwayat"][-1]["poin"][0] == 41 and s["riwayat"][-1]["pemenang"] == "P0"


def test_41_ketuk_dan_giliran_terakhir():
    s = meja41([["2h", "3h", "4h", "5s"], ["3c", "4c", "5c", "6c"], ["7d", "8d", "9d", "Td"]], ["2c"] * 0 + ["9s", "8s", "7s", "6s"])
    G.apply(s, {0: {"ambil": "tumpukan"}})
    G.apply(s, {0: {"buang": "5s", "ketuk": True}})
    assert s["ketuk"] == {"oleh": 0, "sisa": 2} and s["giliran"] == 1
    G.apply(s, {1: {"ambil": "buangan"}})
    assert "5s" in s["tangan"][1]
    with pytest.raises(ActionError):
        G.validate(s, 1, {"buang": "5s", "ketuk": True})     # sudah ada yang mengetuk
    G.apply(s, {1: {"buang": "5s"}})
    G.apply(s, {2: {"ambil": "tumpukan"}})
    G.apply(s, {2: {"buang": "8s"}})
    assert s["ronde"] == 2 and len(s["riwayat"]) == 1
    assert s["riwayat"][-1]["tangan"][2] == ["7d", "8d", "9d", "Td"]


def test_41_tumpukan_habis():
    s = meja41([["2h", "3h", "4h", "5s"], ["3c", "4c", "5c", "6c"]], ["9s"])
    G.apply(s, {0: {"ambil": "tumpukan"}})
    G.apply(s, {0: {"buang": "9s"}})
    assert len(s["riwayat"]) == 1


# ---------------------------------------------------------------- Cangkulan
def meja_cangkul(tangan, tumpukan, kartu_buka="7h"):
    n = len(tangan)
    s = mulai("cangkul", n)
    s.update(tangan=[list(t) for t in tangan], tumpukan=list(tumpukan), kartu_buka=kartu_buka, jenis_trik=kartu_buka[1],
             trik=[], habis=[], perlu=list(range(n)), pembuka=0, giliran=0, log=[])
    G._lanjut_cangkul(s, [])
    return s


def test_cangkul_wajib_ikut_jenis_dan_mencangkul():
    # P0 tidak punya ♥ → mencangkul (tumpukan dari belakang: 9s lalu Qh)
    s = meja_cangkul([["2s", "3c"], ["Ah", "4c"], ["5h", "6d"]], ["Qh", "9s"])
    assert s["giliran"] == 0 and s["tangan"][0] == ["2s", "3c", "9s", "Qh"] and s["tumpukan"] == []
    assert G.observe(s, 0)["sah"] == ["Qh"]
    with pytest.raises(ActionError):
        G.validate(s, 0, {"main": "2s"})
    G.apply(s, {0: {"main": "Qh"}})
    G.apply(s, {1: {"main": "Ah"}})
    G.apply(s, {2: {"main": "5h"}})
    assert s["giliran"] == 1 and s["jenis_trik"] is None   # P1 (A♥) menang trik, buka bebas
    G.apply(s, {1: {"main": "4c"}})                         # P1 habis → peringkat 1
    assert s["habis"] == [1]
    # P2 tidak punya ♣ dan tumpukan kosong → lewat; P0 wajib 3c
    assert s["giliran"] == 0 and G.observe(s, 0)["sah"] == ["3c"]


def test_cangkul_peringkat_dan_poin():
    s = meja_cangkul([["Ah"], ["2h", "3s"], ["Kh", "4d"]], [])
    G.apply(s, {0: {"main": "Ah"}})                         # P0 habis duluan
    G.apply(s, {1: {"main": "2h"}})
    G.apply(s, {2: {"main": "Kh"}})
    # A♥ milik P0 menang trik, tapi P0 sudah habis → P1 membuka; P1 habis → tinggal P2 → ronde selesai
    assert s["giliran"] == 1 and s["jenis_trik"] is None
    G.apply(s, {1: {"main": "3s"}})
    assert s["riwayat"][-1]["poin"] == [2, 1, 0]


# ---------------------------------------------------------------- umum
def test_cek_pemain_dan_room():
    assert G.cek_pemain(G.clean_settings({"mode": "capsa"}), 5)
    assert G.cek_pemain(G.clean_settings({"mode": "41"}), 6) is None

    async def jalan():
        room = GameRoom("ABCDE", G, {"mode": "capsa"}, 30, 0.4)
        host = room.join("P0", None, _kirim, False)
        for i in range(1, 5):
            room.join(f"P{i}", None, _kirim, False)
        with pytest.raises(RoomError, match="maksimal 4"):
            await room.start(host)
    asyncio.run(jalan())


async def _kirim(_msg):
    return None


@pytest.mark.parametrize("mode,n", [("capsa", 2), ("capsa", 4), ("41", 2), ("41", 6), ("cangkul", 3), ("cangkul", 6)])
def test_bot_dan_default_menyelesaikan_game(mode, n):
    codes = [G.templates[i % len(G.templates)]["kode"] for i in range(n)]
    a = play_sync("remi", {"mode": mode}, [f"B{i}" for i in range(n)], codes, 21)
    b = play_sync("remi", {"mode": mode}, [f"B{i}" for i in range(n)], codes, 21)
    assert a["result"] == b["result"]
    assert not [e for lg in a["logs"] for e in lg if "error" in e]
    s = run_defaults(G, {"mode": mode}, [f"P{i}" for i in range(n)])
    assert len(s["riwayat"]) == {"capsa": 5, "41": 5, "cangkul": 3}[mode]


def test_privasi_tangan():
    for mode in ("capsa", "41", "cangkul"):
        s = mulai(mode, 3)
        teks = json.dumps(G.observe(s, 1))
        assert "semua_tangan" not in teks
        for c in s["tangan"][0]:
            assert f'"{c}"' not in teks or c == s.get("buka")    # kartu pembuka Capsa memang diumumkan

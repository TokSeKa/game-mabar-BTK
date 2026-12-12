"""Tes aturan Ludo & Ular Tangga."""

import pytest

from app.games.base import ActionError, rng
from app.games.g_ludo import LENGAN, ULAR_TETAP, TANGGA_TETAP, baris, papan_ular_acak
from app.games.registry import GAMES
from app.games.runner import play_sync

from .test_games import run_defaults

G = GAMES["ludo"]


def ludo(n=2, cfg=None, seed=1):
    return G.init(G.clean_settings(cfg or {}), [f"P{i}" for i in range(n)], seed)


def lempar_jadi(s, d):
    """Paksa dadu berikutnya bernilai d (cari nomor lemparan yang menghasilkan d)."""
    k = s["n_lempar"]
    while rng(s, "dadu", k).randint(1, 6) != d:
        k += 1
    s["n_lempar"] = k


def main(s, d, gerak=None):
    lempar_jadi(s, d)
    p = s["giliran"]
    ev = G.apply(s, {p: "lempar"})
    if gerak is not None:
        ev += G.apply(s, {p: {"gerak": gerak}})
    return ev


# ---------------------------------------------------------------- papan
def test_papan_panjang_start_bintang_dan_pemetaan_kursi():
    s = ludo(4)
    assert s["nl"] == 4 and s["L"] == 52 and s["lengan"] == [0, 1, 2, 3]
    assert s["start"] == [8, 21, 34, 47]
    v = G.public(s)["peta"]
    assert v["bintang"] == [16, 29, 42, 3] and set(v["aman"]) == {8, 21, 34, 47, 16, 29, 42, 3}
    s2 = ludo(2)
    assert s2["lengan"] == [0, 2] and s2["start"] == [8, 34]
    for n in (5, 6):
        s6 = ludo(n)
        assert s6["nl"] == 6 and s6["L"] == 78 and s6["lengan"] == LENGAN[6][n]
    s4 = ludo(3, {"papan": "enam"})
    assert s4["nl"] == 6 and s4["lengan"] == [0, 2, 4] and s4["start"] == [8, 34, 60]
    # petak terakhir sebelum lajur rumah = ujung luar tengah lengan sendiri (13k + 6)
    for p in range(4):
        assert G._global(s, p, s["L"] - 2) == 13 * s["lengan"][p] + 6


# ---------------------------------------------------------------- aturan gerak
def test_keluar_kandang_hanya_dengan_enam_dan_lempar_lagi():
    s = ludo(2)
    ev = main(s, 4)
    assert any(e["jenis"] == "ld_lewat" for e in ev) and s["giliran"] == 1
    s = ludo(2)
    ev = main(s, 6)
    # semua bidak di kandang = satu langkah unik → otomatis keluar, lalu lempar lagi (dapat 6)
    assert s["bidak"][0].count(0) == 1 and s["giliran"] == 0 and s["fase"] == "lempar"
    assert any(e["jenis"] == "ld_gerak" and e["otomatis"] and e["keluar"] for e in ev)


def test_tiga_enam_giliran_hangus():
    s = ludo(2)
    s["bidak"][0] = [10, 20, 30, 40]
    main(s, 6, gerak=0)
    main(s, 6, gerak=0)
    assert s["giliran"] == 0 and s["enam"] == 2
    ev = main(s, 6)
    assert any(e["jenis"] == "ld_tiga_enam" for e in ev) and s["giliran"] == 1 and s["bidak"][0][0] == 22
    s = ludo(2, {"tiga_enam": False})
    s["bidak"][0] = [10, 20, 30, 40]
    for _ in range(3):
        main(s, 6, gerak=0)
    assert s["giliran"] == 0 and s["bidak"][0][0] == 28


def test_makan_lempar_lagi_dan_petak_aman():
    s = ludo(2)
    # P0 start 8, P1 start 34. Bidak P1 di global 12 = relatif (12-34)%52 = 30.
    s["bidak"][0] = [2, -1, -1, -1]
    s["bidak"][1] = [30, -1, -1, -1]
    ev = main(s, 2)                     # satu langkah sah → otomatis ke relatif 4 = global 12
    assert s["bidak"][1][0] == -1 and any(e["jenis"] == "ld_makan" for e in ev)
    assert s["giliran"] == 0              # makan → lempar lagi
    # petak aman: bintang P0 = global 16 (relatif 8). Lawan di sana tidak bisa dimakan.
    s = ludo(2)
    s["bidak"][0] = [5, -1, -1, -1]
    s["bidak"][1] = [(16 - 34) % 52, -1, -1, -1]
    main(s, 3)
    assert s["bidak"][0][0] == 8 and s["bidak"][1][0] == (16 - 34) % 52 and s["giliran"] == 1
    # aman dimatikan → bisa dimakan
    s = ludo(2, {"aman": False})
    s["bidak"][0] = [5, -1, -1, -1]
    s["bidak"][1] = [(16 - 34) % 52, -1, -1, -1]
    main(s, 3)
    assert s["bidak"][1][0] == -1


def test_makan_semua_bidak_lawan_di_petak_dan_menumpuk_bidak_sendiri():
    s = ludo(2)
    s["bidak"][0] = [2, 4, -1, -1]
    s["bidak"][1] = [30, 30, -1, -1]
    lempar_jadi(s, 2)
    G.apply(s, {0: "lempar"})
    assert s["fase"] == "gerak"
    sah = {lg["bidak"]: lg for lg in G._legal(s, 0)}
    assert sah[0]["makan"] == 2
    G.apply(s, {0: {"gerak": 0}})
    assert s["bidak"][1] == [-1, -1, -1, -1] and s["bidak"][0][:2] == [4, 4]


def test_pas_lebih_tidak_sah_dan_pas_mati():
    s = ludo(2)
    L = s["L"]
    s["bidak"][0] = [L + 2, L + 4, L + 4, L + 4]
    ev = main(s, 5)                        # butuh 2, dapat 5 → tidak sah → lewat
    assert any(e["jenis"] == "ld_lewat" for e in ev) and s["bidak"][0][0] == L + 2
    s = ludo(2, {"pas": False})
    s["bidak"][0] = [L + 2, L + 4, L + 4, 3]
    lempar_jadi(s, 5)
    G.apply(s, {0: "lempar"})
    G.apply(s, {0: {"gerak": 0}})
    assert s["bidak"][0][0] == L + 4


def test_satu_langkah_otomatis_tidak_ada_langkah_lewat_dan_rumah_lagi():
    s = ludo(2)
    L = s["L"]
    s["bidak"][0] = [L + 1, L + 4, L + 4, -1]
    ev = main(s, 3)                        # satu-satunya langkah → rumah, otomatis; rumah → lempar lagi
    assert any(e["jenis"] == "ld_rumah" for e in ev) and s["giliran"] == 0
    s = ludo(2, {"rumah_lagi": False})
    s["bidak"][0] = [L + 1, L + 4, L + 4, -1]
    main(s, 3)
    assert s["giliran"] == 1


def test_validasi_dan_bidak_bertumpuk():
    s = ludo(2)
    s["bidak"][0] = [10, 10, 20, -1]
    with pytest.raises(ActionError):
        G.validate(s, 0, {"gerak": 0})            # belum lempar
    lempar_jadi(s, 3)
    G.apply(s, {0: "lempar"})
    assert s["fase"] == "gerak"
    assert G.validate(s, 0, {"gerak": 1}) == {"gerak": 0}      # bidak 1 di petak yang sama = langkah bidak 0
    for buruk in [{"gerak": 3}, {"gerak": 9}, "lempar", None, {"gerak": "x"}]:
        with pytest.raises(ActionError):
            G.validate(s, 0, buruk)
    with pytest.raises(ActionError):
        G.validate(s, 1, "lempar")


def test_akhir_peringkat_kemajuan_dan_sampai_habis():
    s = ludo(3)
    L = s["L"]
    s["bidak"][0] = [L + 3, L + 4, L + 4, L + 4]
    s["bidak"][1] = [5, 5, -1, -1]
    s["bidak"][2] = [20, -1, -1, -1]
    main(s, 1)
    assert G.over(s)
    r = G.result(s)
    assert r["ranking"] == [0, 2, 1] and r["skor"][1] == 12 and r["skor"][2] == 21
    s = ludo(3, {"sampai_habis": True})
    s["bidak"][0] = [L + 3, L + 4, L + 4, L + 4]
    main(s, 1)
    assert not G.over(s) and s["selesai_urut"] == [0] and s["giliran"] == 1
    # pemain yang sudah selesai dilewati
    main(s, 4)
    main(s, 4)
    assert s["giliran"] == 1


def test_lempar_otomatis():
    s = ludo(2, {"lempar_otomatis": True})
    assert s["fase"] in ("gerak", "lempar")
    assert run_defaults(G, {"lempar_otomatis": True}, ["A", "B", "C"])["selesai"]


# ---------------------------------------------------------------- ular tangga
def test_generator_ular_tangga_valid_200_seed():
    for seed in range(200):
        ular, tangga = papan_ular_acak(rng({"seed": seed}, "papan_ular"))
        assert len(ular) == 8 and len(tangga) == 8
        ujung = [x for pasangan in ular + tangga for x in pasangan]
        assert len(set(ujung)) == 32 and 1 not in ujung and 100 not in ujung
        for kepala, ekor in ular:
            assert kepala > ekor and kepala <= 99 and baris(kepala) != baris(ekor)
        for bawah, atas in tangga:
            assert bawah < atas and baris(bawah) != baris(atas)


def test_papan_tetap_memenuhi_syarat():
    ujung = [x for pasangan in ULAR_TETAP + TANGGA_TETAP for x in pasangan]
    assert len(set(ujung)) == 32
    s = G.init(G.clean_settings({"mode": "ular", "papan_ular": "tetap"}), ["A", "B"], 3)
    assert s["ular"] == sorted(ULAR_TETAP) or s["ular"] == ULAR_TETAP


def test_ular_tangga_bekerja_dan_pas100():
    s = G.init(G.clean_settings({"mode": "ular", "papan_ular": "tetap"}), ["A", "B"], 3)
    ev = main(s, 3)                     # 0 → 3 = kaki tangga → 22
    assert s["posisi"][0] == 22 and any(e["jenis"] == "ul_tangga" for e in ev)
    s["posisi"][1] = 13
    ev = main(s, 4)                     # 13 → 17 = kepala ular → 7
    assert s["posisi"][1] == 7 and any(e["jenis"] == "ul_ular" for e in ev)
    s["posisi"][0] = 97
    main(s, 5)                          # lebih dari 100 → tidak bergerak
    assert s["posisi"][0] == 97 and s["giliran"] == 1
    s["posisi"][1] = 96
    main(s, 4)
    assert G.over(s) and G.result(s)["pemenang"] == 1
    s = G.init(G.clean_settings({"mode": "ular", "papan_ular": "tetap", "pas100": False}), ["A", "B"], 3)
    s["posisi"][0] = 97
    main(s, 6)
    assert s["posisi"][0] == 100 and G.over(s)


def test_enam_lagi_ular_opsional():
    s = G.init(G.clean_settings({"mode": "ular", "papan_ular": "tetap"}), ["A", "B"], 3)
    main(s, 6)
    assert s["giliran"] == 1
    s = G.init(G.clean_settings({"mode": "ular", "papan_ular": "tetap", "enam_lagi_ular": True}), ["A", "B"], 3)
    main(s, 6)
    assert s["giliran"] == 0


# ---------------------------------------------------------------- umum
@pytest.mark.parametrize("n", range(2, 7))
@pytest.mark.parametrize("mode", ["ludo", "ular"])
def test_aksi_bawaan_menyelesaikan_game(n, mode):
    s = run_defaults(G, {"mode": mode}, [f"P{i}" for i in range(n)], seed=n)
    assert s["selesai"] and len(s["selesai_urut"]) >= 1


def test_bot_lawan_bot_dan_deterministik():
    kode = [t["kode"] for t in G.templates]
    for n in (2, 4, 6):
        names = [f"B{i}" for i in range(n)]
        a = play_sync("ludo", {}, names, [kode[i % 3] for i in range(n)], 7)
        b = play_sync("ludo", {}, names, [kode[i % 3] for i in range(n)], 7)
        assert a["result"] == b["result"]
        assert not [e for lg in a["logs"] for e in lg if "error" in e]
    u = play_sync("ludo", {"mode": "ular"}, ["A", "B"], [kode[0], kode[1]], 7)
    assert u["result"]["skor"][u["result"]["pemenang"]] == 100

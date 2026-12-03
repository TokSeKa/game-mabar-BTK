"""Undercover (Impostor & Mr. White) dan Buka Tirai (pilih tirai ala Super Deal)."""
import json

import pytest

from app.games.base import ActionError
from app.games.g_tirai import KALI_SUPER, Tirai
from app.games.g_undercover import IMPOSTOR, NORMAL, POIN, WHITE, Undercover

U = Undercover()
T = Tirai()


@pytest.fixture()
def client(tmp_path):
    from .test_susun import client as buat
    yield from buat.__wrapped__(tmp_path)


# ---------------------------------------------------------------- Undercover
def uc(n=5, seed=3, **cfg):
    c = U.clean_settings(cfg)
    return U.init(c, [f"P{i}" for i in range(n)], seed)


def atur_peran(s, peran):
    """Paksa susunan peran (urutan kursi) untuk tes, lalu mulai ulang ronde 1."""
    s["peran"] = list(peran)
    s["ronde"] = 0
    U._ronde_baru(s)


def semua_petunjuk(s):
    while s["fase"] in ("petunjuk", "seri_petunjuk"):
        p = U.pending(s)[0]
        U.apply(s, {p: U.validate(s, p, {"petunjuk": f"clue{p}"})})


def vote(s, pilihan: dict[int, int | None]):
    acts = {p: U.validate(s, p, {"pilih": pilihan.get(p)}) for p in U.pending(s)}
    return U.apply(s, acts)


def test_uc_komposisi_kata_dan_rahasia():
    s = uc(6)
    assert sorted(s["peran"]).count(IMPOSTOR) == 1 and s["peran"].count(WHITE) == 1
    assert s["kata"][NORMAL] != s["kata"][IMPOSTOR]
    for p, r in enumerate(s["peran"]):
        v = U.observe(s, p)
        assert "kata" not in v and "peran" not in v
        assert v["kata_saya"] == (None if r == WHITE else s["kata"][r])
        assert v["peran_saya"] == ("Mr. White" if r == WHITE else None)     # Normal & Impostor tidak diberi tahu
    assert U.public(s)["komposisi"] == {"normal": 4, "impostor": 1, "mr_white": 1}
    assert "kata" in U.full_view(s)
    s2 = uc(6, impostor_tahu=True)
    assert all(U.observe(s2, p)["peran_saya"] for p in range(6))
    s3 = uc(4, mr_white=2, impostor=2)          # terlalu banyak penyusup: dikurangi otomatis
    assert s3["peran"].count(NORMAL) == 3


def test_uc_mr_white_tidak_pernah_giliran_pertama():
    for seed in range(60):
        s = uc(5, seed=seed)
        assert s["peran"][s["urutan"][0]] != WHITE
        assert sorted(s["urutan"]) == [0, 1, 2, 3, 4]


def test_uc_validasi_petunjuk_dan_vote():
    s = uc(5)
    atur_peran(s, [NORMAL, NORMAL, IMPOSTOR, WHITE, NORMAL])
    s["kata"] = {NORMAL: "nasi goreng", IMPOSTOR: "mi goreng"}
    p = U.pending(s)[0]
    with pytest.raises(ActionError):
        U.validate(s, (p + 1) % 5, {"petunjuk": "halo"})
    if s["peran"][p] != WHITE:
        kata = s["kata"][s["peran"][p]]
        with pytest.raises(ActionError):
            U.validate(s, p, {"petunjuk": f"pokoknya {kata.upper()}!"})
    with pytest.raises(ActionError):
        U.validate(s, p, {"petunjuk": "   "})
    assert U.validate(s, p, {"petunjuk": "  pedas   enak " + "x" * 60})["petunjuk"].startswith("pedas enak x")
    semua_petunjuk(s)
    assert s["fase"] == "vote" and U.pending(s) == [0, 1, 2, 3, 4]
    with pytest.raises(ActionError):
        U.validate(s, 1, {"pilih": 1})
    with pytest.raises(ActionError):
        U.validate(s, 1, {"pilih": 9})
    assert U.validate(s, 1, "lewat") == {"pilih": None}


def test_uc_normal_menang_setelah_penyusup_keluar_dan_white_salah_tebak():
    s = uc(5)
    atur_peran(s, [NORMAL, NORMAL, IMPOSTOR, WHITE, NORMAL])
    s["kata"] = {NORMAL: "kucing", IMPOSTOR: "harimau"}
    semua_petunjuk(s)
    ev = vote(s, {0: 2, 1: 2, 3: 2, 4: 2, 2: 0})
    assert any(e["jenis"] == "uc_keluar" and e["pemain"] == "P2" and e["peran"] == "Impostor" for e in ev)
    assert s["fase"] == "petunjuk" and s["ronde"] == 2 and not s["hidup"][2]
    semua_petunjuk(s)
    vote(s, {0: 3, 1: 3, 4: 3, 3: 0})
    assert s["fase"] == "tebak" and U.pending(s) == [3]
    U.apply(s, {3: U.validate(s, 3, {"tebak": "anjing"})})
    assert U.over(s) and s["pemenang"] == NORMAL
    assert U.scores(s) == [2.0, 2.0, 0.0, 0.0, 2.0]
    assert U.public(s)["kata"] == {"normal": "kucing", "impostor": "harimau"}


def test_uc_mr_white_menang_kalau_tebakan_benar_walau_salah_ketik():
    s = uc(5)
    atur_peran(s, [WHITE, NORMAL, NORMAL, IMPOSTOR, NORMAL])
    s["kata"] = {NORMAL: "kolam renang", IMPOSTOR: "pantai"}
    semua_petunjuk(s)
    vote(s, {1: 0, 2: 0, 3: 0, 4: 0, 0: 1})
    ev = U.apply(s, {0: U.validate(s, 0, {"tebak": "Kolam Renag"})})
    assert ev[0]["benar"] and U.over(s) and s["pemenang"] == WHITE
    assert U.scores(s)[0] == POIN[WHITE] and sum(U.scores(s)) == POIN[WHITE]


def test_uc_penyusup_menang_kalau_normal_tinggal_satu():
    s = uc(4, mr_white=0)
    atur_peran(s, [IMPOSTOR, NORMAL, NORMAL, NORMAL])
    semua_petunjuk(s)
    vote(s, {0: 1, 1: 2, 2: 1, 3: 1})
    assert not s["hidup"][1] and s["fase"] == "petunjuk"
    semua_petunjuk(s)
    vote(s, {0: 2, 2: 3, 3: 2})
    assert U.over(s) and s["pemenang"] == "penyusup" and U.scores(s) == [10.0, 0, 0, 0]


def test_uc_suara_seri_tiga_cara():
    s = uc(5, mr_white=0)
    atur_peran(s, [IMPOSTOR, NORMAL, NORMAL, NORMAL, NORMAL])
    semua_petunjuk(s)
    ev = vote(s, {0: 1, 1: 0, 2: 0, 3: 1, 4: None})
    assert any(e["jenis"] == "uc_seri" for e in ev) and s["fase"] == "seri_petunjuk"
    assert U.pending(s) in ([0], [1]) and s["calon"] == [0, 1]
    semua_petunjuk(s)
    assert s["fase"] == "seri_vote"
    with pytest.raises(ActionError):
        U.validate(s, 2, {"pilih": 3})          # hanya yang seri boleh dipilih
    ev = vote(s, {0: 1, 1: 0, 2: 0, 3: 1, 4: None})
    assert any(e["jenis"] == "uc_aman" for e in ev) and s["ronde"] == 2 and all(s["hidup"])
    s = uc(5, mr_white=0, seri="acak")
    atur_peran(s, [IMPOSTOR, NORMAL, NORMAL, NORMAL, NORMAL])
    semua_petunjuk(s)
    vote(s, {0: 1, 1: 0, 2: 0, 3: 1})
    assert s["hidup"].count(False) == 1 and s["vote"][-1]["keluar"] in (0, 1)
    s = uc(5, mr_white=0, seri="aman")
    atur_peran(s, [IMPOSTOR, NORMAL, NORMAL, NORMAL, NORMAL])
    semua_petunjuk(s)
    vote(s, {0: 1, 1: 0})
    assert all(s["hidup"]) and s["ronde"] == 2


def test_uc_mode_lisan_dan_aksi_bawaan_menyelesaikan_game():
    s = uc(4, petunjuk="lisan")
    p = U.pending(s)[0]
    assert U.validate(s, p, "selesai") == {"petunjuk": None}
    langkah = 0
    while not U.over(s):
        U.apply(s, {q: U.default(s, q) for q in U.pending(s)})
        langkah += 1
        json.dumps(U.public(s))
        assert langkah < 200
    assert s["pemenang"] == "penyusup"          # semua abstain sampai batas ronde: penyusup bertahan


def test_uc_kata_host_dan_peran_tersembunyi():
    s = uc(5, sumber="host", kata_host="sate / gulai\n", ungkap_peran=False)
    assert set(s["kata"].values()) == {"sate", "gulai"}
    atur_peran(s, [NORMAL, NORMAL, IMPOSTOR, WHITE, NORMAL])
    semua_petunjuk(s)
    ev = vote(s, {0: 2, 1: 2, 3: 2, 4: 2})
    assert [e for e in ev if e["jenis"] == "uc_keluar"][0]["peran"] is None
    assert U.public(s)["keluar"][0]["peran"] is None and U.full_view(s)["keluar"][0]["peran"] == "Impostor"


def test_uc_room_kata_rahasia(client):
    from .test_hub import until
    with client.websocket_connect("/ws/main") as a, client.websocket_connect("/ws/main") as b, \
            client.websocket_connect("/ws/main") as c:
        a.send_json({"type": "buat", "game": "undercover", "nama": "Ani", "settings": {"mr_white": 0}})
        kode = until(a, "masuk")["kode"]
        for w, nm in ((b, "Budi"), (c, "Citra")):
            w.send_json({"type": "gabung", "kode": kode, "nama": nm})
            until(w, "masuk")
        a.send_json({"type": "mulai"})
        views = [until(w, "update")["view"] for w in (a, b, c)]
        kata = [v["kata_saya"] for v in views]
        assert len(set(kata)) == 2 and all(k for k in kata)
        assert all("kata" not in v and v["peran_saya"] is None for v in views)


# ---------------------------------------------------------------- Buka Tirai
def tr(n=3, seed=5, **cfg):
    c = T.clean_settings(cfg)
    return T.init(c, [f"P{i}" for i in range(n)], seed)


def pilih(s, tirai: dict[int, int]):
    return T.apply(s, {p: T.validate(s, p, {"tirai": t}) for p, t in tirai.items()})


def tawar(s, k: dict[int, str]):
    return T.apply(s, {p: T.validate(s, p, {"pilih": x}) for p, x in k.items()})


def test_tr_awal_tirai_tersembunyi_daftar_terlihat():
    s = tr(3)
    v = T.public(s)
    assert v["jumlah"] == 4 and all(t["isi"] is None for t in v["tirai"])
    assert len(v["daftar"]) == 4 and v["daftar"][0]["nilai"] >= v["daftar"][-1]["nilai"]
    assert {x["jenis"] for x in v["daftar"]} >= {"sedang", "kecil", "zonk"}
    assert all(t["isi"] for t in T.full_view(s)["tirai"])
    assert "daftar" not in T.public(tr(3, daftar_hadiah=False))
    assert tr(9)["isi"].__len__() == 6 and tr(2, jumlah_tirai=8)["isi"].__len__() == 8


def test_tr_intip_tawaran_dan_bagi_rata():
    s = tr(3)
    ev = pilih(s, {0: 1, 1: 1, 2: 2})
    intip = s["intip"]
    assert intip in (0, 3) and ev[0]["intip"]["huruf"] == "ABCD"[intip]
    v = T.observe(s, 0)
    assert v["fase"] == "tawar" and v["tirai"][intip]["isi"] and v["tirai_saya"] == 1
    assert v["tirai"][1]["pemilih"] == ["P0", "P1"] and set(v["tawaran"]) == {"P0", "P1", "P2"}
    assert all(t["isi"] is None for i, t in enumerate(v["tirai"]) if i != intip)
    with pytest.raises(ActionError):
        T.validate(s, 0, {"pilih": "lari"})
    b = s["isi"][1]["nilai"]
    tawaran, kotak = dict(s["tawaran"]), dict(s["kotak"])
    ev = tawar(s, {0: "tetap", 1: "tetap", 2: "kotak"})
    h = ev[0]["hasil"]
    assert h["P0"]["nilai"] == h["P1"]["nilai"] == b // 2 and h["P2"]["nilai"] == kotak[2]["nilai"]
    assert s["skor"] == [b // 2, b // 2, kotak[2]["nilai"]] and s["ronde"] == 2 and s["fase"] == "pilih"
    # teman setirai ambil amplop: isi tirai jadi milik yang bertahan
    s = tr(3)
    pilih(s, {0: 1, 1: 1, 2: 2})
    b = s["isi"][1]["nilai"]
    tawaran = dict(s["tawaran"])
    tawar(s, {0: "tetap", 1: "amplop", 2: "tetap"})
    assert s["skor"][0] == b and s["skor"][1] == tawaran[1]


def test_tr_tanpa_tawaran_langsung_dibuka():
    s = tr(2, tawaran=False, intip=False)
    ev = pilih(s, {0: 0, 1: 2})
    assert ev[-1]["jenis"] == "tr_buka" and s["ronde"] == 2 and s["skor"] == [ev[-1]["isi"][0]["nilai"], ev[-1]["isi"][2]["nilai"]]


def test_tr_validasi():
    s = tr(2)
    for a in ("A", {"tirai": 7}, {"tirai": -1}, {"tirai": "x"}, {}):
        with pytest.raises(ActionError):
            T.validate(s, 0, a)
    s = tr(2, kotak=False)
    pilih(s, {0: 0, 1: 1})
    with pytest.raises(ActionError):
        T.validate(s, 0, {"pilih": "kotak"})


def test_tr_super_deal_dan_main_sampai_selesai():
    s = tr(3, ronde=2)
    for _ in range(2):
        T.apply(s, {p: T.default(s, p) for p in T.pending(s)})
        T.apply(s, {p: T.default(s, p) for p in T.pending(s)})
    assert s["fase"] == "super" and not T.over(s)
    s["skor"] = [1000, 2000, 3000]
    with pytest.raises(ActionError):
        T.validate(s, 0, {"super": 3})
    ev = T.apply(s, {0: {"super": 0}, 1: {"super": 2}, 2: {"super": None}})
    isi = ev[0]["isi"]
    assert sorted(isi) == sorted(KALI_SUPER) and T.over(s)
    assert s["skor"] == [1000 * isi[0], 2000 * isi[2], 3000]
    assert T.public(s)["super"]["hasil"]["P0"]["kali"] == isi[0]
    json.dumps(T.full_view(s))
    s = tr(2, ronde=2, super_deal=False)
    for _ in range(4):
        T.apply(s, {p: T.default(s, p) for p in T.pending(s)})
    assert T.over(s) and sum(s["skor"]) == sum(sum(h["nilai"] for h in r["hasil"].values()) for r in s["riwayat"])

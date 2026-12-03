"""Game strategi baru: Dadu Bohong, Kudeta, dan seterusnya."""
import json

import pytest

from app.games.base import ActionError
from app.games.g_dadu import DaduBohong
from app.games.g_kudeta import BENDAHARA, DUTA, PANGLIMA, PEMBUNUH, PERMAISURI, Kudeta

D = DaduBohong()
K = Kudeta()


def main_bawaan(g, s, batas=3000):
    k = 0
    while not g.over(s):
        g.apply(s, {p: g.default(s, p) for p in g.pending(s)})
        for p in range(len(s["names"])):
            json.dumps(g.observe(s, p))
        k += 1
        assert k < batas
    json.dumps(g.full_view(s))
    return s


# ---------------------------------------------------------------- Dadu Bohong
def dd(n=3, seed=4, **cfg):
    return D.init(D.clean_settings(cfg), [f"P{i}" for i in range(n)], seed)


def test_dd_rahasia_dan_aturan_tawar():
    s = dd()
    p = s["giliran"]
    v = D.observe(s, p)
    assert len(v["dadu_saya"]) == 5 and "dadu" not in v and v["total"] == 15
    with pytest.raises(ActionError):
        D.validate(s, p, {"tawar": [2, 1]})               # pembuka tidak boleh angka 1 (joker)
    with pytest.raises(ActionError):
        D.validate(s, p, "bohong")                         # belum ada tawaran
    with pytest.raises(ActionError):
        D.validate(s, (p + 1) % 3, {"tawar": [1, 2]})
    D.apply(s, {p: D.validate(s, p, {"tawar": [4, 3]})})
    q = s["giliran"]
    for bad in ([4, 2], [3, 6], [1, 1], [16, 2]):
        with pytest.raises(ActionError):
            D.validate(s, q, {"tawar": bad})
    assert D.validate(s, q, {"tawar": [4, 5]}) and D.validate(s, q, {"tawar": [2, 1]})   # angka 1: setengahnya
    D.apply(s, {q: {"tawar": [2, 1]}})
    r = s["giliran"]
    with pytest.raises(ActionError):
        D.validate(s, r, {"tawar": [4, 6]})                # kembali dari angka 1 minimal 2×2+1 = 5
    assert D.validate(s, r, {"tawar": [5, 2]})


def test_dd_bohong_dan_tepat_mengubah_dadu():
    s = dd()
    s["lempar"] = [[1, 3, 3, 4, 6], [2, 3, 5, 5, 6], [1, 1, 3, 6, 6]]
    p = s["giliran"]
    D.apply(s, {p: {"tawar": [6, 3]}})                     # angka 3: 3,3,3,3 + joker 1,1,1 = 7 ≥ 6 → jujur
    q = s["giliran"]
    ev = D.apply(s, {q: "bohong"})
    buka = [e for e in ev if e["jenis"] == "dd_buka"][0]
    assert buka["ada"] == 7 and s["jml"][q] == 4 and s["giliran"] == q
    s["lempar"] = [[2, 2, 2, 2, 2] if x != q else [1, 2, 2, 5] for x in range(3)]
    D.apply(s, {q: {"tawar": [14, 2]}})
    r = s["giliran"]
    D.apply(s, {r: "tepat"})                               # 2: 5+5+... tepat 14?
    ada = s["riwayat"][-1]["ada"]
    assert (s["jml"][r] == 5) == (ada == 14)


def test_dd_main_sampai_ada_pemenang():
    s = main_bawaan(D, dd(4, seed=9))
    assert sum(1 for j in s["jml"] if j > 0) == 1 and sorted(D.scores(s)) == [0.0, 1.0, 2.0, 3.0]
    s2 = main_bawaan(D, dd(2, seed=1, joker=False, tepat=False, dadu=2))
    assert D.over(s2)


# ---------------------------------------------------------------- Kudeta
def kd(n=3, seed=2, **cfg):
    return K.init(K.clean_settings(cfg), [f"P{i}" for i in range(n)], seed)


def atur(s, kartu):
    s["kartu"] = [[{"r": r, "buka": False} for r in ks] for ks in kartu]
    s["giliran"] = 0


def tanggap(s, isi=None):
    isi = isi or {}
    return K.apply(s, {p: K.validate(s, p, isi.get(p, "lewat")) for p in K.pending(s)})


def test_kd_rahasia_dan_pendapatan():
    s = kd()
    v = K.observe(s, 1)
    assert len(v["kartu_saya"]) == 2 and all(x is None for pl in v["pemain"] for x in pl["kartu"])
    atur(s, [[BENDAHARA, PEMBUNUH], [PANGLIMA, DUTA], [PERMAISURI, DUTA]])
    K.apply(s, {0: K.validate(s, 0, {"aksi": "pendapatan"})})
    assert s["koin"][0] == 3 and s["giliran"] == 1 and s["fase"] == "aksi"
    with pytest.raises(ActionError):
        K.validate(s, 1, {"aksi": "kudeta", "target": 0})   # koin kurang


def test_kd_tantang_bohong_dan_jujur():
    s = kd()
    atur(s, [[PANGLIMA, DUTA], [PERMAISURI, DUTA], [BENDAHARA, BENDAHARA]])
    K.apply(s, {0: K.validate(s, 0, {"aksi": "pajak"})})      # P0 bukan Bendahara
    assert s["fase"] == "respon" and K.pending(s) == [1, 2]
    tanggap(s, {2: "tantang"})
    assert s["fase"] == "buang" and s["tunggu"] == 0 and s["koin"][0] == 2
    K.apply(s, {0: K.validate(s, 0, {"buang": 1})})
    assert s["kartu"][0][1]["buka"] and s["giliran"] == 1
    # P1 mengaku Duta (benar) lalu ditantang P2: P2 kehilangan kartu, kartu Duta P1 diganti baru
    K.apply(s, {1: {"aksi": "tukar"}})
    tanggap(s, {2: "tantang"})
    assert s["fase"] == "buang" and s["tunggu"] == 2
    K.apply(s, {2: {"buang": 0}})
    assert s["fase"] == "tukar" and len(K.observe(s, 1)["pilihan_tukar"]) == 4
    K.apply(s, {1: K.validate(s, 1, {"simpan": [2, 3]})})
    assert s["giliran"] == 2 and len(s["dek"]) == 15 - 6


def test_kd_blok_dan_tantangan_blok():
    s = kd()
    atur(s, [[PEMBUNUH, DUTA], [PERMAISURI, PANGLIMA], [BENDAHARA, DUTA]])
    s["koin"] = [3, 2, 2]
    K.apply(s, {0: K.validate(s, 0, {"aksi": "bunuh", "target": 1})})
    assert s["koin"][0] == 0
    with pytest.raises(ActionError):
        K.validate(s, 2, {"blok": PERMAISURI})               # bukan sasaran
    tanggap(s, {1: {"blok": PERMAISURI}})
    assert s["fase"] == "respon_blok" and K.pending(s) == [0, 2]
    tanggap(s, {0: "tantang"})                                 # P1 memang Permaisuri: P0 kehilangan kartu
    assert s["fase"] == "buang" and s["tunggu"] == 0
    K.apply(s, {0: {"buang": 1}})
    assert all(not k["buka"] for k in s["kartu"][1]) and s["giliran"] == 1
    # rampas diblok dengan bohong lalu ditantang: blok batal, rampas jalan
    s["koin"] = [0, 2, 5]
    K.apply(s, {1: {"aksi": "rampas", "target": 2}})
    tanggap(s, {2: {"blok": PANGLIMA}})
    tanggap(s, {1: "tantang"})
    assert s["kartu"][2][0]["buka"] or s["fase"] == "buang"
    if s["fase"] == "buang":
        K.apply(s, {2: {"buang": 0}})
    assert s["koin"][1] == 4 and s["koin"][2] == 3


def test_kd_kehilangan_dua_kartu_sekaligus_dan_keluar():
    s = kd()
    atur(s, [[PEMBUNUH, DUTA], [BENDAHARA, PANGLIMA], [DUTA, DUTA]])
    s["koin"] = [3, 0, 0]
    K.apply(s, {0: {"aksi": "bunuh", "target": 1}})
    tanggap(s, {1: "tantang"})                                 # P0 memang Pembunuh: P1 kalah tantangan lalu terbunuh
    K.apply(s, {1: {"buang": 0}})
    assert not K._hidup(s, 1) and s["keluar"] == [1] and s["giliran"] == 2


def test_kd_wajib_kudeta_dan_main_sampai_selesai():
    s = kd()
    s["koin"][s["giliran"]] = 10
    with pytest.raises(ActionError):
        K.validate(s, s["giliran"], {"aksi": "pajak"})
    s = main_bawaan(K, kd(4, seed=3))
    assert len(K._pemain_hidup(s)) == 1


# ---------------------------------------------------------------- Sandi Kata
from app.games.g_lauk import RebutanLauk  # noqa: E402
from app.games.g_pagar import AduPagar  # noqa: E402
from app.games.g_sandi import KATA as KATA_SANDI, SandiKata  # noqa: E402

S = SandiKata()
L = RebutanLauk()
P = AduPagar()


def sk(n=4, seed=5, **cfg):
    return S.init(S.clean_settings(cfg), [f"P{i}" for i in range(n)], seed)


def test_sk_papan_tim_dan_rahasia_kunci():
    assert len(set(KATA_SANDI)) == len(KATA_SANDI) >= 300
    s = sk()
    assert s["tim"] == ["merah", "biru", "merah", "biru"]
    t = s["mulai"]
    assert s["kunci"].count(t) == 9 and s["kunci"].count("bom") == 1 and s["kunci"].count("netral") == 7
    sp = s["pemberi"][t]
    assert all(w is not None for w in S.observe(s, sp)["warna"])
    tebak = [p for p in range(4) if p not in s["pemberi"].values()]
    assert all(w is None for w in S.observe(s, tebak[0])["warna"]) and all(w is None for w in S.public(s)["warna"])


def test_sk_sandi_tidak_boleh_kata_papan_dan_alur_tebak():
    s = sk()
    t = s["giliran"]
    sp = s["pemberi"][t]
    with pytest.raises(ActionError):
        S.validate(s, sp, {"sandi": s["kata"][0].upper(), "jumlah": 1})
    with pytest.raises(ActionError):
        S.validate(s, sp, {"sandi": "dua kata", "jumlah": 1})
    S.apply(s, {sp: S.validate(s, sp, {"sandi": "zzqx", "jumlah": 1})})
    assert s["fase"] == "tebak" and s["sisa_tebak"] == 2
    penebak = S.pending(s)
    milik = [i for i, k in enumerate(s["kunci"]) if k == t]
    S.apply(s, {p: S.validate(s, p, {"pilih": milik[0]}) for p in penebak})
    assert s["buka"][milik[0]] and s["fase"] == "tebak" and s["sisa_tebak"] == 1
    netral = s["kunci"].index("netral")
    S.apply(s, {p: {"pilih": netral} for p in penebak})
    assert s["giliran"] != t and s["fase"] == "sandi"


def test_sk_bom_dan_habis():
    s = sk(6)
    t = s["giliran"]
    S.apply(s, {s["pemberi"][t]: {"sandi": "zzqx", "jumlah": 2}})
    penebak = S.pending(s)
    assert len(penebak) == 2
    bom = s["kunci"].index("bom")
    lain = next(i for i, k in enumerate(s["kunci"]) if k == t)
    S.apply(s, {penebak[0]: {"pilih": bom}, penebak[1]: {"pilih": lain}})     # seri: pilihan kursi paling awal
    assert s["pemenang"] == ("biru" if t == "merah" else "merah") and S.over(s)
    s = sk()
    t = s["giliran"]
    for i, k in enumerate(s["kunci"]):
        if k == t:
            s["buka"][i] = True
    s["buka"][next(i for i, k in enumerate(s["kunci"]) if k == t)] = False
    S.apply(s, {s["pemberi"][t]: {"sandi": "zzqx", "jumlah": 1}})
    S.apply(s, {p: {"pilih": next(i for i, k in enumerate(s["kunci"]) if k == t and not s["buka"][i])} for p in S.pending(s)})
    assert s["pemenang"] == t and S.scores(s) == [1.0 if x == t else 0.0 for x in s["tim"]]


def test_sk_aksi_bawaan_tetap_selesai_dengan_kata_host():
    s = sk(4, sumber="host", kata_host="\n".join(f"kata{i}" for i in range(30)))
    assert all(w.startswith("kata") for w in s["kata"])
    s["giliran"] = s["giliran"]
    k = 0
    while not S.over(s) and k < 80:
        t = s["giliran"]
        if s["fase"] == "sandi":
            S.apply(s, {s["pemberi"][t]: {"sandi": "zzqx", "jumlah": 1}})
        else:
            i = next(i for i, b in enumerate(s["buka"]) if not b)
            S.apply(s, {p: {"pilih": i} for p in S.pending(s)})
        k += 1
    assert S.over(s)


# ---------------------------------------------------------------- Rebutan Lauk
def test_lk_nilai_meja_dan_mayoritas():
    nm = RebutanLauk.nilai_meja(["sambal", "telur", "ayam", "tempe", "tempe", "tempe", "sate", "sate", "sate", "bakwan", "bakwan"])
    assert nm == {"lauk": 3 + 3, "tempe": 5, "sate": 10, "bakwan": 3}
    assert RebutanLauk.mayoritas([5, 5, 2], 6, 3) == [3, 3, 0]
    assert RebutanLauk.mayoritas([5, 3, 3], 6, 3) == [6, 1, 1]
    assert RebutanLauk.mayoritas([0, 0, 3], 6, 0, 6) == [-3, -3, 6]


def test_lk_draft_oper_dan_main_sampai_selesai():
    s = L.init(L.clean_settings({}), ["A", "B", "C"], 3)
    assert [len(h) for h in s["tangan"]] == [9, 9, 9]
    tangan_b = [c["id"] for c in s["tangan"][1]]
    L.apply(s, {0: {"ambil": 0}, 1: L.validate(s, 1, {"ambil": 2}), 2: {"ambil": 0}})
    assert [c["id"] for c in s["tangan"][2]] == [x for k, x in enumerate(tangan_b) if k != 2]   # dioper ke kanan
    with pytest.raises(ActionError):
        L.validate(s, 0, {"ambil": 8})
    main_bawaan(L, s)
    assert s["ronde"] == 3 and len(s["riwayat"]) == 3 and "es" in s["riwayat"][-1]
    s8 = main_bawaan(L, L.init(L.clean_settings({}), [f"P{i}" for i in range(8)], 1))
    assert L.over(s8)


# ---------------------------------------------------------------- Adu Pagar
def pg(n=2, **cfg):
    return P.init(P.clean_settings(cfg), [f"P{i}" for i in range(n)], 1)


def test_pg_langkah_lompat_dan_pagar():
    s = pg()
    assert sorted(P.langkah_sah(s, 0)) == [[7, 4], [8, 3], [8, 5]]
    s["pos"] = [[4, 4], [3, 4]]
    assert [2, 4] in P.langkah_sah(s, 0)                       # lompat lurus
    s["pagar"] = [[2, 4, "h"]]
    sah = P.langkah_sah(s, 0)
    assert [2, 4] not in sah and [3, 3] in sah and [3, 5] in sah   # terhalang pagar: serong
    with pytest.raises(ActionError):
        P.validate(s, 0, {"pagar": [2, 3, "h"]})              # bertumpuk sebagian
    with pytest.raises(ActionError):
        P.validate(s, 0, {"pagar": [2, 4, "v"]})              # bersilang
    assert P.validate(s, 0, {"pagar": [5, 0, "h"]})


def test_pg_pagar_tidak_boleh_menutup_jalan():
    s = pg()
    s["pagar"] = [[0, 0, "h"], [0, 2, "h"], [0, 4, "h"], [0, 6, "h"]]
    with pytest.raises(ActionError):
        P.validate(s, 0, {"pagar": [0, 7, "v"]})               # kolom 8 baris 0 tertutup dari bawah & kiri
    s = pg()
    s["sisa"][0] = 0
    with pytest.raises(ActionError):
        P.validate(s, 0, {"pagar": [3, 3, "h"]})


def test_pg_aksi_bawaan_membawa_ke_tujuan():
    s = main_bawaan(P, pg(4))
    assert s["pemenang"] is not None and P.scores(s).count(1.0) == 1


def test_sk_aksi_bawaan_berhenti_kalau_macet():
    s = main_bawaan(S, sk(4))
    assert s["sebab"] == "macet" and s["pemenang"] in ("merah", "biru", "seri")



# ---------------------------------------------------------------- Dewan Rahasia
from app.games.g_blok import BENTUK, KEPING, BlokWilayah  # noqa: E402
from app.games.g_dewan import BOS, JUJUR, KORUP, SINDIKAT, DewanRahasia  # noqa: E402

W = DewanRahasia()
B = BlokWilayah()


def dw(n=5, seed=3):
    return W.init(W.clean_settings({}), [f"P{i}" for i in range(n)], seed)


def tetapkan(s, peran):
    s["peran"] = list(peran)
    s["ketua"] = 0


def pilih_semua(s, x="ya"):
    return W.apply(s, {p: W.validate(s, p, x) for p in W.pending(s)})


def test_dw_peran_dan_pengetahuan():
    s = dw(7)
    assert s["peran"].count(BOS) == 1 and s["peran"].count(SINDIKAT) == 2
    bos = s["peran"].index(BOS)
    sind = s["peran"].index(SINDIKAT)
    assert W.observe(s, bos)["kenal"] == {}                       # 7 pemain: Bos tidak kenal anak buahnya
    assert set(W.observe(s, sind)["kenal"].values()) == {"Sindikat", "Bos Sindikat"}
    jujur = s["peran"].index(JUJUR)
    assert W.observe(s, jujur)["kenal"] == {} and "peran" not in W.public(s)
    s5 = dw(5)
    assert len(W.observe(s5, s5["peran"].index(BOS))["kenal"]) == 1


def test_dw_alur_pemilihan_dan_legislasi():
    s = dw(5)
    tetapkan(s, [JUJUR, JUJUR, JUJUR, SINDIKAT, BOS])
    with pytest.raises(ActionError):
        W.validate(s, 0, {"wakil": 0})
    W.apply(s, {0: W.validate(s, 0, {"wakil": 1})})
    assert s["fase"] == "pilih" and W.pending(s) == [0, 1, 2, 3, 4]
    pilih_semua(s, "ya")
    assert s["fase"] == "ketua_buang" and len(W.observe(s, 0)["tangan"]) == 3 and "tangan" not in W.observe(s, 1)
    W.apply(s, {0: {"buang": 0}})
    assert s["fase"] == "wakil_buang" and len(W.observe(s, 1)["tangan"]) == 2
    with pytest.raises(ActionError):
        W.validate(s, 1, {"veto": True})                           # veto baru setelah 5 korup
    W.apply(s, {1: {"buang": 0}})
    assert s["bersih"] + s["korup"] == 1 and s["ketua"] == 1 and s["batas"] == [0, 1]
    assert 1 not in W._boleh_wakil(s) and 0 in W._boleh_wakil(s)      # 5 pemain: hanya wakil terakhir yang dibatasi


def test_dw_tiga_gagal_dan_bos_jadi_wakil():
    s = dw(5)
    tetapkan(s, [JUJUR, JUJUR, JUJUR, SINDIKAT, BOS])
    for _ in range(3):
        W.apply(s, {s["ketua"]: W.default(s, s["ketua"])})
        pilih_semua(s, "tidak")
    assert s["bersih"] + s["korup"] == 1 and s["gagal"] == 0 and s["batas"] == [None, None]
    s["korup"] = 3
    k = s["ketua"]
    W.apply(s, {k: {"wakil": 4 if k != 4 else 3}})
    pilih_semua(s, "ya")
    if k != 4:
        assert s["pemenang"] == SINDIKAT and s["sebab"] == "bos_wakil" and W.scores(s) == [0, 0, 0, 1.0, 1.0]


def test_dw_kuasa_selidik_penjara_dan_veto():
    s = dw(7)
    tetapkan(s, [JUJUR, JUJUR, JUJUR, JUJUR, SINDIKAT, SINDIKAT, BOS])
    s["dek"] = [KORUP] * 17
    W.apply(s, {0: {"wakil": 1}})
    pilih_semua(s)
    W.apply(s, {0: {"buang": 0}})
    W.apply(s, {1: {"buang": 0}})
    assert s["korup"] == 1 and s["fase"] == "calon"                 # 7 pemain: korup pertama tanpa kuasa
    W.apply(s, {1: {"wakil": 2}})
    pilih_semua(s)
    W.apply(s, {1: {"buang": 0}})
    W.apply(s, {2: {"buang": 0}})
    assert s["fase"] == "kuasa" and s["kuasa"] == "selidik"
    W.apply(s, {1: W.validate(s, 1, {"sasaran": 6})})
    assert any("Sindikat" in x for x in W.observe(s, 1)["rahasia"]) and s["ketua"] == 2
    s["korup"] = 5
    s["fase"], s["kuasa"], s["ketua"] = "kuasa", "penjara", 2
    W.apply(s, {2: {"sasaran": 6}})
    assert s["pemenang"] == JUJUR and s["sebab"] == "bos_dipenjara"


def test_dw_aksi_bawaan_selesai():
    for n in (5, 8, 10):
        s = main_bawaan(W, dw(n, seed=n))
        assert s["pemenang"] in (JUJUR, SINDIKAT)


# ---------------------------------------------------------------- Blok Wilayah
def test_bw_keping_dan_orientasi():
    assert len(KEPING) == 21 and sum(len(v) for v in KEPING.values()) == 89
    assert len(BENTUK["X5"]) == 1 and len(BENTUK["I5"]) == 2 and len(BENTUK["F5"]) == 8


def test_bw_aturan_sudut_dan_sisi():
    s = B.init(B.clean_settings({}), ["A", "B"], 1)
    assert s["N"] == 14
    with pytest.raises(ActionError):
        B.validate(s, 0, {"keping": "I2", "sel": [[0, 0], [0, 1]]})           # tidak menutupi titik awal
    B.apply(s, {0: B.validate(s, 0, {"keping": "O4", "sel": [[4, 4], [4, 5], [5, 4], [5, 5]]})})
    B.apply(s, {1: B.validate(s, 1, {"keping": "I1", "sel": [[9, 9]]})})
    with pytest.raises(ActionError):
        B.validate(s, 0, {"keping": "I2", "sel": [[6, 4], [6, 5]]})           # bersisian
    with pytest.raises(ActionError):
        B.validate(s, 0, {"keping": "I2", "sel": [[8, 8], [8, 9]]})           # tidak menyentuh sudut
    with pytest.raises(ActionError):
        B.validate(s, 0, {"keping": "I3", "sel": [[6, 6], [7, 7], [8, 8]]})   # bentuk salah
    assert B.validate(s, 0, {"keping": "V3", "sel": [[6, 6], [7, 6], [7, 7]]})


def test_bw_aksi_bawaan_selesai():
    s = main_bawaan(B, B.init(B.clean_settings({}), ["A", "B"], 2))
    assert all(s["berhenti"]) and min(B.scores(s)) > 20


# ---------------------------------------------------------------- Saham Gorengan
from app.games.g_saham import SahamGorengan, harga, nama_petak  # noqa: E402

G2 = SahamGorengan()


def sg(n=3, **cfg):
    return G2.init(G2.clean_settings(cfg), [f"P{i}" for i in range(n)], 7)


def taruh(s, sel, nilai):
    for r, c in sel:
        s["papan"][r][c] = nilai


def test_sg_harga_dan_status():
    assert harga(0, 2) == 200 and harga(1, 5) == 600 and harga(2, 11) == 900 and harga(2, 41) == 1200 and harga(0, 1) == 0
    s = sg()
    assert G2.status(s, 4, 4)["jenis"] == "biasa"
    taruh(s, [(0, 0)], -1)
    assert G2.status(s, 0, 1)["jenis"] == "dirikan"
    taruh(s, [(2, 2), (2, 3)], 0)
    assert G2.status(s, 2, 4) == {"jenis": "besar", "pt": 0}
    taruh(s, [(2, 5), (2, 6), (2, 7)], 3)
    st = G2.status(s, 2, 4)
    assert st["jenis"] == "gabung" and st["calon"] == [3]
    taruh(s, [(5, c) for c in range(11)], 1)
    taruh(s, [(7, c) for c in range(11)], 2)
    assert G2.status(s, 6, 0)["jenis"] == "mati"


def test_sg_dirikan_beli_dan_caplok():
    s = sg()
    p = s["giliran"]
    taruh(s, [(0, 0)], -1)
    s["tangan"][p][0] = [0, 1]
    with pytest.raises(ActionError):
        G2.validate(s, p, {"petak": "2A"})                       # harus memilih perusahaan
    G2.apply(s, {p: G2.validate(s, p, {"petak": "2A", "dirikan": 5})})
    assert s["papan"][0][0] == 5 and s["saham"][p][5] == 1 and s["fase"] == "beli"
    with pytest.raises(ActionError):
        G2.validate(s, p, {"beli": {"5": 4}})
    G2.apply(s, {p: G2.validate(s, p, {"beli": {"5": 3}})})
    assert s["saham"][p][5] == 4 and s["uang"][p] == 6000 - 3 * harga(2, 2) and len(s["tangan"][p]) == 6
    # pencaplokan: Lumpia (2 petak) dicaplok Tahu Bulat (3 petak)
    q = s["giliran"]
    taruh(s, [(0, 3), (0, 4), (0, 5)], 0)
    s["saham"][q][0] = 2
    s["tangan"][q][0] = [0, 2]
    uang_p = s["uang"][p]
    G2.apply(s, {q: G2.validate(s, q, {"petak": "3A"})})
    assert s["fase"] == "jual" and G2.pending(s) == [p]
    assert s["uang"][p] == uang_p + 15 * harga(2, 2)             # satu-satunya pemegang: bonus besar + kecil
    G2.apply(s, {p: G2.validate(s, p, {"jual": 1, "tukar": 2})})
    assert s["uang"][p] == uang_p + 15 * harga(2, 2) + harga(2, 2) and s["saham"][p][0] == 1 and s["saham"][p][5] == 1
    assert all(s["papan"][0][c] == 0 for c in range(6)) and s["fase"] == "beli" and G2.pending(s) == [q]


def test_sg_bonus_seri_dan_kedua():
    s = sg(4)
    taruh(s, [(0, 0), (0, 1), (0, 2)], 1)
    s["saham"] = [[0, 3, 0, 0, 0, 0, 0], [0, 3, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0], [0] * 7]
    awal = list(s["uang"])
    G2._bonus(s, 1, [], "uji")
    h = harga(0, 3)
    assert s["uang"][0] - awal[0] == s["uang"][1] - awal[1] == int(-(-(15 * h) // 2 // 100) * 100) or s["uang"][0] - awal[0] == 2300
    assert s["uang"][2] == awal[2]


def test_sg_akhiri_dan_main_sampai_selesai():
    s = sg()
    taruh(s, [(r, c) for r in range(4) for c in range(11)], 2)
    assert G2.bisa_akhiri(s)
    p = s["giliran"]
    s["saham"][p][2] = 4
    G2.apply(s, {p: G2.validate(s, p, {"akhiri": True})})
    assert G2.over(s) and s["uang"][p] >= 6000 + 15 * harga(1, 44) + 4 * harga(1, 44)
    for n in (2, 6):
        s = main_bawaan(G2, sg(n))
        assert G2.over(s)


# ---------------------------------------------------------------- Pulau Rempah
from app.games.base import rng as _rng  # noqa: E402
from app.games.g_rempah import HEKS_SIMPUL, SIMPUL_SISI, TETANGGA_HEKS, UJUNG, PulauRempah  # noqa: E402

R = PulauRempah()


def pr(n=2, seed=4):
    return R.init(R.clean_settings({}), [f"P{i}" for i in range(n)], seed)


def selesai_setup(s):
    while s["fase"] in ("setup_desa", "setup_jalan"):
        p = s["giliran"]
        R.apply(s, {p: R.validate(s, p, R.default(s, p))})


def lempar_ke(s, total):
    """Atur nomor lemparan berikutnya supaya dadu menghasilkan `total`."""
    k = s["lempar_ke"] + 1
    while True:
        r = _rng(s, "dadu", k)
        if r.randint(1, 6) + r.randint(1, 6) == total:
            s["lempar_ke"] = k - 1
            return
        k += 1


def test_pr_papan_dan_setup_ular():
    s = pr(3)
    merah = [h for h, x in enumerate(s["heks"]) if x["angka"] in (6, 8)]
    assert not any(b in TETANGGA_HEKS[a] for a in merah for b in merah)
    urut = []
    while s["fase"] in ("setup_desa", "setup_jalan"):
        p = s["giliran"]
        if s["fase"] == "setup_desa":
            urut.append(p)
        R.apply(s, {p: R.validate(s, p, R.default(s, p))})
    assert urut == [0, 1, 2, 2, 1, 0] and s["fase"] == "awal" and s["giliran"] == 0
    assert sum(sum(k.values()) for k in s["kartu"]) > 0           # desa kedua memberi bahan
    with pytest.raises(ActionError):
        R.validate(s, 0, "selesai")                               # harus lempar dulu


def test_pr_produksi_perampok_dan_bangun():
    s = pr(2)
    selesai_setup(s)
    p = s["giliran"]
    v = next(i for i, b in enumerate(s["bangunan"]) if b and b["p"] == p)
    h = next(h for h in range(19) if v in HEKS_SIMPUL[h] and s["heks"][h]["bahan"] != "gurun")
    angka, bahan = s["heks"][h]["angka"], s["heks"][h]["bahan"]
    sebelum = s["kartu"][p][bahan]
    lempar_ke(s, angka)
    R.apply(s, {p: "lempar"})
    assert s["kartu"][p][bahan] > sebelum and s["fase"] == "utama"
    s["kartu"][p] = {"kayu": 5, "bata": 5, "rempah": 5, "padi": 5, "bijih": 5}
    with pytest.raises(ActionError):
        R.validate(s, p, {"bangun": "desa", "di": next(i for i, b in enumerate(s["bangunan"]) if b is None and not any(
            s["jalan"][e] == p for e in SIMPUL_SISI[i]))})
    R.apply(s, {p: R.validate(s, p, {"bangun": "kota", "di": v})})
    assert s["bangunan"][v]["t"] == "kota" and s["kartu"][p]["bijih"] == 2
    e = R._sah(s, p)["jalan"][0]
    R.apply(s, {p: R.validate(s, p, {"bangun": "jalan", "di": e})})
    assert s["jalan"][e] == p and s["kartu"][p]["kayu"] == 4
    rasio = R._rasio(s, p, "rempah")
    R.apply(s, {p: R.validate(s, p, {"bank": {"beri": "rempah", "minta": "bata"}})})
    assert s["kartu"][p]["bata"] == 5 and s["kartu"][p]["rempah"] == 5 - rasio
    # angka 7: kartu > 7 dibuang separuh, lalu perampok
    R.apply(s, {p: "selesai"})
    q = s["giliran"]
    s["kartu"][p] = {"kayu": 4, "bata": 4, "rempah": 2, "padi": 0, "bijih": 0}
    lempar_ke(s, 7)
    R.apply(s, {q: "lempar"})
    assert sum(s["kartu"][p].values()) == 5 and s["fase"] == "perampok"
    hx = next(x for x in range(19) if x != s["perampok"] and p in R._korban(s, x, q))
    with pytest.raises(ActionError):
        R.validate(s, q, {"rampok": hx})                           # wajib memilih korban
    R.apply(s, {q: R.validate(s, q, {"rampok": hx, "korban": p})})
    assert sum(s["kartu"][p].values()) == 4 and s["perampok"] == hx and s["fase"] == "utama"


def test_pr_tawaran_dan_kartu():
    s = pr(3)
    selesai_setup(s)
    p = s["giliran"]
    R.apply(s, {p: "lempar"}) if s["fase"] == "awal" else None
    if s["fase"] == "perampok":
        R.apply(s, {p: R.default(s, p)})
    s["kartu"] = [{"kayu": 3, "bata": 0, "rempah": 1, "padi": 1, "bijih": 1}, {"kayu": 0, "bata": 2, "rempah": 0, "padi": 0, "bijih": 0},
                  {"kayu": 0, "bata": 2, "rempah": 0, "padi": 0, "bijih": 0}]
    R.apply(s, {p: R.validate(s, p, {"tawar": {"beri": {"kayu": 2}, "minta": {"bata": 1}}})})
    assert s["fase"] == "tawaran" and R.pending(s) == [q for q in range(3) if q != p]
    R.apply(s, {q: R.validate(s, q, "terima") for q in R.pending(s)})
    assert s["kartu"][p]["kayu"] == 1 and s["kartu"][p]["bata"] == 1 and s["fase"] == "utama"
    R.apply(s, {p: R.validate(s, p, {"bangun": "kartu"})})
    k = s["tangan_kartu"][p][-1]["k"]
    if k != "poin":
        with pytest.raises(ActionError):
            R.validate(s, p, {"kartu": k, "ambil": ["kayu", "bata"], "bahan": "kayu"})   # baru dibeli
    s["tangan_kartu"][p] = [{"k": "monopoli", "baru": False}, {"k": "ksatria", "baru": False}]
    s["kartu"][(p + 1) % 3]["bata"] = 3
    R.apply(s, {p: R.validate(s, p, {"kartu": "monopoli", "bahan": "bata"})})
    assert s["kartu"][(p + 1) % 3]["bata"] == 0 and s["sudah_kartu"]
    with pytest.raises(ActionError):
        R.validate(s, p, {"kartu": "ksatria"})                     # satu kartu per giliran


def test_pr_jalan_terpanjang_dan_main_sampai_selesai():
    s = pr(2)
    selesai_setup(s)
    p = 0
    v0 = next(i for i, b in enumerate(s["bangunan"]) if b and b["p"] == p)
    s["jalan"] = [None if x == p else x for x in s["jalan"]]
    jalur, v, pakai = [], v0, set()
    while len(jalur) < 6:
        e = next(e for e in SIMPUL_SISI[v] if e not in pakai and s["jalan"][e] is None)
        pakai.add(e)
        jalur.append(e)
        a, b = UJUNG[e]
        v = b if a == v else a
    for e in jalur:
        s["jalan"][e] = p
    R._cek_jalan_terpanjang(s, [])
    assert R._panjang(s, p) >= 5 and s["pemegang_jalan"] == p and R.poin(s, p) >= 4
    s2 = main_bawaan(R, pr(3, seed=8))
    assert R.over(s2)


# ---------------------------------------------------------------- Diplomasi Nusantara
from app.games.g_diplomasi import PROV, SISI, TOTAL_PUSAT, DiplomasiNusantara, bisa_gerak  # noqa: E402

DP = DiplomasiNusantara()


def dp(n=3, **cfg):
    return DP.init(DP.clean_settings(cfg), [f"P{i}" for i in range(n)], 2)


def test_dp_peta_sehat():
    assert TOTAL_PUSAT == 23 and len(PROV) == 43
    for (a, b), j in SISI.items():
        assert a in PROV and b in PROV and SISI[(b, a)] == j
        if j == "l":
            assert "laut" in (PROV[a]["jenis"], PROV[b]["jenis"])
        if j in ("k", "s", "d"):
            assert "laut" not in (PROV[a]["jenis"], PROV[b]["jenis"])
    darat = [k for k, v in PROV.items() if v["jenis"] != "laut"]
    air = [k for k, v in PROV.items() if v["jenis"] != "darat"]
    for jenis, daftar in (("A", darat), ("F", air)):
        lihat, tumpuk = {daftar[0]}, [daftar[0]]
        while tumpuk:
            x = tumpuk.pop()
            for y in PROV:
                if y not in lihat and bisa_gerak(jenis, x, y):
                    lihat.add(y)
                    tumpuk.append(y)
        assert lihat == set(daftar), (jenis, set(daftar) - lihat)
    assert not bisa_gerak("A", "SBY", "LJW") and not bisa_gerak("F", "BJR", "PDL") and bisa_gerak("A", "LMP", "BTN")


def atur_unit(s, unit):
    s["unit"] = {k: {"p": p, "t": t} for k, (p, t) in unit.items()}


def test_dp_adjudikasi_dasar():
    s = dp()
    atur_unit(s, {"ACE": (0, "A"), "MIN": (1, "A")})
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MIN": {"o": "gerak", "ke": "MED"}})
    assert r["hasil"] == {"ACE": False, "MIN": False}                       # sama kuat: terpental
    atur_unit(s, {"ACE": (0, "A"), "MIN": (0, "A"), "MED": (1, "A")})
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MIN": {"o": "dukung", "a": "ACE", "ke": "MED"}})
    assert r["hasil"]["ACE"] and r["terusir"] == ["MED"]
    atur_unit(s, {"ACE": (0, "A"), "MIN": (0, "A"), "MED": (1, "A"), "JAM": (1, "A")})
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MIN": {"o": "dukung", "a": "ACE", "ke": "MED"},
                          "JAM": {"o": "gerak", "ke": "MIN"}})
    assert r["putus"] == ["MIN"] and not r["hasil"]["ACE"] and r["terusir"] == []   # dukungan putus
    atur_unit(s, {"ACE": (0, "A"), "MED": (0, "A"), "MIN": (0, "A")})
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MED": {"o": "gerak", "ke": "MIN"}, "MIN": {"o": "gerak", "ke": "ACE"}})
    assert all(r["hasil"].values())                                          # berputar: semua berhasil
    atur_unit(s, {"ACE": (0, "A"), "MED": (1, "A"), "MIN": (0, "A")})
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MED": {"o": "gerak", "ke": "ACE"}})
    assert r["hasil"] == {"ACE": False, "MED": False}                       # saling serang sama kuat
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MED": {"o": "gerak", "ke": "ACE"},
                          "MIN": {"o": "dukung", "a": "ACE", "ke": "MED"}})
    assert r["hasil"]["ACE"] and r["terusir"] == ["MED"]
    atur_unit(s, {"ACE": (0, "A"), "MED": (0, "A"), "MIN": (0, "A")})
    r = DP.selesaikan(s, {"ACE": {"o": "gerak", "ke": "MED"}, "MIN": {"o": "dukung", "a": "ACE", "ke": "MED"}})
    assert not r["hasil"]["ACE"] and r["terusir"] == []                      # tidak bisa mengusir unit sendiri


def test_dp_validasi_musim_dan_pusat():
    s = dp(2)
    p = s["kerajaan"].index("Majapahit") if "Majapahit" in s["kerajaan"] else 0
    unit = DP._unit_milik(s, p)
    with pytest.raises(ActionError):
        DP.validate(s, p, {"perintah": [{"u": unit[0], "o": "gerak", "ke": "PAP"}]})
    lain = 1 - p
    with pytest.raises(ActionError):
        DP.validate(s, p, {"perintah": [{"u": DP._unit_milik(s, lain)[0], "o": "tahan"}]})
    s["unit"] = {"BLB": {"p": p, "t": "A"}, "GOW": {"p": lain, "t": "F"}}
    s["musim"] = 1
    DP.apply(s, {p: DP.validate(s, p, {"perintah": [{"u": "BLB", "o": "gerak", "ke": "BAL"}]}), lain: {"perintah": {}}})
    assert s["milik"]["BAL"] == p and s["tahun"] == 2 or s["fase"] == "bangun"
    if s["fase"] == "bangun":
        assert set(s["sesuai"]) <= {0, 1}
        acts = {q: DP.default(s, q) for q in DP.pending(s)}
        DP.apply(s, acts)
    assert s["fase"] == "perintah" and s["musim"] == 0


def test_dp_aksi_bawaan_selesai_di_batas_tahun():
    s = main_bawaan(DP, dp(4, tahun=3))
    assert DP.over(s) and s["tahun"] >= 3 and s["pemenang"]

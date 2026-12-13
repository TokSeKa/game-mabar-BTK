"""Tes Rasa Waktu: tebak durasi buta, 4 format, 4 asal target."""
import json

import pytest

from app.games.base import ActionError
from app.games.g_rasawaktu import BONUS_JITU, BONUS_PEMBERI, POIN_PERINGKAT, RasaWaktu
from app.games.registry import GAMES

G = RasaWaktu()


def baru(n=3, **cfg):
    return G.init(G.clean_settings(cfg), [f"P{i}" for i in range(n)], 11)


def aksi(s, p, a):
    return G.apply(s, {p: G.validate(s, p, a)})


def main_bawaan(s, batas=3000):
    """Semua peserta memakai aksi bawaan (menyerah) sampai game selesai."""
    k = 0
    while not G.over(s) and k < batas:
        pend = G.pending(s)
        assert pend
        p = pend[0]
        json.dumps(G.observe(s, p))
        json.dumps(G.full_view(s))
        G.apply(s, {p: G.default(s, p)})
        k += 1
    assert G.over(s), "game tidak selesai dengan aksi bawaan"
    return k


def test_meta_khusus_manusia_mandiri_dan_timer_disembunyikan():
    m = GAMES["rasawaktu"].meta()
    assert m["sembunyi_timer"] is True and m["bot"] is False and m["mandiri"] is True
    # Sehati (game rasa, tanpa jam) dan Balok Runtuh (waktu room hanya pengaman) juga menyembunyikan waktu; game lain tidak
    assert all(g.meta()["sembunyi_timer"] is False for gid, g in GAMES.items() if gid not in ("rasawaktu", "sehati", "balok"))


def test_semua_lawan_semua_peringkat_jitu_dan_hangus():
    s = baru(4, detik=5)
    assert s["target"] == 5000 and G.pending(s) == [0, 1, 2, 3]
    aksi(s, 0, {"mulai": True})
    assert s["status"][0] == "jalan"
    aksi(s, 0, {"stop": 5050})       # jitu (<100 ms)
    aksi(s, 1, {"stop": 4700})
    aksi(s, 2, {"stop": 5400})
    ev = aksi(s, 3, {"stop": None})  # menyerah
    assert any(e["jenis"] == "rw_ronde" for e in ev)
    baris = s["hasil_ronde"]["baris"]
    assert [b["nama"] for b in baris] == ["P0", "P1", "P2", "P3"]
    assert baris[0]["poin"] == POIN_PERINGKAT[0] + BONUS_JITU and baris[0]["jitu"]
    assert baris[1]["poin"] == POIN_PERINGKAT[1] and baris[2]["poin"] == POIN_PERINGKAT[2]
    assert baris[3]["gagal"] and baris[3]["poin"] == 0
    assert s["laga"]["ronde"] == 2 and all(x == "belum" for x in s["status"])


def test_tidak_boleh_lewat():
    s = baru(2, detik=5, tidak_lewat=True)
    aksi(s, 0, {"stop": 5010})       # lewat sedikit → hangus
    aksi(s, 1, {"stop": 4000})
    b = {x["nama"]: x for x in s["hasil_ronde"]["baris"]}
    assert b["P0"]["lewat"] and b["P0"]["poin"] == 0
    assert b["P1"]["poin"] == POIN_PERINGKAT[0]
    assert s["hasil_ronde"]["baris"][0]["nama"] == "P1"


def test_validasi_menolak_aksi_rusak_dan_salah_fase():
    s = baru(2)
    for a in [None, [], "x", {"stop": "5"}, {"stop": float("nan")}, {"stop": True}, {"rekam": 5000}, {"target": 5},
              {"mulai": False}, {"apa": 1}]:
        with pytest.raises(ActionError):
            G.validate(s, 0, a)
    assert G.validate(s, 0, {"stop": 1e12}) == {"stop": 120000}
    aksi(s, 0, {"stop": 3000})
    with pytest.raises(ActionError):
        G.validate(s, 0, {"stop": 3000})   # sudah selesai ronde ini


def test_target_ditentukan_pemain_bergiliran():
    s = baru(3, target_mode="pemain", min_detik=2, maks_detik=10)
    assert s["fase"] == "atur" and G.pending(s) == [s["penentu"]]
    pen = s["penentu"]
    lain = (pen + 1) % 3
    assert G.observe(s, lain)["tugas"] == "tunggu_penentu"
    with pytest.raises(ActionError):
        G.validate(s, lain, {"target": 5})
    with pytest.raises(ActionError):
        G.validate(s, pen, {"target": 11})
    ev = aksi(s, pen, {"target": 7.46})
    assert s["target"] == 7500 and s["fase"] == "main" and ev[0]["jenis"] == "rw_target"
    for p in range(3):
        aksi(s, p, {"stop": 7000})
    assert s["fase"] == "atur" and s["penentu"] != pen       # ronde 2: penentu berikutnya
    G.apply(s, {s["penentu"]: G.default(s, s["penentu"])})     # waktu habis: target diacak dari seed
    assert 2000 <= s["target"] <= 10000 and s["target"] % 100 == 0


def test_tiru_rekam_lalu_tiru_rekaman_orang_lain_dengan_bonus_pemberi():
    s = baru(3, target_mode="tiru", min_detik=2, maks_detik=12)
    assert s["fase"] == "atur" and G.observe(s, 0)["tugas"] == "rekam"
    with pytest.raises(ActionError):
        G.validate(s, 0, {"rekam": 1500})                     # terlalu pendek
    with pytest.raises(ActionError):
        G.validate(s, 0, {"stop": 3000})                      # belum saatnya menebak
    aksi(s, 0, {"rekam": 4000})
    aksi(s, 1, {"rekam": 6000})
    assert "ref_ms" not in G.observe(s, 0) and "rekaman" not in G.public(s)
    aksi(s, 2, {"rekam": 8000})
    assert s["fase"] == "main"
    dari = {p: s["tiru_dari"][p] for p in range(3)}
    assert all(dari[p] != p for p in range(3)) and sorted(dari.values()) == [0, 1, 2]
    for p in range(3):
        ob = G.observe(s, p)
        assert ob["tugas"] == "tiru" and ob["ref_ms"] == s["ref"][dari[p]]
    # P0 meniru tepat, P1 meleset 50% (pemberi rekaman P1 dapat bonus), P2 meleset 10%
    aksi(s, 0, {"stop": s["ref"][dari[0]]})
    aksi(s, 1, {"stop": int(s["ref"][dari[1]] * 1.5)})
    aksi(s, 2, {"stop": int(s["ref"][dari[2]] * 0.9)})
    b = {x["nama"]: x for x in s["hasil_ronde"]["baris"]}
    assert b["P0"]["jitu"] and b["P0"]["persen"] == 0
    assert b[f"P{dari[1]}"]["bonus_pemberi"] == BONUS_PEMBERI
    assert s["hasil_ronde"]["baris"][0]["nama"] == "P0"


def test_tiru_duel_saling_meniru():
    s = baru(2, format="duel", target_mode="tiru", bo="1", babak=1)
    aksi(s, 0, {"rekam": 5000})
    aksi(s, 1, {"rekam": 9000})
    assert s["tiru_dari"][0] == 1 and s["tiru_dari"][1] == 0
    assert G.observe(s, 0)["ref_ms"] == 9000 and G.observe(s, 1)["ref_ms"] == 5000
    aksi(s, 0, {"stop": 9900})       # 10%
    ev = aksi(s, 1, {"stop": 5100})  # 2% → menang
    assert any(e["jenis"] == "rw_laga" and e["pemenang"] == "P1" for e in ev)
    assert G.over(s) and G.result(s)["pemenang"] == 1


def test_duel_best_of_3_ronde_seri_tidak_dihitung():
    s = baru(2, format="duel", bo="3", babak=1, detik=5)
    assert s["laga"]["peserta"] == [0, 1] or sorted(s["laga"]["peserta"]) == [0, 1]
    a, b = s["laga"]["peserta"]
    aksi(s, a, {"stop": 5000}); aksi(s, b, {"stop": 5000})     # seri
    assert s["laga"]["menang"] == [0, 0] and s["laga"]["ronde"] == 2
    aksi(s, a, {"stop": 5100}); aksi(s, b, {"stop": 5500})
    aksi(s, a, {"stop": 4000}); aksi(s, b, {"stop": 4900})
    assert s["laga"]["menang"] == [1, 1]
    aksi(s, a, {"stop": 5020}); ev = aksi(s, b, {"stop": 6000})
    assert any(e["jenis"] == "rw_laga" and e["skor"] == [2, 1] for e in ev)
    assert G.over(s) and G.scores(s)[a] == 1


def test_duel_swiss_penonton_bye_dan_tanpa_tanding_ulang():
    s = baru(5, format="duel", bo="1", babak=3)
    peserta = s["laga"]["peserta"]
    nonton = [p for p in range(5) if p not in peserta]
    assert len(nonton) == 3 and all(G.observe(s, p)["tugas"] == "nonton" for p in nonton)
    assert len(s["sudah_bye"]) == 1 and s["riwayat"][0]["bye"]
    assert G.pending(s) == sorted(peserta) or set(G.pending(s)) == set(peserta)
    pasangan = []
    while not G.over(s):
        a, b = s["laga"]["peserta"]
        pasangan.append(frozenset((a, b)))
        aksi(s, a, {"stop": 5000})
        aksi(s, b, {"stop": 6000 + a})
    assert len(set(s["sudah_bye"])) == 3                  # tiap babak bye untuk pemain berbeda
    assert len(pasangan) == 6 and len(set(pasangan)) == 6  # 3 babak × 2 duel, tidak ada tanding ulang
    assert sum(s["duel_menang"]) == 6 + 3                 # 6 duel + 3 bye


def test_turnamen_bagan_bye_dan_juara():
    s = baru(5, format="turnamen", bo="1")
    r0 = s["bracket"][0]
    assert len(r0) == 4 and sum(1 for m in r0 if m["b"] is None) == 3
    main = 0
    while not G.over(s):
        a, b = s["laga"]["peserta"]
        aksi(s, a, {"stop": 5000 + 10 * a})
        aksi(s, b, {"stop": 5000 + 10 * b})
        main += 1
    assert main == 4                                       # 5 pemain → 4 pertandingan
    assert len(s["bracket"]) == 3 and s["juara"] == 0      # selisih terkecil selalu P0
    assert G.result(s)["pemenang"] == 0
    v = G.public(s)
    assert v["juara"] == "P0" and v["bracket"][-1][0]["pemenang"] == "P0"


def test_tim_rata_rata_anggota():
    s = baru(4, format="tim", tim_jumlah=2, ronde=1, detik=4)
    assert s["tim"] == [0, 1, 0, 1]
    aksi(s, 0, {"stop": 4000}); aksi(s, 2, {"stop": 4400})    # tim Merah rata 5%
    aksi(s, 1, {"stop": 4100}); aksi(s, 3, {"stop": 3000})    # tim Biru rata 13,75%
    info = s["hasil_ronde"]["info"]
    assert info["pemenang"] == "Merah" and info["poin_tim"] == [1, 0]
    assert G.over(s) and G.scores(s) == [1.0, 0.0, 1.0, 0.0]
    assert G.public(s)["pemenang"] == ["P0", "P2"]


@pytest.mark.parametrize("fmt", ["semua", "duel", "tim", "turnamen"])
@pytest.mark.parametrize("tm", ["tetap", "acak", "pemain", "tiru"])
def test_aksi_bawaan_selalu_selesai(fmt, tm):
    for n in (1, 2, 3, 6):
        main_bawaan(baru(n, format=fmt, target_mode=tm))


def test_kunci_giliran_tidak_berubah_saat_mulai():
    s = baru(2)
    k = G.observe(s, 0)["kunci_giliran"]
    aksi(s, 0, {"mulai": True})
    assert G.observe(s, 0)["kunci_giliran"] == k
    aksi(s, 0, {"stop": 4000})
    assert G.observe(s, 0)["kunci_giliran"] != k and G.observe(s, 0)["tugas"] == "tunggu"


def test_hasil_ronde_berjalan_rahasia_sampai_ronde_selesai():
    s = baru(2)
    aksi(s, 0, {"stop": 4321})
    assert "hasil_berjalan" not in G.public(s) and "4321" not in json.dumps(G.observe(s, 1))
    assert G.full_view(s)["hasil_berjalan"] == {"P0": 4321}

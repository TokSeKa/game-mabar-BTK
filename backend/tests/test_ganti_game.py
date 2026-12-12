"""Tes fitur Ganti Game di Room: host mengganti game di room yang sama, pemain mengusulkan game, klasemen sesi lintas game."""

import pytest
from fastapi.testclient import TestClient

from app.config import Config
from app.games.registry import GAMES
from app.games.rooms import GameRoom, RoomError
from app.main import create_app
from app.trading.accounts import AccountDB
from app.trading.api import create_trading
from app.trading.store import CandleStore

from .test_hub import until

BOT10 = "def aksi():\n    return 10\n"


async def _kirim(msg):      # pengganti websocket untuk tes langsung ke GameRoom
    return None


def _room(game="duapertiga", n=3, bots=0):
    room = GameRoom("ABCDE", GAMES[game], {"ronde": 5}, 33, 0.4, jeda_hasil=12)
    ms = [room.join(f"P{i}", None, _kirim, False) for i in range(n)]
    for k in range(bots):
        room.add_bot(ms[0], f"Bot{k}", BOT10, "Kode sendiri")
    return room, ms


def test_ganti_di_lobby_memakai_aturan_dan_waktu_bawaan():
    room, ms = _room()
    room.penonton_semua = True
    info = room.ganti_game(ms[0], "blotto")
    g = GAMES["blotto"]
    assert room.game is g and info["game"] == "blotto" and info["lama"] == GAMES["duapertiga"].nama
    assert room.settings == g.clean_settings({})
    assert room.waktu == g.timer and room.jeda_hasil == g.jeda_hasil
    assert room.jeda == 0.4 and room.penonton_semua          # pengaturan room tetap
    assert room.code == "ABCDE" and len(room.members) == 3 and [s.name for s in room.seats] == ["P0", "P1", "P2"]
    lob = room.lobby()
    assert lob["game"] == "blotto" and lob["max"] == g.max_pemain and lob["usulan"] == []


def test_ganti_ditolak_saat_main_non_host_dan_game_tidak_dikenal():
    room, ms = _room()
    with pytest.raises(RoomError, match="host"):
        room.ganti_game(ms[1], "blotto")
    with pytest.raises(RoomError, match="tidak dikenal"):
        room.ganti_game(ms[0], "tidakada")
    with pytest.raises(RoomError, match="sudah memakai"):
        room.ganti_game(ms[0], "duapertiga")
    room.status = "main"
    with pytest.raises(RoomError, match="berjalan"):
        room.ganti_game(ms[0], "blotto")


def test_ganti_setelah_selesai_membersihkan_match_lama_tapi_sesi_bertahan():
    room, ms = _room()
    room.status, room.final, room.frames, room.langkah = "lobby", {"type": "selesai"}, [{"x": 1}], [{"0": 1}]
    room.match_no = 3
    room.sesi = {"P0": {"nama": "P0", "main": 3, "juara": 2, "poin": 5}}
    room.drafts, room.deadlines, room.vers, room.kemudi = {0: 1}, {0: 9.0}, {0: 2}, {0: [1]}
    room.ganti_game(ms[0], "suit")
    assert room.status == "lobby" and room.final is None and room.state is None
    assert room.frames == [] and room.langkah == [] and room.drafts == {} and room.deadlines == {}
    assert room.vers == {} and room.kemudi == {} and room.step == 0
    assert room.sesi["P0"]["poin"] == 5 and room.match_no == 3


def test_bot_dihapus_dan_kursi_sendiri_yang_jadi_bot_kembali_manusia():
    room, ms = _room(bots=2)
    seat1 = room.seats[1]
    room.set_bot_code(ms[1], seat1.id, BOT10, "Botku")
    info = room.ganti_game(ms[0], "blotto")
    assert sorted(info["bot_dihapus"]) == ["Bot0", "Bot1"] and info["jadi_manusia"] == ["P1"]
    assert [s.kind for s in room.seats] == ["manusia"] * 3
    assert room.seats[1].code is None and room.seats[1].label == "Manusia"
    assert room.seat_of(ms[1].id) == 1


def test_kursi_berlebih_yang_terakhir_duduk_jadi_penonton():
    room, ms = _room(n=4)
    info = room.ganti_game(ms[0], "kapal")         # Kapal: maksimal 2 pemain
    assert [s.name for s in room.seats] == ["P0", "P1"]
    assert info["dilepas"] == ["P3", "P2"]
    assert ms[2].spectator and ms[3].spectator
    lob = room.lobby()
    assert set(lob["penonton"]) == {"P2", "P3"}


def test_usul_batal_dan_usul_ganti():
    room, ms = _room()
    with pytest.raises(RoomError, match="Host langsung"):
        room.usul_game(ms[0], "blotto")
    with pytest.raises(RoomError, match="sedang dipakai"):
        room.usul_game(ms[1], "duapertiga")
    with pytest.raises(RoomError, match="tidak dikenal"):
        room.usul_game(ms[1], "x")
    room.usul_game(ms[1], "blotto")
    room.usul_game(ms[2], "suit")
    room.usul_game(ms[1], "poker")                  # usul baru menggantikan yang lama
    assert room.lobby()["usulan"] == [{"id": ms[1].id, "nama": "P1", "game": "poker"},
                                      {"id": ms[2].id, "nama": "P2", "game": "suit"}]
    room.batal_usul(ms[2])
    assert [u["game"] for u in room.lobby()["usulan"]] == ["poker"]
    room.ganti_game(ms[0], "poker")
    assert room.usulan == {} and room.lobby()["usulan"] == []


@pytest.fixture()
def client(tmp_path):
    svc = create_trading(CandleStore(tmp_path / "pasar"), AccountDB(tmp_path / "akun.db"))
    app = create_app(Config(match_workers=0), trading=svc)
    with TestClient(app) as c:
        yield c


def test_usulan_hilang_saat_anggota_keluar_dan_lewat_websocket(client):
    with client.websocket_connect("/ws/main") as a, client.websocket_connect("/ws/main") as b:
        a.send_json({"type": "buat", "game": "duapertiga", "nama": "Ani", "settings": {"ronde": 1}, "jeda_hasil": 0})
        m = until(a, "masuk")
        b.send_json({"type": "gabung", "kode": m["kode"], "nama": "Budi"})
        until(b, "masuk")
        b.send_json({"type": "usul_game", "game": "suit"})
        r = until(a, "room", pred=lambda x: x["usulan"])
        assert r["usulan"][0]["nama"] == "Budi" and r["usulan"][0]["game"] == "suit"
        b.send_json({"type": "ganti_game", "game": "suit"})
        assert "host" in until(b, "error")["message"]
        b.send_json({"type": "keluar"})
        until(b, "keluar_ok")
        r = until(a, "room", pred=lambda x: len(x["anggota"]) == 1)
        assert r["usulan"] == []


def test_main_game_a_lalu_b_klasemen_sesi_menjumlahkan(client):
    with client.websocket_connect("/ws/main") as a:
        a.send_json({"type": "buat", "game": "duapertiga", "nama": "Ani", "settings": {"ronde": 1, "mode_faktor": "tetap"},
                     "waktu": 20, "jeda": 0, "jeda_hasil": 0})
        until(a, "masuk")
        a.send_json({"type": "tambah_bot", "nama": "B1", "kode": BOT10})
        until(a, "room", pred=lambda r: len(r["kursi"]) == 2)
        a.send_json({"type": "mulai"})
        u = until(a, "update", pred=lambda x: x["my_turn"], limit=80)
        a.send_json({"type": "aksi", "aksi": 7, "step": u["step"]})
        until(a, "selesai", limit=200)
        until(a, "room", pred=lambda r: r["status"] == "lobby" and r["match_no"] == 1)
        a.send_json({"type": "ganti_game", "game": "blotto"})
        info = until(a, "ganti_game")
        assert info["game"] == "blotto" and info["bot_dihapus"] == ["B1"]
        r = until(a, "room", pred=lambda x: x["game"] == "blotto")
        assert len(r["kursi"]) == 1 and r["match_no"] == 1 and r["sesi"][0]["main"] == 1
        a.send_json({"type": "atur", "settings": {"ronde": 1}, "jeda_hasil": 0})
        until(a, "room", pred=lambda x: x["settings"].get("ronde") == 1)
        a.send_json({"type": "tambah_bot", "nama": "B2", "kode": "def aksi():\n    return bagi_rata()\n"})
        until(a, "room", pred=lambda x: len(x["kursi"]) == 2)
        a.send_json({"type": "mulai"})
        u = until(a, "update", pred=lambda x: x["my_turn"], limit=80)
        a.send_json({"type": "aksi", "aksi": [100, 0, 0, 0, 0], "step": u["step"]})
        until(a, "selesai", limit=200)
        r = until(a, "room", pred=lambda x: x["status"] == "lobby" and x["match_no"] == 2)
        sesi = {e["nama"]: e for e in r["sesi"]}
        assert sesi["Ani"]["main"] == 2 and sesi["B1"]["main"] == 1 and sesi["B2"]["main"] == 1
        assert sum(e["juara"] for e in sesi.values()) == 2

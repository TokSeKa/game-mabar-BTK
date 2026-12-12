"""Daftar semua game Arena Mabar (urutan = urutan tampil di hub)."""

from __future__ import annotations

from .base import Game
from .g_angka import DuaPertiga, KasDesa, PasarMalamSepi
from .g_blok import BlokWilayah
from .g_blotto import RebutanLahan
from .g_coret import CoretBerantai
from .g_dadu import DaduBohong
from .g_dewan import DewanRahasia
from .g_diplomasi import DiplomasiNusantara
from .g_domino import DominoMabar
from .g_evolusi import EvolusiHex
from .g_hitunguang import HitungUang
from .g_kapal import TenggelamkanKapal
from .g_kartu import KartuNusantara
from .g_kudeta import Kudeta
from .g_labirin import Labirin
from .g_ludo import Ludo
from .g_lauk import RebutanLauk
from .g_lelang import LelangRahasia
from .g_monopoli import JuraganNusantara
from .g_nekat7 import Nekat7
from .g_pagar import AduPagar
from .g_poker import Poker
from .g_rasawaktu import RasaWaktu
from .g_rempah import PulauRempah
from .g_robot import RobotGrid
from .g_robottarung import RobotTarung
from .g_saham import SahamGorengan
from .g_sandi import SandiKata
from .g_satu import Satu
from .g_suit import SuitLive
from .g_susun import Susun
from .g_tebakcoretan import TebakCoretan
from .g_tebakgambar import TebakGambar
from .g_tembak import TembakJitu
from .g_tirai import Tirai
from .g_tycoon import PasarMalamTycoon
from .g_ular import UlarMabar
from .g_undercover import Undercover
from .g_wordle import WordleMabar

GAMES: dict[str, Game] = {g.id: g for g in [
    SuitLive(), Poker(), TenggelamkanKapal(), RobotGrid(), KartuNusantara(), PasarMalamTycoon(), LelangRahasia(),
    RebutanLahan(), KasDesa(), DuaPertiga(), PasarMalamSepi(), WordleMabar(), Labirin(), Satu(), EvolusiHex(), JuraganNusantara(),
    DominoMabar(), UlarMabar(), TembakJitu(), HitungUang(), TebakGambar(), RobotTarung(), Susun(),
    Undercover(), Tirai(), DaduBohong(), Kudeta(),
    SandiKata(), RebutanLauk(), AduPagar(), DewanRahasia(), BlokWilayah(),
    SahamGorengan(), PulauRempah(), DiplomasiNusantara(), RasaWaktu(), Nekat7(), Ludo(), CoretBerantai(), TebakCoretan(),
]}

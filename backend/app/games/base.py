"""Kontrak umum setiap game di Arena Mabar.

Setiap game adalah kelas turunan ``Game``. State game berupa dict biasa (bisa jadi JSON),
semua keacakan game memakai ``rng(state, ...)`` yang diturunkan dari seed, jadi satu match
selalu bisa diulang persis. Bot pemain TIDAK punya akses ke keacakan apa pun.

Alur satu langkah:
    pending(state)  -> kursi yang harus bertindak sekarang
    observe(state, p) -> apa yang dilihat kursi p (rahasia lawan disembunyikan)
    validate(state, p, aksi) -> aksi yang sudah dirapikan, atau ActionError
    apply(state, {p: aksi}) -> daftar event publik
"""

from __future__ import annotations

import copy
import hashlib
import math
import random
from dataclasses import dataclass, field
from typing import Any, Callable


class ActionError(ValueError):
    """Aksi tidak valid. Pesannya ditampilkan ke pemain/bot (turunan ValueError supaya error di fungsi bantu
    bot juga diterjemahkan jadi pesan yang jelas oleh interpreter)."""


GRUP = {
    "dasar": "Dasar",
    "informasi": "Informasi (kabut)",
    "aturan": "Aturan",
    "kejutan": "Kejutan",
}


@dataclass
class Setting:
    id: str
    label: str
    jenis: str                 # int | float | bool | pilihan | teks (isian bebas, butuh cleaner) | kartu
    default: Any
    min: float | None = None
    max: float | None = None
    pilihan: list[list[str]] | None = None   # [[nilai, label], ...]
    ket: str = ""
    grup: str = "dasar"        # dasar | informasi | aturan | kejutan (lihat GRUP)
    jika: dict[str, Any] | None = None       # tampil hanya kalau setting lain bernilai ini: nilai, list nilai,
                                             # {"min": angka} (minimal sekian) atau {"bukan": nilai}
    cleaner: Callable[[Any], Any] | None = field(default=None, repr=False)   # jenis khusus (misalnya "kartu")
    foto: bool = False         # isian "teks" yang boleh ditambah foto unggahan host (baris "foto:kode Nama")

    def clean(self, v: Any) -> Any:
        if self.cleaner is not None:
            try:
                return self.cleaner(v)
            except (TypeError, ValueError, KeyError, AttributeError):
                return copy.deepcopy(self.default)
        try:
            if self.jenis == "bool":
                return bool(v) if not isinstance(v, str) else v.lower() in ("1", "true", "ya", "on")
            if self.jenis == "pilihan":
                ok = [p[0] for p in (self.pilihan or [])]
                return v if v in ok else self.default
            x = float(v)
            if not math.isfinite(x):  # NaN / tak hingga
                return self.default
            if self.min is not None:
                x = max(self.min, x)
            if self.max is not None:
                x = min(self.max, x)
            return int(round(x)) if self.jenis == "int" else x
        except (TypeError, ValueError):
            return self.default

    def meta(self) -> dict[str, Any]:
        return {"id": self.id, "label": self.label, "jenis": self.jenis, "default": self.default,
                "min": self.min, "max": self.max, "pilihan": self.pilihan, "ket": self.ket, "grup": self.grup,
                "jika": self.jika, "foto": self.foto}


def rng(state: dict[str, Any], *keys: Any) -> random.Random:
    """RNG game yang deterministik: sama untuk seed & kunci yang sama."""
    raw = "|".join([str(state["seed"]), *map(str, keys)])
    return random.Random(int(hashlib.sha256(raw.encode()).hexdigest()[:16], 16))


def rank_by(scores: list[float], tiebreak: list[float] | None = None) -> list[int]:
    """Urutan kursi dari skor tertinggi. Seri dipecah ``tiebreak`` lalu urutan kursi."""
    tb = tiebreak or [0] * len(scores)
    return sorted(range(len(scores)), key=lambda i: (-scores[i], -tb[i], i))


class Game:
    """Kelas dasar. Game turunan cukup mengisi atribut kelas dan method di bawah."""

    id: str = ""
    nama: str = ""
    ringkas: str = ""
    kategori: str = "simultan"       # simultan | giliran | tick | mandiri
    min_pemain: int = 2
    max_pemain: int = 8
    fungsi_bot: str = "aksi"
    hint_aksi: str = "aksi yang valid"
    timer: int = 20                  # detik per keputusan pemain manusia
    mandiri: bool = False            # True: tiap pemain jalan sendiri-sendiri (tidak menunggu pemain lain)
    koop: bool = False               # True: game kerja sama (semua kursi menang/kalah bersama, tidak masuk liga)
    settings: list[Setting] = []
    templates: list[dict[str, str]] = []
    lib_docs: list[dict[str, str]] = []
    aturan: str = ""                 # markdown: cara main
    format_aksi: str = ""            # markdown: bentuk aksi
    format_info: str = ""            # markdown: isi info()
    label_skor: str = "Poin"
    max_frames: int = 1500           # batas frame replay yang disimpan
    jeda_pada: tuple[str, ...] = ()  # jenis event yang menandai akhir ronde (dipakai untuk jeda lihat hasil)
    jeda_hasil: float = 0.0          # detik bawaan jeda lihat hasil setelah event di atas (kalau ada manusia)
    presets: list[dict[str, Any]] = []   # [{"id", "nama", "ket", "nilai": {setting: nilai}}] di luar "Standar"
    bot: bool = True                 # False: hanya pemain manusia (misalnya game ketangkasan yang dihitung di browser)
    bot_langkah: int = 20_000        # batas langkah kode bot per aksi (game real-time memakai batas lebih kecil)
    sembunyi_timer: bool = False     # True: bar sisa waktu room tidak ditampilkan (game tebak waktu, jangan jadi jam)

    # ------------------------------------------------------------ wajib diisi game
    def init(self, cfg: dict[str, Any], names: list[str], seed: int) -> dict[str, Any]:
        raise NotImplementedError

    def pending(self, s: dict[str, Any]) -> list[int]:
        raise NotImplementedError

    def public(self, s: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    def validate(self, s: dict[str, Any], p: int, a: Any) -> Any:
        raise NotImplementedError

    def default(self, s: dict[str, Any], p: int) -> Any:
        raise NotImplementedError

    def apply(self, s: dict[str, Any], actions: dict[int, Any]) -> list[dict[str, Any]]:
        raise NotImplementedError

    def over(self, s: dict[str, Any]) -> bool:
        raise NotImplementedError

    def scores(self, s: dict[str, Any]) -> list[float]:
        raise NotImplementedError

    # ------------------------------------------------------------ boleh di-override
    def full_view(self, s: dict[str, Any]) -> dict[str, Any]:
        """Tampilan lengkap TANPA kabut (semua rahasia terbuka). Dipakai untuk replay setelah match selesai dan untuk
        penonton kalau host mengizinkan. Game dengan opsi kabut meng-override ini; ``public()`` tetap tampilan berkabut."""
        return self.public(s)

    def event_for(self, s: dict[str, Any], e: dict[str, Any], viewer: Any) -> dict[str, Any] | None:
        """Event langsung (live) menurut penonton ``viewer``: nomor kursi, None (penonton berkabut), atau "semua".
        Game berkabut menyembunyikan rahasia di sini; None = event tidak dikirim ke penonton itu."""
        return e

    def frame_view(self, s: dict[str, Any]) -> dict[str, Any]:
        """Tampilan untuk satu frame replay (lengkap, rahasia terbuka). Disalin penuh: tampilan sering memuat list state
        yang terus bertambah (misalnya ``riwayat``), dan tanpa salinan semua frame replay ikut berisi riwayat akhir."""
        return copy.deepcopy(self.full_view(s))

    def observe(self, s: dict[str, Any], p: int) -> dict[str, Any]:
        return {**self.public(s), "saya": p, "nama_saya": s["names"][p]}

    def tiebreak(self, s: dict[str, Any]) -> list[float] | None:
        return None

    def is_mandiri(self, cfg: dict[str, Any]) -> bool:
        """Mode mandiri untuk pengaturan ini (game boleh punya mode bergiliran DAN mode balapan sendiri-sendiri)."""
        return self.mandiri

    def detak(self, cfg: dict[str, Any]) -> float:
        """> 0: game real-time berdetak (detik per langkah). Server melangkah sendiri tiap detak tanpa menunggu pemain;
        pemain manusia mengirim perintah kapan saja (perintah terakhir dipakai di detak berikutnya)."""
        return 0.0

    def jeda_bot(self, cfg: dict[str, Any]) -> float:
        """Jeda minimal (detik) antar aksi bot di mode mandiri, misalnya supaya bot tidak menyapu balapan melawan manusia."""
        return 0.0

    def cooldown(self, s: dict[str, Any], p: int, events: list[dict[str, Any]]) -> float:
        """Mode mandiri: berapa detik kursi ``p`` harus menunggu sebelum boleh beraksi lagi setelah aksi yang menghasilkan
        ``events`` (misalnya hukuman tebakan salah di balapan). Hanya mengatur kapan aksi diterima, jadi game tetap
        deterministik: match bisa dibuat ulang dari seed + aksi tanpa tahu waktunya."""
        return 0.0

    def batas_waktu(self, s: dict[str, Any], p: int) -> float | None:
        """Jam catur: detik maksimal giliran kursi ``p`` saat ini (menggantikan timer room). None = timer room biasa."""
        return None

    def pakai_waktu(self, s: dict[str, Any], dipakai: dict[int, float]) -> None:
        """Jam catur: catat detik berpikir kursi yang baru beraksi. Dipanggil room tepat sebelum ``apply`` dan ikut
        dicatat di log langkah (kunci ``_jam``), jadi replay yang dibuat ulang dari seed + aksi tetap sama."""

    def is_koop(self, cfg: dict[str, Any]) -> bool:
        """Apakah match dengan pengaturan ini kerja sama (bawaan: atribut ``koop``; game bermode campuran boleh override)."""
        return self.koop

    def cek_pemain(self, cfg: dict[str, Any], n: int) -> str | None:
        """Batas pemain yang bergantung pada pengaturan (misalnya mode tertentu maksimal 4). None = boleh mulai."""
        return None

    def menang_tim(self, s: dict[str, Any]) -> bool:
        """Game kerja sama: True kalau tim menang."""
        return False

    def skor_tim(self, s: dict[str, Any]) -> float:
        """Game kerja sama: skor tim (bawaan: skor tertinggi)."""
        sc = self.scores(s)
        return max(sc) if sc else 0.0

    def result(self, s: dict[str, Any]) -> dict[str, Any]:
        sc = self.scores(s)
        order = rank_by(sc, self.tiebreak(s))
        r = {"ranking": order, "skor": sc, "label_skor": self.label_skor, "pemenang": order[0]}
        if self.is_koop(s.get("cfg") or {}):
            # ranking tetap ada supaya kode lama tidak rusak; room & liga membaca "koop"/"menang"
            r.update({"koop": True, "menang": bool(self.menang_tim(s)), "skor_tim": self.skor_tim(s)})
        return r

    def reveal(self, s: dict[str, Any]) -> dict[str, Any]:
        return {}

    def bot_library(self, s: dict[str, Any], p: int, obs: dict[str, Any]) -> dict[str, Any]:
        """Fungsi bantu tambahan untuk bot (nama → callable atau konstanta)."""
        return {}

    def all_docs(self) -> list[dict[str, str]]:
        """Fungsi dasar + fungsi game (fungsi game menang kalau namanya sama)."""
        own = {d["nama"] for d in self.lib_docs}
        return [d for d in BASE_DOCS if d["nama"] not in own] + list(self.lib_docs)

    def clean_settings(self, cfg: dict[str, Any] | None) -> dict[str, Any]:
        cfg = cfg or {}
        return {st.id: st.clean(cfg.get(st.id, copy.deepcopy(st.default))) for st in self.settings}

    def cek_kustom(self, item: Any) -> dict[str, Any]:
        """Cek satu isian kustom dari pemain (misalnya kartu power yang ditulis dengan kode). Dipakai editor di lobby."""
        return {"ok": False, "error": {"baris": None, "pesan": "Game ini tidak punya isian kustom."}}

    def all_presets(self) -> list[dict[str, Any]]:
        """Preset aturan: "Standar" (semua bawaan) + preset game. Nilai preset hanya menyentuh grup selain "dasar"."""
        return [{"id": "standar", "nama": "Standar", "ket": "Semua pengaturan bawaan.", "nilai": {}}] + list(self.presets)

    def meta(self) -> dict[str, Any]:
        return {
            "id": self.id, "nama": self.nama, "ringkas": self.ringkas, "kategori": self.kategori,
            "min_pemain": self.min_pemain, "max_pemain": self.max_pemain, "fungsi_bot": self.fungsi_bot,
            "timer": self.timer, "mandiri": self.mandiri, "settings": [x.meta() for x in self.settings],
            "jeda_pada": list(self.jeda_pada), "jeda_hasil": self.jeda_hasil, "presets": self.all_presets(),
            "templates": self.templates, "lib_docs": self.all_docs(), "label_skor": self.label_skor,
            "aturan": self.aturan, "format_aksi": self.format_aksi, "bot": self.bot, "sembunyi_timer": self.sembunyi_timer, "koop": self.koop,
            # game real-time: lama satu langkah (ms) dengan pengaturan bawaan, supaya replay diputar dengan kecepatan asli
            "detak_ms": round(self.detak(self.clean_settings({})) * 1000) or None,
        }


BASE_DOCS = [
    {"nama": "info", "jenis": "fungsi", "tanda": "info()", "ket": "Semua yang bisa kamu lihat sekarang (dict). Isinya dijelaskan di panduan game."},
    {"nama": "saya", "jenis": "fungsi", "tanda": "saya()", "ket": "Nomor kursimu (0, 1, 2, ...)."},
    {"nama": "nama_saya", "jenis": "fungsi", "tanda": "nama_saya()", "ket": "Nama botmu."},
    {"nama": "pemain", "jenis": "fungsi", "tanda": "pemain()", "ket": "Daftar nama semua pemain, urut nomor kursi."},
    {"nama": "jumlah_pemain", "jenis": "fungsi", "tanda": "jumlah_pemain()", "ket": "Banyaknya pemain di match ini."},
]


def as_int(v: Any, what: str = "angka") -> int:
    if isinstance(v, bool):
        raise ActionError(f"{what} harus berupa angka")
    if isinstance(v, int):
        return v
    if isinstance(v, float) and math.isfinite(v):
        return int(round(v))
    if isinstance(v, str):
        try:
            x = float(v.strip())
        except ValueError:
            x = math.nan
        if math.isfinite(x):
            return int(round(x))
    raise ActionError(f"{what} harus berupa angka")

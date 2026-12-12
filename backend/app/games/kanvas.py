"""Kanvas bersama untuk game menggambar (Coret Berantai, Tebak Coretan).

Gambar dikirim sebagai daftar operasi, bukan piksel, supaya kecil dan bisa diputar ulang:
- ``{"t": "g", "w": warna, "s": tebal, "p": [x0, y0, x1, y1, ...]}``: garis (penghapus = garis putih);
- ``{"t": "i", "w": warna, "x": x, "y": y}``: ember isi;
- ``{"t": "h"}``: hapus semua.
Resolusi internal kanvas 800×600. ``w`` = indeks palet (0–13), ``s`` = indeks tebal (0–2 → 4, 10, 24 px).
"""

from __future__ import annotations

import json
from typing import Any

LEBAR, TINGGI = 800, 600
N_WARNA, N_TEBAL = 14, 3
MAKS_TITIK = 4000          # angka koordinat per garis (2000 titik)


def _bulat(v: Any, lo: int, hi: int) -> int | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(v, float):
        if v != v or v in (float("inf"), float("-inf")):
            return None
        v = round(v)
    return v if lo <= v <= hi else None


def bersihkan_ops(data: Any, maks_bytes: int, maks_op: int = 2000) -> list[dict[str, Any]] | None:
    """Validasi & rapikan daftar operasi gambar. None kalau ada yang tidak sah (op asing, koordinat di luar kanvas,
    indeks warna/tebal salah, terlalu banyak op, atau ukuran JSON melebihi ``maks_bytes``)."""
    if not isinstance(data, list) or len(data) > maks_op:
        return None
    out: list[dict[str, Any]] = []
    for op in data:
        if not isinstance(op, dict):
            return None
        t = op.get("t")
        if t == "h":
            out.append({"t": "h"})
        elif t == "g":
            w, s, p = _bulat(op.get("w"), 0, N_WARNA - 1), _bulat(op.get("s"), 0, N_TEBAL - 1), op.get("p")
            if w is None or s is None or not isinstance(p, list) or not 2 <= len(p) <= MAKS_TITIK or len(p) % 2:
                return None
            pts = []
            for k, v in enumerate(p):
                b = _bulat(v, 0, LEBAR if k % 2 == 0 else TINGGI)
                if b is None:
                    return None
                pts.append(b)
            out.append({"t": "g", "w": w, "s": s, "p": pts})
        elif t == "i":
            w, x, y = _bulat(op.get("w"), 0, N_WARNA - 1), _bulat(op.get("x"), 0, LEBAR), _bulat(op.get("y"), 0, TINGGI)
            if w is None or x is None or y is None:
                return None
            out.append({"t": "i", "w": w, "x": x, "y": y})
        else:
            return None
    if len(json.dumps(out, separators=(",", ":"))) > maks_bytes:
        return None
    return out

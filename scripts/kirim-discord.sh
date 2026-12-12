#!/usr/bin/env bash
# Dipakai main-lokal.sh dan main-lokal-tanpa-docker.sh (di-source, bukan dijalankan langsung).
# Mengirim link tunnel ke channel Discord kalau DISCORD_WEBHOOK_URL diisi di .env (lihat .env.example).

# kirim_discord LINK [paksa]  -> "paksa" = tetap kirim walau link sama dengan yang terakhir terkirim
kirim_discord() {
  local url="$1" hook terakhir="data/.link_terkirim" json
  hook=$(grep -E '^DISCORD_WEBHOOK_URL=' .env 2>/dev/null | tail -n 1 | cut -d= -f2- | tr -d "\r\"'" || true)
  if [ -z "$hook" ]; then
    echo "    (Discord: DISCORD_WEBHOOK_URL belum diisi di .env, dilewati)"
    return 0
  fi
  if [ "${2:-}" != "paksa" ] && [ -f "$terakhir" ] && [ "$(cat "$terakhir")" = "$url" ]; then
    echo "    (Discord: link ini sudah pernah dikirim, dilewati. Kirim ulang dengan perintah: kirim)"
    return 0
  fi
  # Link sudah lolos regex trycloudflare (hanya huruf kecil, angka, '-', '.', ':' dan '/'), jadi aman di JSON.
  json=$(printf '{"username":"Arena Mabar","content":"@here \xf0\x9f\x9f\xa2 **Arena Mabar online!** %s/#main","allowed_mentions":{"parse":["everyone"]}}' "$url")
  if curl -fsS -m 10 -o /dev/null -H 'Content-Type: application/json' -d "$json" "$hook"; then
    mkdir -p data && printf '%s' "$url" > "$terakhir"
    echo "    Link terkirim ke Discord."
  else
    echo "    Gagal kirim ke Discord (cek DISCORD_WEBHOOK_URL di .env). Game tetap jalan." >&2
  fi
  return 0
}

#!/bin/sh
# Buat .env dari .env.example dan isi semua rahasia kosong dengan nilai acak.
set -eu
cd "$(dirname "$0")/.."
if [ -f .env ]; then
  echo ".env sudah ada; tidak diubah." >&2
  exit 0
fi
rand() { od -An -tx1 -N32 /dev/urandom | tr -d ' \n'; }
while IFS= read -r line; do
  case "$line" in
    POSTGRES_PASSWORD=|AUTH_DB_PASSWORD=|MEASUREMENT_DB_PASSWORD=|NOTIFICATION_DB_PASSWORD=|JWT_SECRET=|JWT_REFRESH_SECRET=|INTERNAL_API_TOKEN=)
      printf '%s%s\n' "$line" "$(rand)" ;;
    *) printf '%s\n' "$line" ;;
  esac
done < .env.example > .env
chmod 600 .env
echo ".env dibuat dengan rahasia acak."

#!/bin/sh
# Satu database + satu user per microservice (database-per-service).
# Dijalankan image postgres hanya saat volume data masih kosong.
set -eu

create() {
  db="$1"; user="$2"; pass="$3"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres \
       -v db="$db" -v usr="$user" -v pass="$pass" <<'SQL'
CREATE ROLE :"usr" LOGIN PASSWORD :'pass';
CREATE DATABASE :"db" OWNER :"usr";
REVOKE ALL ON DATABASE :"db" FROM PUBLIC;
SQL
  echo "database $db siap (owner $user)"
}

create auth_db         auth_svc         "$AUTH_DB_PASSWORD"
create measurement_db  measurement_svc  "$MEASUREMENT_DB_PASSWORD"
create notification_db notification_svc "$NOTIFICATION_DB_PASSWORD"

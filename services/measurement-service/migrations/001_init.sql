CREATE TABLE devices (
  id             UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  device_number  TEXT        NOT NULL UNIQUE,   -- MAC wristband tanpa pemisah, huruf besar
  status         TEXT        NOT NULL DEFAULT 'OFFLINE' CHECK (status IN ('ONLINE', 'OFFLINE')),
  last_seen      TIMESTAMPTZ,
  user_id        INTEGER     UNIQUE,            -- pemilik (id auth-service); satu wristband per akun
  bound_at       TIMESTAMPTZ,
  created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE measurements (
  id                SERIAL PRIMARY KEY,
  user_id           INTEGER     NOT NULL,
  device_id         UUID        NOT NULL REFERENCES devices (id) ON DELETE CASCADE,
  status            TEXT        NOT NULL DEFAULT 'IN_PROGRESS'
                    CHECK (status IN ('PENDING', 'IN_PROGRESS', 'ANALYZING', 'COMPLETED', 'FAILED')),
  requested_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  completed_at      TIMESTAMPTZ,
  finished_by       TEXT        CHECK (finished_by IN ('device', 'user', 'timeout')),
  result_class      INTEGER,
  result_label      TEXT,
  confidence_level  DOUBLE PRECISION,
  analysis          JSONB,      -- jawaban lengkap ai-service (probabilitas, window, versi model)
  created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Paling banyak satu sesi aktif per wristband (juga saat dua request start datang bersamaan).
CREATE UNIQUE INDEX measurements_one_active_per_device
  ON measurements (device_id) WHERE status IN ('IN_PROGRESS', 'ANALYZING');
CREATE INDEX measurements_user_requested_idx ON measurements (user_id, requested_at DESC);
CREATE INDEX measurements_user_completed_idx ON measurements (user_id, completed_at DESC) WHERE status = 'COMPLETED';

CREATE TABLE ppg_results (
  id              SERIAL PRIMARY KEY,
  measurement_id  INTEGER     NOT NULL UNIQUE REFERENCES measurements (id) ON DELETE CASCADE,
  device_id       UUID        NOT NULL REFERENCES devices (id) ON DELETE CASCADE,
  raw_ppg_data    JSONB       NOT NULL DEFAULT '[]'::jsonb,
  measured_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE notifications (
  id          SERIAL PRIMARY KEY,
  user_id     INTEGER     NOT NULL,          -- id dari auth-service (tanpa FK lintas service)
  title       TEXT        NOT NULL,
  message     TEXT        NOT NULL,
  type        TEXT        NOT NULL DEFAULT 'SYSTEM_INFO' CHECK (type IN ('AF_DETECTED', 'SYSTEM_INFO')),
  is_read     BOOLEAN     NOT NULL DEFAULT false,
  -- Kunci idempoten dari pengirim (mis. "measurement:42") agar retry tidak membuat duplikat.
  source_key  TEXT        UNIQUE,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX notifications_user_idx ON notifications (user_id, created_at DESC);

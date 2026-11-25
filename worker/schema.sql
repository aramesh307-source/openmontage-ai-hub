PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY,
  prompt TEXT NOT NULL,
  mode TEXT NOT NULL CHECK(mode IN ('text','image')),
  duration INTEGER NOT NULL CHECK(duration BETWEEN 5 AND 30),
  aspect TEXT NOT NULL CHECK(aspect IN ('16:9','9:16','1:1')),
  engine TEXT NOT NULL DEFAULT 'auto',
  output TEXT NOT NULL DEFAULT '1080p',
  voice INTEGER NOT NULL DEFAULT 0 CHECK(voice = 0),
  status TEXT NOT NULL DEFAULT 'QUEUED' CHECK(status IN ('QUEUED','RUNNING','UPLOADING','COMPLETED','FAILED')),
  worker_id TEXT,
  progress INTEGER NOT NULL DEFAULT 0,
  result_manifest TEXT,
  error TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs(status, created_at);
CREATE TABLE IF NOT EXISTS worker_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  job_id TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
  worker_id TEXT NOT NULL,
  event TEXT NOT NULL,
  detail TEXT,
  created_at TEXT NOT NULL
);

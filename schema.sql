PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS applications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  company TEXT NOT NULL,
  role TEXT NOT NULL,
  location TEXT,
  source_url TEXT,
  status TEXT DEFAULT 'Interested',
  salary_note TEXT,
  date_found TEXT,
  date_applied TEXT,
  next_action_date TEXT,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS job_docs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  application_id INTEGER NOT NULL,
  job_text TEXT,
  resume_text TEXT,
  score REAL,
  skills_json TEXT,
  created_at TEXT,
  FOREIGN KEY(application_id) REFERENCES applications(id) ON DELETE CASCADE
);
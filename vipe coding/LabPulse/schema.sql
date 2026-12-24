CREATE TABLE IF NOT EXISTS equipment(
  id INTEGER PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  serial_no TEXT UNIQUE NOT NULL,
  purchase_date TEXT NOT NULL,
  cost REAL NOT NULL CHECK(cost >= 0),
  status TEXT NOT NULL DEFAULT 'Available'
    CHECK(status IN ('Available','Issued','Damaged')));
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY,
  user_code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  role TEXT NOT NULL,
  department TEXT NOT NULL,
  contact TEXT NOT NULL,
  password TEXT);            -- only login accounts have one
CREATE TABLE IF NOT EXISTS issue_records(
  id INTEGER PRIMARY KEY,
  equipment_id INTEGER NOT NULL REFERENCES equipment(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  issue_date TEXT NOT NULL,
  due_date TEXT NOT NULL,
  return_date TEXT);         -- empty means not yet returned
CREATE TABLE IF NOT EXISTS maintenance(
  id INTEGER PRIMARY KEY,
  equipment_id INTEGER NOT NULL REFERENCES equipment(id),
  description TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'Reported'
    CHECK(status IN ('Reported','In Repair','Repaired')),
  cost REAL NOT NULL DEFAULT 0 CHECK(cost >= 0),
  reported_on TEXT NOT NULL,
  repaired_on TEXT);
CREATE TABLE IF NOT EXISTS activity_logs(
  id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(id),
  action TEXT NOT NULL,
  created_at TEXT DEFAULT (datetime('now','localtime')));

// SQLite (node:sqlite, built into Node 24). Scores, counters and hashes only: no raw signals, no key codes.
// Event lists (keystroke timing is a behavioural biometric) are kept in memory only, for 1 hour.
import { DatabaseSync } from 'node:sqlite';
import { join } from 'node:path';

export type Db = DatabaseSync;

export function openDb(dir: string): Db {
  const db = new DatabaseSync(join(dir, 'verifier.sqlite'));
  db.exec(`
    PRAGMA journal_mode = WAL;
    CREATE TABLE IF NOT EXISTS devices (
      id TEXT PRIMARY KEY, x TEXT NOT NULL, y TEXT NOT NULL, status TEXT NOT NULL, fw TEXT,
      last_seq INTEGER, last_digest TEXT, created_at INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS device_regs (
      device_id TEXT, network TEXT, tx TEXT, status TEXT, error TEXT, PRIMARY KEY (device_id, network));
    CREATE TABLE IF NOT EXISTS site_links (
      site_id TEXT, user_ref_hash TEXT, device_id TEXT, created_at INTEGER, PRIMARY KEY (site_id, user_ref_hash));
    CREATE TABLE IF NOT EXISTS sessions (
      id TEXT PRIMARY KEY, site_id TEXT, user_ref_hash TEXT, device_id TEXT, policy TEXT, status TEXT,
      started_at INTEGER, ended_at INTEGER, summary TEXT, token TEXT, pass INTEGER);
    CREATE TABLE IF NOT EXISTS pages (
      device_id TEXT, seq INTEGER, session_id TEXT, t0 INTEGER, t1 INTEGER, core TEXT, sig TEXT, sig_owner TEXT,
      digest TEXT, human INTEGER, owner INTEGER, live INTEGER, n_ev INTEGER, n_bound INTEGER, n_inj INTEGER,
      received_at INTEGER, batch_id INTEGER, leaf_idx INTEGER, PRIMARY KEY (device_id, seq));
    CREATE INDEX IF NOT EXISTS pages_batch ON pages (batch_id);
    CREATE INDEX IF NOT EXISTS pages_session ON pages (session_id);
    CREATE TABLE IF NOT EXISTS flags (
      id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, device_id TEXT, t INTEGER, kind TEXT, reason TEXT, detail TEXT);
    CREATE TABLE IF NOT EXISTS batches (
      id INTEGER PRIMARY KEY AUTOINCREMENT, root TEXT, count INTEGER, from_ts INTEGER, to_ts INTEGER, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS anchors (
      batch_id INTEGER, network TEXT, chain_id INTEGER, root_id INTEGER, tx TEXT, status TEXT, error TEXT,
      tries INTEGER DEFAULT 0, updated_at INTEGER, PRIMARY KEY (batch_id, network));
    CREATE TABLE IF NOT EXISTS session_anchors (
      session_id TEXT, network TEXT, chain_id INTEGER, tx TEXT, status TEXT, error TEXT, PRIMARY KEY (session_id, network));
  `);
  return db;
}

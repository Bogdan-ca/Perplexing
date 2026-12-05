-- PERPLEX verifier tables (Supabase Postgres). Scores, counters and hashes only:
-- no raw signals and no key codes. Event lists live in Redis for 1 hour, never here.
-- Only the verifier's secret key can read or write (RLS on, no policies).

create table if not exists devices (
  id text primary key, x text not null, y text not null, status text not null default 'active', fw text,
  last_seq bigint, last_digest text, created_at bigint not null);
create table if not exists device_regs (
  device_id text references devices(id), network text, tx text, status text, error text, primary key (device_id, network));
create table if not exists site_links (
  site_id text, user_ref_hash text, device_id text references devices(id), created_at bigint, primary key (site_id, user_ref_hash));
create table if not exists sessions (
  id text primary key, site_id text, user_ref_hash text, device_id text, policy text, status text,
  started_at bigint, ended_at bigint, summary jsonb, token text, pass boolean);
create table if not exists batches (
  id bigserial primary key, root text, count int, from_ts bigint, to_ts bigint, created_at bigint, sessions jsonb);
create table if not exists pages (
  device_id text references devices(id), seq bigint, session_id text, t0 bigint, t1 bigint, core text, sig text, sig_owner text,
  digest text, human int, owner int, live int, n_ev int, n_bound int, n_inj int, received_at bigint,
  batch_id bigint references batches(id), leaf_idx int, primary key (device_id, seq));
create index if not exists pages_batch on pages (batch_id);
create index if not exists pages_session on pages (session_id);
create table if not exists flags (
  id bigserial primary key, session_id text, device_id text, t bigint, kind text, reason text, detail jsonb);
create table if not exists anchors (
  batch_id bigint references batches(id), network text, chain_id bigint, root_id bigint, tx text, status text, error text,
  tries int default 0, updated_at bigint, primary key (batch_id, network));
create table if not exists session_anchors (
  session_id text, network text, chain_id bigint, tx text, status text, error text, primary key (session_id, network));
-- the demo exam site's own table (a real site keeps this in its own database)
create table if not exists exam_attempts (
  id text primary key, name text, started_at bigint, finished_at bigint, client_token text, watch_token text,
  device_id text, answers jsonb, grade numeric, verdict jsonb);

-- RLS on with no policies: the publishable key sees nothing. The secret key (service_role) bypasses RLS,
-- but not table grants, and newer Supabase projects no longer grant new tables to it automatically.
do $$ declare t text; begin
  foreach t in array array['devices','device_regs','site_links','sessions','batches','pages','flags','anchors','session_anchors','exam_attempts'] loop
    execute format('alter table %I enable row level security', t);
    execute format('grant select, insert, update, delete on table %I to service_role', t);
  end loop;
end $$;
grant usage, select on sequence batches_id_seq, flags_id_seq to service_role;

-- put a batch's pages in their Merkle leaf order
create or replace function assign_batch(p_batch bigint, p_items jsonb) returns void language sql as $$
  update pages p set batch_id = p_batch, leaf_idx = (i->>'i')::int
  from jsonb_array_elements(p_items) i
  where p.device_id = i->>'d' and p.seq = (i->>'s')::bigint;
$$;

-- the batches holding a session's pages
create or replace function session_batches(p_session text)
returns table (batch_id bigint, root text, count int, from_seq bigint, to_seq bigint, n bigint) language sql stable as $$
  select b.id, b.root, b.count, min(p.seq), max(p.seq), count(*)
  from pages p join batches b on b.id = p.batch_id
  where p.session_id = p_session
  group by b.id order by b.id;
$$;

revoke execute on function assign_batch(bigint, jsonb) from public, anon, authenticated;
revoke execute on function session_batches(text) from public, anon, authenticated;
grant execute on function assign_batch(bigint, jsonb) to service_role;
grant execute on function session_batches(text) to service_role;

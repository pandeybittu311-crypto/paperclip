-- ============================================================
-- MAHADEV AI TECHNOLOGIES - Supabase schema + Row Level Security
-- Apply in Supabase SQL Editor or via supabase CLI.
-- The FastAPI backend uses the same table/column names via SQLAlchemy.
-- ============================================================

create extension if not exists "uuid-ossp";

-- ---------- enums ----------
do $$ begin
  create type user_role as enum ('owner','manager','agent_operator','viewer');
exception when duplicate_object then null; end $$;
do $$ begin
  create type lead_status as enum ('new','contacted','qualified','proposal','won','lost');
exception when duplicate_object then null; end $$;
do $$ begin
  create type project_status as enum ('planning','in_progress','review','delivered','maintenance');
exception when duplicate_object then null; end $$;
do $$ begin
  create type task_status as enum ('todo','doing','blocked','done');
exception when duplicate_object then null; end $$;
do $$ begin
  create type approval_status as enum ('pending','approved','rejected');
exception when duplicate_object then null; end $$;

-- ---------- tenancy ----------
create table if not exists orgs (
  id uuid primary key default uuid_generate_v4(),
  name text not null,
  slug text unique not null,
  industry text default '',
  city text default '',
  plan text default 'starter',
  monthly_fee_inr numeric default 0,
  created_at timestamptz default now()
);

create table if not exists users (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid references orgs(id) on delete cascade,
  email text unique not null,
  name text default '',
  password_hash text not null,
  role user_role default 'viewer',
  is_active boolean default true,
  created_at timestamptz default now()
);

-- ---------- revenue engine ----------
create table if not exists leads (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  business_name text not null,
  contact_name text default '',
  phone text default '',
  email text default '',
  city text default '',
  industry text default '',
  source text default 'manual',
  status lead_status default 'new',
  notes text default '',
  expected_value_inr numeric default 0,
  score int default 0,
  next_followup_at timestamptz,
  created_at timestamptz default now()
);

create table if not exists service_packages (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  code text not null,
  name text not null,
  division text default 'A',
  price_min_inr numeric default 0,
  price_max_inr numeric default 0,
  recurring_monthly_inr numeric default 0,
  description text default '',
  deliverables jsonb default '[]',
  is_active boolean default true,
  unique (org_id, code)
);

create table if not exists projects (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  client_org_id uuid not null references orgs(id) on delete cascade,
  lead_id uuid,
  name text not null,
  package_code text default 'starter',
  status project_status default 'planning',
  price_inr numeric default 0,
  progress int default 0,
  started_at timestamptz default now(),
  delivered_at timestamptz
);

create table if not exists invoices (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  client_org_id uuid not null references orgs(id) on delete cascade,
  project_id uuid,
  number text unique not null,
  amount_inr numeric not null,
  kind text default 'one_time',
  status text default 'draft',
  issued_at timestamptz default now(),
  paid_at timestamptz
);

create table if not exists tasks (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  project_id uuid,
  title text not null,
  detail text default '',
  status task_status default 'todo',
  assignee_agent_id uuid,
  due_at timestamptz,
  created_at timestamptz default now()
);

-- ---------- AI workforce ----------
create table if not exists agents (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  key text not null,
  name text not null,
  department text default 'automation',
  role text default '',
  system_instructions text default '',
  tools jsonb default '[]',
  requires_approval boolean default true,
  is_active boolean default true,
  created_at timestamptz default now(),
  unique (org_id, key)
);

create table if not exists agent_runs (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  agent_id uuid not null references agents(id) on delete cascade,
  task_id uuid,
  input_text text default '',
  output_text text default '',
  status text default 'succeeded',
  tokens_used int default 0,
  latency_ms int default 0,
  created_at timestamptz default now()
);

create table if not exists approvals (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  agent_id uuid,
  action_type text not null,
  summary text not null,
  payload jsonb default '{}',
  status approval_status default 'pending',
  decided_by text,
  decided_at timestamptz,
  created_at timestamptz default now()
);

create table if not exists conversations (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  agent_id uuid not null references agents(id) on delete cascade,
  client_org_id uuid,
  channel text default 'dashboard',
  external_ref text default '',
  title text default '',
  created_at timestamptz default now()
);

create table if not exists messages (
  id uuid primary key default uuid_generate_v4(),
  conversation_id uuid not null references conversations(id) on delete cascade,
  role text not null,
  content text not null,
  created_at timestamptz default now()
);

create table if not exists workflows (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  key text not null,
  name text not null,
  description text default '',
  n8n_workflow_id text default '',
  is_active boolean default false,
  last_run_at timestamptz,
  run_count int default 0,
  success_count int default 0,
  unique (org_id, key)
);

create table if not exists audit_logs (
  id uuid primary key default uuid_generate_v4(),
  org_id uuid not null references orgs(id) on delete cascade,
  actor text not null,
  action text not null,
  entity text default '',
  entity_id text default '',
  meta jsonb default '{}',
  created_at timestamptz default now()
);

create index if not exists idx_leads_org on leads(org_id);
create index if not exists idx_projects_org on projects(org_id);
create index if not exists idx_invoices_org on invoices(org_id);
create index if not exists idx_tasks_org on tasks(org_id);
create index if not exists idx_agents_org on agents(org_id);
create index if not exists idx_runs_org on agent_runs(org_id);
create index if not exists idx_approvals_org on approvals(org_id);
create index if not exists idx_convos_org on conversations(org_id);
create index if not exists idx_audit_org on audit_logs(org_id);

-- ============================================================
-- Row Level Security: hard tenant isolation.
-- The org of the logged-in Supabase user is resolved from
-- public.users (org_id), mapped via auth.uid().
-- ============================================================
alter table orgs             enable row level security;
alter table users            enable row level security;
alter table leads            enable row level security;
alter table service_packages enable row level security;
alter table projects         enable row level security;
alter table invoices         enable row level security;
alter table tasks            enable row level security;
alter table agents           enable row level security;
alter table agent_runs       enable row level security;
alter table approvals        enable row level security;
alter table conversations    enable row level security;
alter table messages         enable row level security;
alter table workflows        enable row level security;
alter table audit_logs       enable row level security;

create or replace function public.current_org_id() returns uuid
language sql stable security definer as $$
  select org_id from public.users where id = auth.uid();
$$;

create or replace function public.is_org_member(check_org uuid) returns boolean
language sql stable security definer as $$
  select exists (
    select 1 from public.users
    where id = auth.uid() and org_id = check_org and is_active
  );
$$;

-- Users see only their own row + rows of their org.
create policy users_self_select on users
  for select using (id = auth.uid() or is_org_member(org_id));
create policy users_self_update on users
  for update using (id = auth.uid()) with check (id = auth.uid());

-- Org members read; owners/managers write.
create policy orgs_member_select on orgs
  for select using (is_org_member(id));

-- Generic tenant policies for business tables.
do $$
declare t text;
begin
  foreach t in array array['leads','service_packages','projects','invoices','tasks',
                           'agents','agent_runs','approvals','conversations',
                           'workflows','audit_logs'] loop
    execute format($f$
      create policy %1$s_member_select on %1$s
        for select using (is_org_member(org_id));
      create policy %1$s_member_insert on %1$s
        for insert with check (is_org_member(org_id));
      create policy %1$s_member_update on %1$s
        for update using (is_org_member(org_id)) with check (is_org_member(org_id));
      create policy %1$s_owner_delete on %1$s
        for delete using (
          is_org_member(org_id) and public.current_org_id() = org_id
          and exists (select 1 from public.users u where u.id = auth.uid()
                      and u.role in ('owner','manager'))
        );
    $f$, t);
  end loop;
end $$;

-- Messages inherit conversation tenancy.
create policy messages_member_select on messages
  for select using (
    exists (select 1 from conversations c where c.id = conversation_id
            and is_org_member(c.org_id))
  );
create policy messages_member_insert on messages
  for insert with check (
    exists (select 1 from conversations c where c.id = conversation_id
            and is_org_member(c.org_id))
  );

-- Client-org members can read invoices/projects addressed to them.
create policy invoices_client_read on invoices
  for select using (is_org_member(client_org_id));
create policy projects_client_read on projects
  for select using (is_org_member(client_org_id));

-- ============================================================
-- Seed: agency org + packages + agent catalogue + workflow library
-- (users are created through the app so password hashing stays server-side)
-- ============================================================
insert into orgs (name, slug, industry, city, plan)
values ('MAHADEV AI TECHNOLOGIES', 'mahadev', 'AI Agency', 'Delhi', 'transformation')
on conflict (slug) do nothing;

with o as (select id from orgs where slug = 'mahadev')
insert into service_packages (org_id, code, name, division, price_min_inr, price_max_inr, recurring_monthly_inr, description, deliverables)
select o.id, v.code, v.name, v.div, v.lo, v.hi, v.mo, v.descr, v.deliv::jsonb
from o, (values
  ('starter','Starter Digital Upgrade','A',2999,5999,0,'Website + GBP + WhatsApp catalogue + QR experience','["5-page website","GBP optimization","WhatsApp catalogue","QR experience"]'),
  ('automation','Business Automation','C',7999,14999,2999,'Booking/order automation + CRM + n8n + WhatsApp AI','["n8n workflow library","CRM setup","WhatsApp AI agent","Online booking"]'),
  ('transformation','AI Business Transformation','D',19999,39999,4999,'Full transformation: app + AI agents + dashboards','["Custom web app","3 AI agents","Owner dashboard","Loyalty system"]'),
  ('custom-agent','Custom AI Agent Development','B',5000,25000,0,'Bespoke AI employee on your data and tools','["Discovery","Agent build","Knowledge base","Approvals"]'),
  ('maintenance','Monthly Maintenance','E',999,4999,1999,'Uptime, backups, updates, monthly report','["Monitoring","Backups","Updates","Report"]')
) as v(code,name,div,lo,hi,mo,descr,deliv)
on conflict (org_id, code) do nothing;

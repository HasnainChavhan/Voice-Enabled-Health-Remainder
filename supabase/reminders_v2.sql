-- New table: preserves existing legacy reminders without importing sensitive data.
create table if not exists public.reminders_v2 (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  reminder text not null check (char_length(reminder) between 1 and 500),
  start_date date not null,
  at_time time not null,
  timezone text not null check (char_length(timezone) between 1 and 100),
  repeat_daily boolean not null default false,
  language text not null check (language in ('English', 'Marathi')),
  voice text not null check (
    (language = 'English' and voice = 'en-US-JennyNeural') or
    (language = 'Marathi' and voice = 'mr-IN-AarohiNeural')
  ),
  created_at timestamptz not null default now()
);
create index if not exists reminders_v2_owner_schedule on public.reminders_v2(owner_id, start_date, at_time);
alter table public.reminders_v2 enable row level security;
revoke all on public.reminders_v2 from anon;
grant select, insert, delete on public.reminders_v2 to authenticated;
drop policy if exists reminder_owner_select on public.reminders_v2;
create policy reminder_owner_select on public.reminders_v2 for select to authenticated using ((select auth.uid()) = owner_id);
drop policy if exists reminder_owner_insert on public.reminders_v2;
create policy reminder_owner_insert on public.reminders_v2 for insert to authenticated with check ((select auth.uid()) = owner_id);
drop policy if exists reminder_owner_delete on public.reminders_v2;
create policy reminder_owner_delete on public.reminders_v2 for delete to authenticated using ((select auth.uid()) = owner_id);

-- DEVANTRA AI: faculty profiles and approval. Paste into Supabase > SQL Editor > Run.
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text, full_name text, college text, department text, subjects text, phone text,
  role text not null default 'faculty' check (role in ('faculty','admin')),
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  created_at timestamptz not null default now()
);
alter table public.profiles enable row level security;

create or replace function public.is_admin() returns boolean
language sql security definer set search_path = public stable as
$$ select exists (select 1 from public.profiles where id = auth.uid() and role = 'admin' and status = 'approved') $$;

drop policy if exists "read own or admin" on public.profiles;
create policy "read own or admin" on public.profiles for select using (id = auth.uid() or public.is_admin());

drop policy if exists "create own pending" on public.profiles;
create policy "create own pending" on public.profiles for insert
  with check (id = auth.uid() and status = 'pending' and role = 'faculty');

drop policy if exists "edit own details" on public.profiles;
create policy "edit own details" on public.profiles for update using (id = auth.uid()) with check (id = auth.uid());

drop policy if exists "admin edits all" on public.profiles;
create policy "admin edits all" on public.profiles for update using (public.is_admin()) with check (public.is_admin());

-- Faculty can never change their own status or role.
create or replace function public.protect_status() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() and auth.uid() is not null
     and (new.status is distinct from old.status or new.role is distinct from old.role) then
    raise exception 'Only an admin can change status or role';
  end if;
  return new;
end $$;
drop trigger if exists protect_status on public.profiles;
create trigger protect_status before update on public.profiles for each row execute function public.protect_status();

-- FIRST ADMIN: sign in once with Google, then run this with YOUR email (SQL Editor bypasses the trigger):
-- update public.profiles set role = 'admin', status = 'approved' where email = 'your-email@example.com';

-- ============================================================
-- LibraFlow - Supabase schema
-- Run this whole script in: Supabase Dashboard > SQL Editor > New query
-- It creates the 3 tables and lets the app (anon key) use them.
-- ============================================================

-- 1) BOOKS
create table if not exists public.books (
  id bigint generated always as identity primary key,
  title text not null,
  author text not null,
  category text not null,
  quantity int not null default 0,
  available int not null default 0,
  created_at timestamptz not null default now()
);

-- 2) STUDENTS
create table if not exists public.students (
  id bigint generated always as identity primary key,
  name text not null,
  phone text,
  email text,
  created_at timestamptz not null default now()
);

-- 3) BORROWS
create table if not exists public.borrows (
  id bigint generated always as identity primary key,
  student_id bigint not null,
  student_name text not null,
  book_id bigint not null,
  book_title text not null,
  borrow_date date not null,
  due_date date not null,
  returned boolean not null default false,
  return_date date,
  created_at timestamptz not null default now()
);

-- Row Level Security: enable it and let the app (anon role) do everything.
alter table public.books   enable row level security;
alter table public.students enable row level security;
alter table public.borrows enable row level security;

-- Allow all operations for both anon and authenticated users.
create policy "books public access" on public.books
  for all using (true) with check (true);
create policy "students public access" on public.students
  for all using (true) with check (true);
create policy "borrows public access" on public.borrows
  for all using (true) with check (true);

-- Make sure the anon key has the necessary privileges.
grant usage on schema public to anon, authenticated;
grant all on public.books, public.students, public.borrows to anon, authenticated, service_role;
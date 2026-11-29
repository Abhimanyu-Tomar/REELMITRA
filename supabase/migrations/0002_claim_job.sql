-- The worker takes one due job at a time; SKIP LOCKED lets several workers run safely.
create or replace function claim_job() returns setof jobs language sql as $$
  update jobs set status = 'running', attempts = attempts + 1
  where id = (
    select id from jobs where status = 'queued' and run_at <= now()
    order by run_at limit 1 for update skip locked
  )
  returning *;
$$;

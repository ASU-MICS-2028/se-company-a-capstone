-- The experiment's oracle (#92): what the board was told to do, checked against what the database holds.
-- Written from contract v0.2.1, not from the board's code, so the people who built the board don't grade it.
--
-- Input: the harness's log of intended taps, one CSV per run, written as each tap is made:
--   key,action,ticket_id,occurred_at
--   tap-0,walk_in,6d0f3b2a-91c4-4e8b-a7d5-2f1e9c8b7a60,2026-12-11T09:00:01Z
--   tap-1,call,6d0f3b2a-91c4-4e8b-a7d5-2f1e9c8b7a60,2026-12-11T09:00:02Z
-- action is walk_in, call, arrived, seen, no_show, cancel or recall. key is the tap's Idempotency-Key.
-- Log every tap the board makes from the start of the run, online ones too, each with its key; walk_in is any
-- desk ticket. A board tap missing from the log shows up in check 2.
--
-- Run once the board's outbox is empty, against that run's database:
--   psql "$DATABASE_URL" -v log=run.csv -v board_staff=staff-ama -f docs/quality/oracle-checks.sql
-- board_staff is the board's staff user. The cloud-side script must use another one.
--
-- Pass (experiment plan H1, H2): checks 1 and 2 return no rows. A code issued twice in a day can't be stored at
-- all (unique index on clinic, day and number), so it needs no check.

\set ON_ERROR_STOP on
create temp table intended (key text primary key, action text not null, ticket_id uuid not null,
                            occurred_at timestamptz not null);
-- psql doesn't put variables into \copy, so build the command first.
\set load '\\copy intended from ' :'log' ' csv header'
:load

create temp view answered as
  select i.*, k.status_code,
    case i.action when 'walk_in' then 'joined' when 'call' then 'called' when 'recall' then 'recalled'
                  when 'cancel' then 'cancelled' else i.action end as event_type
  from intended i left join idempotency_keys k on k.scope = :'board_staff' and k.key = i.key;

\echo '1. Lost: a tap with no answer stored, or a 2xx with no event for it'
select a.key, a.action, a.ticket_id, a.status_code from answered a
where a.status_code is null
   or (a.status_code between 200 and 299 and not exists (
         select 1 from events e where e.ticket_id = a.ticket_id and e.type = a.event_type
           and e.actor_id = :'board_staff'))
order by a.key;

\echo '2. Duplicated: more board events of a kind on a ticket than taps that were applied'
-- ponytail: assumes the harness never sends a tap that is a no-op repeat (200, nothing logged); one that does
-- shows up here as fewer events, which check 1 doesn't flag either. Add a per-key event link if that happens.
select e.ticket_id, e.type, count(*) as events,
  (select count(*) from answered a where a.ticket_id = e.ticket_id and a.event_type = e.type
     and a.status_code between 200 and 299) as applied
from events e where e.actor_id = :'board_staff'
group by e.ticket_id, e.type
having count(*) > (select count(*) from answered a where a.ticket_id = e.ticket_id and a.event_type = e.type
                     and a.status_code between 200 and 299);

\echo '3. Conflicts the board should list (compare with "Couldn''t apply after the outage")'
select a.key, a.action, a.ticket_id, k.response_body->>'type' as type, k.response_body->'ticket'->>'status' as now
from answered a join idempotency_keys k on k.scope = :'board_staff' and k.key = a.key
where a.status_code = 409 order by a.key;

\echo '4. Timestamp error in seconds: step time minus the real tap time (0 with occurredAt; ablation A3 is not)'
select a.action, count(*) as taps,
  round(avg(abs(extract(epoch from t.step - a.occurred_at)))::numeric, 2) as mean_abs_s,
  round(max(abs(extract(epoch from t.step - a.occurred_at)))::numeric, 2) as max_abs_s
from answered a
join lateral (select case a.action when 'walk_in' then issued_at when 'arrived' then arrived_at
                when 'call' then called_at when 'seen' then closed_at when 'no_show' then closed_at
                when 'cancel' then closed_at end as step
              from tickets where id = a.ticket_id) t on t.step is not null
where a.status_code between 200 and 299
group by a.action order by a.action;

\echo '5. Text holds: each hold and how long it lasted (H5)'
select h.at as held_at, h.data->>'reason' as reason, r.at as resumed_at,
  round(extract(epoch from r.at - h.at)::numeric, 1) as seconds
from events h
left join lateral (select at from events r where r.clinic_id = h.clinic_id and r.type = 'texts_resumed'
                     and r.seq > h.seq order by r.seq limit 1) r on true
where h.type = 'texts_held' order by h.seq;

\echo '6. Final state, for the silent-difference check: save this from both the outage run and its reference run'
-- Diff the two outputs. A line that differs, for a ticket not listed in check 3, is a silent difference (H2).
select c.ticket_prefix || '-' || lpad(t.number::text, 3, '0') as code, t.status, t.called_at is not null as called
from tickets t join clinics c on c.id = t.clinic_id
where t.service_day = (now() at time zone 'Africa/Accra')::date
order by code;

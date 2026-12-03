# Which homes and dates should we promote this week?

Use the signed-in operator's collection. Read the data dictionary before running the query. Retain currency, grain, coverage and time window in the answer.

## Which open nights still need demand after late pickup?

For a seven-night future stay window, read `get_open_capacity` with `slice_by: home`. Keep the positive open-night slices. Use each home ID and its sellable nights in parallel arrays in the same order. Reconcile their sum to the returned total. Zero sellable nights means there is no inventory to promote. A missing or truncated read means coverage is unknown.

Bind the selected collection UUID, array of home UUIDs, first stay date, current observation timestamp in UTC, and array of open-night counts. Three completed weeks shifted by 357, 364 and 371 days match weekdays and booking lead time. Use weeks that have already finished. A comparable home had at least one eligible stay in the year before the earliest comparison week and complete timing for its analog stay nights. This signals recorded history, not proof the home was sellable throughout.

```sql
WITH offsets AS (
  SELECT 357 AS days_back UNION ALL SELECT 364 UNION ALL SELECT 371
), weekdays AS (
  SELECT 0 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3
  UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6
), roster AS (
  SELECT DISTINCT v.id, v.vacation_rental_slug AS home,
         ($5::int[])[array_position($2::uuid[], v.id)] AS open_nights
  FROM mgr_insight_v_vacation_rentals v
  WHERE v.collection_id = $1::uuid AND ($5::int[])[array_position($2::uuid[], v.id)] BETWEEN 1 AND 7
), stays AS (
  SELECT r.vacation_rental_id AS home_id, r.check_in::date AS arrival,
         r.check_out::date AS departure, r.booked_at
  FROM mgr_insight_v_vr_reservations r
  JOIN roster h ON h.id = r.vacation_rental_id
  WHERE r.status IN ('confirmed','converted','closed') AND r.cancelled_at IS NULL
    AND r.is_owner_stay IS FALSE
    AND r.check_out >= $3::date - 371 - 365 AND r.check_in < $3::date - 357 + 7
), prior_history AS (
  SELECT DISTINCT home_id FROM stays
  WHERE departure <= $3::date - 371 AND departure > $3::date - 371 - 365
), analog AS (
  SELECT h.id, h.home, h.open_nights, o.days_back,
         (p.home_id IS NOT NULL) AS has_history,
         count(DISTINCT d.n) FILTER (WHERE r.booked_at IS NULL AND r.home_id IS NOT NULL)::int AS unknown_nights,
         count(DISTINCT d.n) FILTER (
           WHERE r.booked_at >= $4::timestamptz - o.days_back * interval '1 day'
             AND r.booked_at < (($3::date - o.days_back + d.n + 1)::timestamp AT TIME ZONE 'UTC')
         )::int AS late_nights
  FROM roster h CROSS JOIN offsets o CROSS JOIN weekdays d
  LEFT JOIN prior_history p ON p.home_id = h.id
  LEFT JOIN stays r ON r.home_id = h.id AND r.arrival <= $3::date - o.days_back + d.n
                   AND r.departure > $3::date - o.days_back + d.n
  GROUP BY h.id,h.home,h.open_nights,o.days_back,p.home_id
), classified AS (
  SELECT a.*, has_history AND max(unknown_nights) OVER (PARTITION BY id) = 0 AS comparable
  FROM analog a
), scenarios AS (
  SELECT days_back,
         coalesce(sum(open_nights),0)::int AS all_open,
         coalesce(sum(open_nights) FILTER (WHERE comparable),0)::int AS comparable_open,
         coalesce(sum(least(open_nights,late_nights)) FILTER (WHERE comparable),0)::int AS absorbable,
         count(*) FILTER (WHERE comparable)::int AS comparable_homes
  FROM classified GROUP BY days_back
), ranked AS (
  SELECT home,open_nights,min(greatest(open_nights-late_nights,0))::int AS residual
  FROM classified WHERE comparable GROUP BY id,home,open_nights
  ORDER BY residual DESC,open_nights DESC,home LIMIT 5
)
SELECT 'scenario' AS section, days_back::text AS label, all_open, comparable_open,
       absorbable, comparable_open - absorbable AS residual, comparable_homes
FROM scenarios
UNION ALL
SELECT 'home',home,NULL,open_nights,NULL,residual,NULL FROM ranked WHERE residual > 0
```

Report total open nights, comparable open nights, and the remainder outside the comparison. For each historical week, apply late pickup only to the same home, capped at its current open nights. The low and high residuals are scenarios. Daily fit, holiday demand, rates, listing changes and past promotions can differ. A high residual is a reason to inspect the property, stay rules and search demand before proposing spend. The ranked homes have the greatest minimum residual across all three scenarios. Ties share a rank in substance. Pick a small test and holdout before claiming incremental bookings.

## Decide what to do for the shortlisted homes

For each stay window, show how many distinct shopping sessions you could link to dates, party size, a sellable stay and a booking outcome. Allow time for the booking to arrive. Count a linked booking at another home in the same collection separately. Keep unmatched sessions visible. When only stay-month evidence is available, diagnose at the month level.

| What the team sees | What to try |
| --- | --- |
| Qualified shoppers request stays the homes cannot accommodate | Check availability, minimum stay and arrival restrictions. Offer a bookable nearby date or comparable home. |
| Shoppers receive a quote but fewer advance than in comparable stays | Compare the total the guest actually saw for the same dates, party, terms and currency. Inspect fees and channel-specific rates. Test one price or presentation change where the difference is credible. |
| Shoppers start checkout but linked bookings fall behind | Verify the booking handoff, error events and receipt coverage before changing the rate. |
| Sellable nights remain after historical pickup and qualified traffic is low | Test distribution. Start with a relevant consented audience if one exists. A paid test needs a measurable destination and a bounded eligible audience. |

For an audience test, start with a relevant message at the existing rate and suppress guests already booked for the stay. A separately randomized price test can distinguish the value of outreach from the value of the rate change. For a pricing test, assign comparable home/date groups and check for bookings shifted from other homes or channels. Choose the outcome window in advance and allow for cancellations.

Report incremental contribution per eligible home-night across measured booking channels. Use booked revenue at the actual channel rate after discounts, less commissions, incremental fulfillment and campaign costs. Deduct a discount once. Show channel coverage, test size and uncertainty. Keep fees as supporting detail for a specific offer comparison.

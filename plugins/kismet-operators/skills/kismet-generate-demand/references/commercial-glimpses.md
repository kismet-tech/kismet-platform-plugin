# Two commercial decisions

Use the signed-in operator's collection. Read the data dictionary before either query. Retain currency, grain, coverage and time window in the answer.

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

## How much room is there for a direct offer?

For completed stays, bind the collection UUID, inclusive checkout date and exclusive end date. Compare named OTA channels to DIRECT within the same home, check-in month, stay-length band and currency. Each included cell requires three nonnegative recorded fee values on each side. Keep zero fee values. Compare using the OTA stay mix. This describes the channel-commission field. Processor fees, discounts, paid acquisition, operational costs and guest mix can change the actual contribution.

```sql
WITH roster AS (
  SELECT DISTINCT id FROM mgr_insight_v_vacation_rentals WHERE collection_id = $1::uuid
), stays AS (
  SELECT r.vacation_rental_id AS home, r.currency, r.channel,
         date_trunc('month',r.check_in) AS arrival_month,
         CASE WHEN r.nights_count = 1 THEN '1' WHEN r.nights_count <= 3 THEN '2-3'
              WHEN r.nights_count <= 6 THEN '4-6' ELSE '7+' END AS length_band,
         r.channel_commission_cents AS fee
  FROM mgr_insight_v_vr_reservations r JOIN roster h ON h.id = r.vacation_rental_id
  WHERE r.check_out >= $2::date AND r.check_out < $3::date
    AND r.status IN ('confirmed','converted','closed') AND r.cancelled_at IS NULL
    AND r.is_owner_stay IS FALSE AND r.nights_count > 0 AND r.currency IS NOT NULL
    AND r.channel IN ('DIRECT','AIRBNB','VRBO','BOOKING_COM','EXPEDIA')
), strata AS (
  SELECT currency,home,arrival_month,length_band,
         count(*) FILTER (WHERE channel <> 'DIRECT')::int AS ota_stays,
         count(*) FILTER (WHERE channel <> 'DIRECT' AND fee >= 0)::int AS ota_known,
         sum(fee) FILTER (WHERE channel <> 'DIRECT' AND fee >= 0) AS ota_fee,
         count(*) FILTER (WHERE channel = 'DIRECT' AND fee >= 0)::int AS direct_known,
         avg(fee) FILTER (WHERE channel = 'DIRECT' AND fee >= 0) AS direct_avg
  FROM stays GROUP BY currency,home,arrival_month,length_band
), comparisons AS (
  SELECT *, ota_known >= 3 AND direct_known >= 3 AS supported FROM strata
)
SELECT currency, sum(ota_stays)::int AS ota_stays, sum(ota_known)::int AS ota_known,
       sum(ota_fee)::bigint AS recorded_ota_fee_cents,
       coalesce(sum(ota_known) FILTER (WHERE supported),0)::int AS matched_ota_stays,
       count(*) FILTER (WHERE supported)::int AS matched_strata,
       round(sum(ota_fee - ota_known * direct_avg) FILTER (WHERE supported)
         / nullif(sum(ota_known) FILTER (WHERE supported),0),0)::bigint AS fee_difference_per_matched_ota_stay_cents
FROM comparisons GROUP BY currency HAVING sum(ota_stays) > 0 ORDER BY currency
```

Lead with matched OTA stays out of all eligible OTA stays. With no matched stays the benchmark is unknown. Report currencies separately. For a two-decimal currency, divide PMS cents by 100. For other currency exponents, verify the adapter normalization before quoting an amount. The fee differential applies only to the matched slice. It is a gross fee benchmark for a stay that would otherwise have booked on an OTA. An existing direct booking shifted onto an offer produces no avoided OTA fee. For a known displacement fraction p, the fee-only break-even cost per offer booking is p times the fee difference; subtract incremental processing, discount and acquisition costs. Without evidence for p, show the break-even fraction for a stated all-in cost instead. Zero or negative fee differences provide no positive fee-funded allowance. A collection-wide spend decision needs representative coverage and incremental evidence.

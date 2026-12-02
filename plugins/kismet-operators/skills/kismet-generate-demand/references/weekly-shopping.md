# Which stays are people shopping for but not booking?

Read the linked outcomes before choosing a price, audience or channel test. Select a seven-night arrival window. Use the next Monday through Sunday if the operator supplies no dates. Compare two consecutive shopping weeks ending seven days before the UTC observation date. Each cohort has seven days for a confirmed booking to arrive. The preceding week is a descriptive comparison with a different lead time.

Read the data dictionary. Resolve the selected collection slug and UUID from list_my_collections. For the first query bind the slug, UUID, first arrival date and UTC observation midnight. For the second bind the slug, first arrival date and observation midnight. Use the [late pickup read](commercial-glimpses.md) on the same arrival week to establish which inventory remains. All reads are aggregate and collection-scoped. The fixture picker used for evaluations simulates these reads.

## Read the evidence

For an owner or team handover, return only the prepared booking answer. Wrap the shopping outcomes query below in `SELECT booking_outcome_statement FROM (...) AS weekly WHERE period='current' AND section='all'`, retaining the same four bound arguments. Copy its full result verbatim for the operator. This read answers the booking breakdown directly. For price or channel diagnosis, use the full query. It already reconciles the collection total and its two confirmed booking groups. Only `unlinked` has unknown outcomes. An alternative with a lower displayed total is a subset of confirmed other-home bookings. Count it once. If the report has zero eligible sessions, state that the data cannot establish actual bookings.

One session, arrival, departure and party size contributes one focal home per shopping week. Repeat impressions collapse to the first viewed home. Trace the first subsequent active guest reservation in the same collection for the exact stay, party and session. Report three mutually exclusive counts: booked the first home, booked another collection home and no linked booking within seven days. A shopper who switched homes still booked with the operator. A missing receipt gives an unknown outcome. Report scope and coverage before comparing conversion. Stay and alternative lists show up to eight groups each. Sessions can appear across weeks.

- **Reach.** If qualifying stays declined while post-price linked conversion looks similar and historical pickup leaves open nights, verify comparable tracking, then test a relevant consented audience at the existing rate.
- **Price and value.** Compare displayed totals only within the same dated stay, party and currency where the shopper then booked the lower-total home. Verify terms and fixed fees. A short-stay fee is a hypothesis to investigate. A missing link alone cannot identify price sensitivity.
- **Availability or rules.** Search threads with an exact option and zero matches support a check of minimum stay, arrival, occupancy, destination and required amenities. Result counts refer to the whole ask. Search threads are a separate population from property views.
- **Checkout.** For dated checkout starts without a linked reservation, audit the handoff and receipt coverage. Device, provider and payment failure require further evidence.
- **Audience or channel.** Compare labeled traffic using post-price linked bookings divided by priced session-stays. Check that the campaign and landing homes agree on dates and stay rules before suggesting a channel or creative change. The landing tag describes the focal view. A consented, reachable audience requires a separate read. Hold out a comparison group and measure net contribution across channels before expanding a test.

Only recorded property views with usable identity, home, party and stay qualify. Likely prefilled three-night dates 14 to 28 days ahead are excluded. Report how many dated views qualified, before deduplication. A zero price count means the recorded traffic cannot support a price comparison.

## Shopping outcomes

```sql
WITH scoped_events AS (
  SELECT id, client_session_id AS sid, vacation_rental_slug AS home, timestamp AS seen,
    action_type, left(stay_check_in::text,10) AS ci, left(stay_check_out::text,10) AS co,
    guest_count AS party, stay_total_cents AS total, upper(stay_currency) AS currency,
    CASE WHEN lower(utm_medium) = 'newsletter' THEN 'Tagged newsletter'
         WHEN lower(utm_medium) IN ('cpc','ppc','paid','paid_search','paid_social','paidsearch','paidsocial') THEN 'Tagged paid'
         WHEN lower(utm_medium) = 'organic' THEN 'Tagged organic'
         ELSE 'Unclassified' END AS channel
  FROM mgr_insight_v_content_events
  WHERE collection_slug=$1 AND environment='production' AND is_bot=false
    AND coalesce(classification,'human') <> 'bot' AND tracking_mode='client'
    AND timestamp >= $4::timestamptz - interval '21 days' AND timestamp < $4::timestamptz
    AND action_type IN ('property_view','begin_checkout','checkout_started')
    AND left(stay_check_in::text,10) BETWEEN ($3::date)::text AND ($3::date+6)::text
), valid AS (
  SELECT * FROM scoped_events
  WHERE nullif(sid,'') IS NOT NULL AND nullif(home,'') IS NOT NULL AND party > 0
    AND co > ci AND co ~ '^20[0-9]{2}-[0-9]{2}-[0-9]{2}$'
    AND ci IN (SELECT ($3::date+n)::text FROM generate_series(0,6) AS offsets(n))
    AND NOT (co=(ci::date+3)::text AND ci::date-seen::date BETWEEN 14 AND 28)
), focal AS (
  SELECT DISTINCT ON ((seen >= $4::timestamptz - interval '14 days'),sid,ci,co,party) *,
    CASE WHEN seen >= $4::timestamptz - interval '14 days' THEN 'current' ELSE 'prior' END AS period
  FROM valid WHERE action_type='property_view' AND seen < $4::timestamptz - interval '7 days'
  ORDER BY (seen >= $4::timestamptz - interval '14 days'),sid,ci,co,party,seen,id
), reservations AS (
  SELECT r.kid_sid, r.check_in::date::text AS ci, r.check_out::date::text AS co,
    r.guests_count AS party, v.vacation_rental_slug AS home, r.booked_at, r.id
  FROM mgr_insight_v_vr_reservations r JOIN mgr_insight_v_vacation_rentals v ON v.id=r.vacation_rental_id
  WHERE v.collection_id=$2::uuid AND r.check_in >= $3::date AND r.check_in < $3::date+7
    AND r.status IN ('confirmed','converted','closed') AND r.is_owner_stay IS FALSE
    AND r.cancelled_at IS NULL AND r.booked_at >= $4::timestamptz-interval '21 days' AND r.booked_at < $4::timestamptz
), outcomes AS (
  SELECT f.*, b.home AS booked_home, price.total AS focal_total, q.total AS alternative_total,
    EXISTS (SELECT 1 FROM valid e WHERE e.sid=f.sid AND e.ci=f.ci AND e.co=f.co AND e.party=f.party
      AND e.home=f.home AND e.action_type IN ('begin_checkout','checkout_started')
      AND e.seen >= f.seen AND e.seen < f.seen+interval '7 days' AND (b.booked_at IS NULL OR e.seen <= b.booked_at)) AS checkout
  FROM focal f
  LEFT JOIN LATERAL (SELECT r.home,r.booked_at FROM reservations r
    WHERE r.kid_sid=f.sid AND r.ci=f.ci AND r.co=f.co AND r.party=f.party
      AND r.booked_at > f.seen AND r.booked_at < f.seen+interval '7 days'
    ORDER BY r.booked_at,r.id LIMIT 1) b ON true
  LEFT JOIN LATERAL (SELECT e.total,e.currency,e.seen FROM valid e WHERE e.sid=f.sid AND e.ci=f.ci AND e.co=f.co
    AND e.party=f.party AND e.home=f.home AND e.action_type='property_view' AND e.total>0 AND length(e.currency)=3
    AND e.seen>=f.seen AND e.seen<f.seen+interval '7 days' AND (b.booked_at IS NULL OR e.seen<b.booked_at)
    ORDER BY e.seen,e.id LIMIT 1) price ON true
  LEFT JOIN LATERAL (SELECT e.total FROM valid e WHERE e.sid=f.sid AND e.ci=f.ci AND e.co=f.co
    AND e.party=f.party AND e.home=b.home AND b.home<>f.home AND e.action_type='property_view'
    AND e.seen >= price.seen AND e.seen < b.booked_at AND e.total>0 AND e.currency=price.currency
    ORDER BY e.seen DESC,e.id LIMIT 1) q ON true
), groups AS (
  SELECT period, k.section, k.label, count(*)::int AS sessions,
    count(*) FILTER (WHERE focal_total IS NOT NULL)::int AS priced,
    count(*) FILTER (WHERE booked_home=home)::int AS same_home,
    count(*) FILTER (WHERE booked_home<>home)::int AS other_home,
    count(*) FILTER (WHERE booked_home IS NULL)::int AS unlinked,
    count(*) FILTER (WHERE focal_total>alternative_total)::int AS cheaper_other,
    count(*) FILTER (WHERE checkout)::int AS checkouts,
    count(*) FILTER (WHERE checkout AND booked_home IS NULL)::int AS checkout_unlinked,
    count(*) FILTER (WHERE focal_total IS NOT NULL AND booked_home IS NOT NULL)::int AS priced_booked
  FROM outcomes CROSS JOIN LATERAL (VALUES ('all','All eligible'),
    ('stay',concat(home,' | ',ci,' to ',co,' | party ',party)),('channel',channel),('alternative',CASE WHEN focal_total>alternative_total THEN concat(home,' to ',booked_home,' | ',ci,' to ',co,' | party ',party) END)) k(section,label)
  WHERE k.label IS NOT NULL
  GROUP BY period,k.section,k.label
), ranked AS (
 SELECT *, row_number() OVER (PARTITION BY period,section ORDER BY sessions DESC,label) AS rank
 FROM groups
), recent_views AS (
 SELECT count(*)::int AS dated_views, count(v.id)::int AS eligible_views
 FROM scoped_events e LEFT JOIN valid v ON v.id=e.id
 WHERE e.seen >= $4::timestamptz-interval '14 days' AND e.seen < $4::timestamptz-interval '7 days'
 AND e.action_type='property_view'
), report AS (
 SELECT period,section,label,sessions,priced,same_home,other_home,unlinked,cheaper_other,checkouts,checkout_unlinked,priced_booked,rank
 FROM ranked WHERE rank <= 8
 UNION ALL SELECT 'current','all','All eligible',0,0,0,0,0,0,0,0,0,1
 WHERE NOT EXISTS (SELECT 1 FROM groups WHERE period='current' AND section='all')
)
SELECT report.*, same_home + other_home AS confirmed_collection_bookings,
 CASE WHEN section='all' AND sessions=0 THEN 'No eligible session-stays were observed. Actual booking outcomes are unknown.'
 WHEN section='all' THEN concat('Our collection confirmed ',same_home+other_home,
   ' bookings. ',same_home,' booked the first home. ',other_home,' booked another of our homes. ',
   CASE WHEN unlinked=0 THEN '0 outcomes are unknown.'
        ELSE concat('For ',unlinked, CASE WHEN unlinked=1 THEN ' session-stay' ELSE ' session-stays' END,' the outcome is unknown. Missing receipts cannot establish a lost booking.') END) END AS booking_outcome_statement,
 CASE WHEN period='current' AND section='all' THEN dated_views END AS dated_views,
 CASE WHEN period='current' AND section='all' THEN eligible_views END AS eligible_views
FROM report CROSS JOIN recent_views ORDER BY period,section,rank
```

## Independently observed stay requirements

```sql
WITH single_option AS (
  SELECT d.ask_id,d.check_in,d.check_out,d.guests,c.matched_count
  FROM mgr_insight_v_current_search_date_options d JOIN mgr_insight_v_current_searches c
    ON c.ask_id=d.ask_id AND c.collection_id=d.collection_id
  WHERE d.collection_slug=$1 AND d.environment='production' AND d.option_count=1
    AND d.check_in BETWEEN $2::date AND $2::date+6
    AND d.asked_at >= $3::timestamptz-interval '14 days' AND d.asked_at < $3::timestamptz-interval '7 days'
), intents AS (
  SELECT s.*, f.destination,f.requirements FROM single_option s
  LEFT JOIN LATERAL (SELECT string_agg(DISTINCT value, ', ' ORDER BY value) FILTER (WHERE kind='place') AS destination,
    string_agg(DISTINCT value, ', ' ORDER BY value) FILTER (WHERE kind='want' AND strength='required') AS requirements
    FROM mgr_insight_v_guest_ask_facets WHERE ask_id=s.ask_id AND collection_slug=$1) f ON true
)
SELECT check_in::text AS arrival,check_out::text AS departure,guests AS party,destination,requirements,
  count(*)::int AS requests,count(*) FILTER (WHERE matched_count=0)::int AS zero_matches,
  count(*) FILTER (WHERE matched_count IS NULL)::int AS unknown_matches
FROM intents GROUP BY check_in,check_out,guests,destination,requirements
ORDER BY zero_matches DESC,requests DESC,arrival,departure,party,destination,requirements LIMIT 8
```

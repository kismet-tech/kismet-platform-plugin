# Dated price coverage

After reading the data dictionary, call `run_readonly_sql` with the following query. Bind the selected collection slug, inclusive UTC start, and exclusive UTC end in that order. The two shopping tools can surface a property more than once. Report appearances as the unit. A zero denominator means there is no percentage for this window. A positive denominator with zero dated prices means 0%.

```sql
SELECT count(*)::int AS property_exposures,
       count(*) FILTER (WHERE check_in IS NOT NULL AND check_out > check_in AND total_amount IS NOT NULL AND currency IS NOT NULL)::int AS dated_price_exposures,
       round(100.0 * count(*) FILTER (WHERE check_in IS NOT NULL AND check_out > check_in AND total_amount IS NOT NULL AND currency IS NOT NULL) / nullif(count(*), 0), 1)::float8 AS dated_price_pct
FROM mgr_insight_v_quote_tokens
WHERE collection_slug = $1 AND created_at >= $2::timestamptz AND created_at < $3::timestamptz
  AND token_type = 'vrm_intent' AND source_tool IN ('discover-vrm', 'build-property-carousel')
```

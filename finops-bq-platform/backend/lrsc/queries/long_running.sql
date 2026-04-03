-- long_running.sql — Parameterized LRSC query
SELECT
  job_id,
  user_email,
  state                                              AS job_state,
  query                                              AS query_text,
  creation_time                                      AS start_time,
  end_time,
  TIMESTAMP_DIFF(
      COALESCE(end_time, CURRENT_TIMESTAMP()),
      creation_time, SECOND)                         AS elapsed_seconds,
  COALESCE(total_bytes_processed, 0)                 AS total_bytes_processed,
  COALESCE(total_slot_ms, 0)                         AS total_slot_ms,
  ROUND(COALESCE(total_bytes_processed,0)
        / POW(1024,4) * @price_per_tb, 6)            AS estimated_cost_usd,
  labels,
  error_result,
  referenced_tables
FROM `region-us`.INFORMATION_SCHEMA.JOBS
WHERE
  creation_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY)
  AND job_type = 'QUERY'
  AND statement_type != 'SCRIPT'
  AND statement_type IS NOT NULL
  AND TIMESTAMP_DIFF(
        COALESCE(end_time, CURRENT_TIMESTAMP()),
        creation_time, SECOND) >= @min_seconds
ORDER BY elapsed_seconds DESC
LIMIT 500

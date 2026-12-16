-- The only query the report needs from the warehouse. Everything else comes
-- straight from the tools through connectors.
SELECT lead_id, started_at, direction, agent_type, talk_seconds
FROM calls
WHERE started_at >= current_date - INTERVAL '60' DAY

-- Initialize PostgreSQL database extensions
-- Auto-run by pgvector image on first start

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Verify
SELECT extname, extversion FROM pg_extension ORDER BY extname;

-- Run this file while connected to a PostgreSQL maintenance database, usually postgres.
-- psql-specific \gexec makes the operation idempotent.
SELECT format('CREATE DATABASE %I', 'financial_analytics')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'financial_analytics')\gexec

-- ASC-Core Autonomous PostgreSQL Database Schema
CREATE TABLE IF NOT EXISTS asc_provenance_records (
    id SERIAL PRIMARY KEY,
    task_id VARCHAR(64) UNIQUE NOT NULL,
    function_name VARCHAR(128) NOT NULL,
    criticality_tier VARCHAR(8) NOT NULL,
    release_decision VARCHAR(32) NOT NULL,
    big_o_complexity VARCHAR(32),
    mutation_score_pct NUMERIC(5,2),
    record_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS asc_api_executions (
    id BIGSERIAL PRIMARY KEY,
    endpoint_name VARCHAR(128) NOT NULL,
    input_payload JSONB NOT NULL,
    output_result JSONB NOT NULL,
    execution_ms NUMERIC(10,3),
    executed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_exec_endpoint ON asc_api_executions(endpoint_name);

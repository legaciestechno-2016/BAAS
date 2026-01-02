-- LyntX Master Database Schema
-- This manages all tenant databases and metadata

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";

-- Users table (integrated with Clerk)
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    clerk_user_id VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    organization_name VARCHAR(255),
    tier VARCHAR(50) DEFAULT 'free',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Databases table
CREATE TABLE IF NOT EXISTS databases (
    database_id VARCHAR(255) PRIMARY KEY,
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    db_name VARCHAR(255) UNIQUE NOT NULL,
    db_user VARCHAR(255) UNIQUE NOT NULL,
    db_password_encrypted TEXT, -- Encrypted password
    region VARCHAR(50) NOT NULL,
    tier VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP
);

-- Database metrics table
CREATE TABLE IF NOT EXISTS database_metrics (
    metric_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    database_id VARCHAR(255) REFERENCES databases(database_id) ON DELETE CASCADE,
    connections INTEGER DEFAULT 0,
    queries_count BIGINT DEFAULT 0,
    storage_bytes BIGINT DEFAULT 0,
    cpu_percent DECIMAL(5,2) DEFAULT 0,
    memory_percent DECIMAL(5,2) DEFAULT 0,
    cache_hit_ratio DECIMAL(5,2) DEFAULT 0,
    measured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- API keys table
CREATE TABLE IF NOT EXISTS api_keys (
    key_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    key_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    permissions JSONB DEFAULT '["read", "write"]'::jsonb,
    last_used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

-- Billing table
CREATE TABLE IF NOT EXISTS billing (
    billing_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    stripe_customer_id VARCHAR(255),
    stripe_subscription_id VARCHAR(255),
    current_period_start TIMESTAMP,
    current_period_end TIMESTAMP,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Usage tracking table
CREATE TABLE IF NOT EXISTS usage_tracking (
    usage_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    database_id VARCHAR(255) REFERENCES databases(database_id) ON DELETE CASCADE,
    compute_hours DECIMAL(10,2) DEFAULT 0,
    storage_gb_hours DECIMAL(10,2) DEFAULT 0,
    data_transfer_gb DECIMAL(10,2) DEFAULT 0,
    vector_operations BIGINT DEFAULT 0,
    ai_queries BIGINT DEFAULT 0,
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Query logs table (for analytics)
CREATE TABLE IF NOT EXISTS query_logs (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    database_id VARCHAR(255) REFERENCES databases(database_id) ON DELETE CASCADE,
    query_type VARCHAR(50), -- 'sql', 'natural_language', 'vector_search'
    query_text TEXT,
    execution_time_ms INTEGER,
    rows_returned INTEGER,
    success BOOLEAN,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_databases_user_id ON databases(user_id);
CREATE INDEX idx_databases_status ON databases(status);
CREATE INDEX idx_metrics_database_id ON database_metrics(database_id);
CREATE INDEX idx_metrics_measured_at ON database_metrics(measured_at);
CREATE INDEX idx_usage_database_id ON usage_tracking(database_id);
CREATE INDEX idx_query_logs_database_id ON query_logs(database_id);
CREATE INDEX idx_query_logs_created_at ON query_logs(created_at);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_databases_updated_at BEFORE UPDATE ON databases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
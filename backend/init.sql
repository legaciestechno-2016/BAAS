-- LyntX Database Initialization Script
-- Creates the necessary schemas and extensions

-- Create supertokens database
CREATE DATABASE supertokens;

-- Connect to lyntx_master database
\c lyntx_master;

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS lyntx_system;
CREATE SCHEMA IF NOT EXISTS lyntx_tenants;

-- Create system tables
CREATE TABLE lyntx_system.organizations (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE lyntx_system.users (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE lyntx_system.databases (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    database_name VARCHAR(255) NOT NULL,
    database_id VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(255) NOT NULL,
    password_encrypted TEXT NOT NULL,
    host VARCHAR(255) NOT NULL,
    port INTEGER DEFAULT 5432,
    region VARCHAR(50) NOT NULL,
    tier VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'::jsonb,
    metrics JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE lyntx_system.database_metrics (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    database_id UUID REFERENCES lyntx_system.databases(id),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    connections INTEGER,
    queries_per_second NUMERIC,
    storage_used_bytes BIGINT,
    cpu_percent NUMERIC,
    memory_percent NUMERIC,
    metrics JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE lyntx_system.audit_logs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    user_id UUID REFERENCES lyntx_system.users(id),
    action VARCHAR(255) NOT NULL,
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    metadata JSONB DEFAULT '{}'::jsonb,
    timestamp TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE lyntx_system.api_keys (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    name VARCHAR(255) NOT NULL,
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    last_used TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    scopes TEXT[] DEFAULT ARRAY[]::TEXT[]
);

-- Create indexes
CREATE INDEX idx_databases_org_id ON lyntx_system.databases(organization_id);
CREATE INDEX idx_databases_status ON lyntx_system.databases(status);
CREATE INDEX idx_audit_logs_org_id ON lyntx_system.audit_logs(organization_id);
CREATE INDEX idx_audit_logs_timestamp ON lyntx_system.audit_logs(timestamp);
CREATE INDEX idx_database_metrics_timestamp ON lyntx_system.database_metrics(timestamp);

-- Create functions
CREATE OR REPLACE FUNCTION lyntx_system.update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create triggers
CREATE TRIGGER update_organizations_updated_at
    BEFORE UPDATE ON lyntx_system.organizations
    FOR EACH ROW
    EXECUTE FUNCTION lyntx_system.update_updated_at();

CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON lyntx_system.users
    FOR EACH ROW
    EXECUTE FUNCTION lyntx_system.update_updated_at();

CREATE TRIGGER update_databases_updated_at
    BEFORE UPDATE ON lyntx_system.databases
    FOR EACH ROW
    EXECUTE FUNCTION lyntx_system.update_updated_at();

-- Create AI query function placeholder
CREATE OR REPLACE FUNCTION lyntx_system.ai_query(
    prompt TEXT,
    database_id UUID DEFAULT NULL
)
RETURNS TABLE(result JSONB) AS $$
BEGIN
    -- This will be replaced with actual AI integration
    RETURN QUERY SELECT jsonb_build_object(
        'status', 'success',
        'query', prompt,
        'message', 'AI query processing will be implemented'
    );
END;
$$ LANGUAGE plpgsql;

-- Insert test organization and user
INSERT INTO lyntx_system.organizations (name, slug) 
VALUES ('Demo Organization', 'demo-org');

-- Grant permissions
GRANT USAGE ON SCHEMA lyntx_system TO lyntx_admin;
GRANT ALL ON ALL TABLES IN SCHEMA lyntx_system TO lyntx_admin;
GRANT ALL ON ALL SEQUENCES IN SCHEMA lyntx_system TO lyntx_admin;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA lyntx_system TO lyntx_admin;
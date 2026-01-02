-- LyntX Production Database Setup
-- Run this after connecting to AlloyDB

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS lyntx_system;
CREATE SCHEMA IF NOT EXISTS lyntx_tenants;

-- Create organizations table
CREATE TABLE IF NOT EXISTS lyntx_system.organizations (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create users table
CREATE TABLE IF NOT EXISTS lyntx_system.users (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create databases table for multi-tenancy
CREATE TABLE IF NOT EXISTS lyntx_system.databases (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    database_name VARCHAR(255) NOT NULL,
    database_id VARCHAR(255) UNIQUE NOT NULL,
    region VARCHAR(50) NOT NULL,
    tier VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    connection_string TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb
);

-- Create API keys table
CREATE TABLE IF NOT EXISTS lyntx_system.api_keys (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    organization_id UUID REFERENCES lyntx_system.organizations(id),
    name VARCHAR(255) NOT NULL,
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_used TIMESTAMPTZ
);

-- Create sample organization for testing
INSERT INTO lyntx_system.organizations (name, slug) 
VALUES ('Demo Organization', 'demo-org')
ON CONFLICT (slug) DO NOTHING;

-- Verify setup
SELECT 'LyntX Database Setup Complete!' as status;

-- Check extensions
SELECT extname, extversion FROM pg_extension WHERE extname IN ('vector', 'uuid-ossp', 'pgcrypto');

-- Check tables
SELECT table_schema, table_name 
FROM information_schema.tables 
WHERE table_schema = 'lyntx_system'
ORDER BY table_name;
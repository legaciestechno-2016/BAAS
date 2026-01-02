#!/bin/bash

# Connect to LyntX Production AlloyDB

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🚀 Connecting to LyntX Production Database${NC}"
echo "=========================================="

# Download proxy if not exists
if [ ! -f ./alloydb-auth-proxy ]; then
    echo -e "${YELLOW}Downloading AlloyDB Auth Proxy...${NC}"
    curl -o alloydb-auth-proxy https://storage.googleapis.com/alloydb-auth-proxy/v1.11.1/alloydb-auth-proxy.darwin.arm64
    chmod +x alloydb-auth-proxy
    echo -e "${GREEN}✅ Proxy downloaded${NC}"
fi

# Use port 5433 to avoid conflict with local PostgreSQL
PORT=5433

echo ""
echo -e "${YELLOW}Starting proxy on port ${PORT}...${NC}"
echo "This will keep running. Open a new terminal to connect."
echo ""

./alloydb-auth-proxy \
    'projects/bright-voltage-473106-k0/locations/asia-south1/clusters/lyntx-cluster-prod/instances/lyntx-primary' \
    --port ${PORT}

# This script will keep running. In another terminal, connect with:
# psql 'postgresql://postgres:LyntX2026Prod!@localhost:5433/postgres'
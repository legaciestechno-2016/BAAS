#!/bin/bash

# Restart AlloyDB Auth Proxy with proper settings

# Kill any existing proxy
pkill -f alloydb-auth-proxy

echo "Killed existing proxy processes"
sleep 2

# Start fresh with verbose logging
echo "Starting AlloyDB Auth Proxy on port 5433..."
echo ""

./alloydb-auth-proxy \
    "projects/bright-voltage-473106-k0/locations/asia-south1/clusters/lyntx-cluster-prod/instances/lyntx-primary" \
    --address 0.0.0.0 \
    --port 5433
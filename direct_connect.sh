#!/bin/bash

# Direct connection to AlloyDB using Cloud SQL Proxy

echo "Setting up direct connection to AlloyDB..."

# First, ensure we have proper authentication
echo "Checking authentication..."
if gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q "@"; then
    echo "✅ Authenticated as: $(gcloud auth list --filter=status:ACTIVE --format='value(account)')"
else
    echo "❌ Not authenticated. Please run: gcloud auth login"
    exit 1
fi

# Set the project
gcloud config set project bright-voltage-473106-k0

# Download Cloud SQL Proxy if not exists (alternative to AlloyDB Auth Proxy)
if [ ! -f ./cloud_sql_proxy ]; then
    echo "Downloading Cloud SQL Proxy..."
    curl -o cloud_sql_proxy https://dl.google.com/cloudsql/cloud_sql_proxy.darwin.arm64
    chmod +x cloud_sql_proxy
fi

# Alternative: Use gcloud to create an SSH tunnel to a VM in the same VPC
echo ""
echo "Since AlloyDB requires VPC access, you have these options:"
echo ""
echo "Option 1: Create a Compute Engine VM as a bastion host"
echo "Option 2: Use Cloud Run with a connector"
echo "Option 3: Use the AlloyDB Studio in the Console"
echo ""
echo "For now, let's use the simplest option - AlloyDB Studio:"
echo ""
echo "🌐 Open this link in your browser:"
echo "https://console.cloud.google.com/alloydb/clusters/lyntx-cluster-prod/instances/lyntx-primary/databases?project=bright-voltage-473106-k0"
echo ""
echo "Click on 'Connect' or 'AlloyDB Studio' to access your database directly in the browser."
echo ""
echo "Your credentials:"
echo "Username: postgres"
echo "Password: LyntX2026Prod!"
echo "Database: postgres"
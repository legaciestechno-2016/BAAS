# Google Cloud Setup Guide for LyntX

## Current Status
✅ AlloyDB API is enabled
❌ Permission errors when connecting

## Steps to Fix:

### 1. Enable Required APIs
Go to [APIs & Services](https://console.cloud.google.com/apis/library) and enable:
- ✅ AlloyDB API (already enabled)
- ❌ Cloud Resource Manager API
- ❌ Service Networking API
- ❌ Compute Engine API

### 2. Set up Service Account Permissions
```bash
# Get current project ID
gcloud config get-value project

# Create service account if not exists
gcloud iam service-accounts create lyntx-service \
  --display-name="LyntX Service Account"

# Grant necessary roles
gcloud projects add-iam-policy-binding gen-lang-client-0668638875 \
  --member="serviceAccount:lyntx-service@gen-lang-client-0668638875.iam.gserviceaccount.com" \
  --role="roles/alloydb.admin"

gcloud projects add-iam-policy-binding gen-lang-client-0668638875 \
  --member="serviceAccount:lyntx-service@gen-lang-client-0668638875.iam.gserviceaccount.com" \
  --role="roles/alloydb.client"

gcloud projects add-iam-policy-binding gen-lang-client-0668638875 \
  --member="serviceAccount:lyntx-service@gen-lang-client-0668638875.iam.gserviceaccount.com" \
  --role="roles/compute.networkAdmin"
```

### 3. Check AlloyDB Cluster Status
```bash
# List clusters
gcloud alloydb clusters list --region=asia-south1

# Describe cluster
gcloud alloydb clusters describe lyntx-cluster \
  --region=asia-south1

# List instances
gcloud alloydb instances list \
  --cluster=lyntx-cluster \
  --region=asia-south1
```

### 4. Fix Application Default Credentials
```bash
# Re-authenticate
gcloud auth application-default login

# Set project
gcloud config set project gen-lang-client-0668638875
```

### 5. Verify AlloyDB Connection
```bash
# Test connection through proxy
psql -h 127.0.0.1 -p 5433 -U postgres -d postgres
```

## Alternative: Use Local PostgreSQL for Development

If Google Cloud issues persist, set up local PostgreSQL:

```bash
# Install PostgreSQL
brew install postgresql@15

# Start PostgreSQL
brew services start postgresql@15

# Create a superuser
createuser -s postgres

# Test connection
psql -U postgres -d postgres -c "SELECT version();"
```

## Quick Fix Script
```bash
#!/bin/bash

# Enable required APIs
gcloud services enable alloydb.googleapis.com
gcloud services enable cloudresourcemanager.googleapis.com
gcloud services enable servicenetworking.googleapis.com
gcloud services enable compute.googleapis.com

# Create service account
gcloud iam service-accounts create lyntx-service \
  --display-name="LyntX Service Account" 2>/dev/null || true

# Grant permissions
PROJECT_ID=$(gcloud config get-value project)
SERVICE_ACCOUNT="lyntx-service@${PROJECT_ID}.iam.gserviceaccount.com"

for role in alloydb.admin alloydb.client compute.networkAdmin; do
  gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:${SERVICE_ACCOUNT}" \
    --role="roles/${role}"
done

# Create key file
gcloud iam service-accounts keys create ~/lyntx-key.json \
  --iam-account=${SERVICE_ACCOUNT}

# Set environment variable
export GOOGLE_APPLICATION_CREDENTIALS=~/lyntx-key.json

echo "Setup complete! Now restart the AlloyDB proxy."
```
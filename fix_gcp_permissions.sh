#!/bin/bash

echo "🔧 Fixing Google Cloud Permissions for LyntX..."

# Enable required APIs
echo "📦 Enabling required APIs..."
gcloud services enable alloydb.googleapis.com
gcloud services enable cloudresourcemanager.googleapis.com
gcloud services enable servicenetworking.googleapis.com
gcloud services enable compute.googleapis.com

# Get project ID
PROJECT_ID="gen-lang-client-0668638875"
echo "📋 Using project: $PROJECT_ID"

# Re-authenticate
echo "🔑 Setting up authentication..."
gcloud auth application-default login

# Grant your user account the necessary permissions
USER_EMAIL=$(gcloud config get-value account)
echo "👤 Granting permissions to: $USER_EMAIL"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="user:${USER_EMAIL}" \
  --role="roles/alloydb.admin"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="user:${USER_EMAIL}" \
  --role="roles/alloydb.client"

echo "✅ Permissions fixed! Now let's restart the proxy..."

# Kill existing proxy
pkill -f alloydb-auth-proxy

# Restart proxy
./alloydb-auth-proxy \
  "projects/$PROJECT_ID/locations/asia-south1/clusters/lyntx-cluster/instances/lyntx-primary" \
  --address 127.0.0.1 \
  --port 5433 &

echo "🚀 AlloyDB proxy restarted!"
echo "Test connection with: psql -h 127.0.0.1 -p 5433 -U postgres"
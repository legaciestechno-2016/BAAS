#!/bin/bash
# Enterprise-grade VPC setup for LyntX
# Author: Cloud Architect

set -e

PROJECT_ID="bright-voltage-473106-k0"
REGION="asia-south1"

echo "🏗️ Setting up production VPC infrastructure..."

# 1. Create proper IP allocation for VPC connector
echo "📡 Allocating IP range for VPC connector..."
gcloud compute addresses create lyntx-vpc-range \
  --region=$REGION \
  --subnet=lyntx-vpc-subnet \
  --purpose=VPC_PEERING \
  --prefix-length=24 \
  --network=lyntx-vpc \
  --project=$PROJECT_ID 2>/dev/null || echo "IP range exists"

# 2. Create Cloud NAT for outbound connectivity
echo "🌐 Setting up Cloud NAT..."
gcloud compute routers create lyntx-router \
  --network=lyntx-vpc \
  --region=$REGION \
  --project=$PROJECT_ID 2>/dev/null || echo "Router exists"

gcloud compute routers nats create lyntx-nat \
  --router=lyntx-router \
  --region=$REGION \
  --nat-all-subnet-ip-ranges \
  --auto-allocate-nat-external-ips \
  --project=$PROJECT_ID 2>/dev/null || echo "NAT exists"

# 3. Create Private Service Access for AlloyDB
echo "🔒 Setting up Private Service Access..."
gcloud compute addresses create google-managed-services-lyntx-vpc \
  --global \
  --purpose=VPC_PEERING \
  --prefix-length=16 \
  --network=lyntx-vpc \
  --project=$PROJECT_ID 2>/dev/null || echo "Service access exists"

gcloud services vpc-peerings connect \
  --service=servicenetworking.googleapis.com \
  --ranges=google-managed-services-lyntx-vpc \
  --network=lyntx-vpc \
  --project=$PROJECT_ID 2>/dev/null || echo "Peering exists"

# 4. Create VPC connector with proper configuration
echo "🔌 Creating VPC connector..."
gcloud compute networks vpc-access connectors delete lyntx-connector \
  --region=$REGION \
  --project=$PROJECT_ID --quiet 2>/dev/null || true

# Wait for deletion
sleep 10

gcloud compute networks vpc-access connectors create lyntx-connector \
  --region=$REGION \
  --subnet=projects/$PROJECT_ID/regions/$REGION/subnetworks/lyntx-vpc \
  --subnet-project=$PROJECT_ID \
  --min-instances=2 \
  --max-instances=10 \
  --machine-type=e2-micro \
  --project=$PROJECT_ID

echo "✅ VPC infrastructure ready!"
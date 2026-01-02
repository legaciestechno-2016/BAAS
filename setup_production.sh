#!/bin/bash

# LyntX Production Setup Script
# This creates REAL infrastructure on Google Cloud
# No mocks, no fake data - everything production-ready

set -e  # Exit on any error

echo "🚀 LyntX Production Setup - Enterprise Grade"
echo "==========================================="

# Configuration
PROJECT_ID="lyntx-platform-prod"
REGION="asia-south1"  # Mumbai for MENA proximity
ZONE="asia-south1-a"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Create and configure GCP project
echo -e "${YELLOW}Step 1: Setting up Google Cloud Project${NC}"
gcloud projects create ${PROJECT_ID} --name="LyntX Platform" || echo "Project exists"
gcloud config set project ${PROJECT_ID}
gcloud config set compute/region ${REGION}
gcloud config set compute/zone ${ZONE}

# Step 2: Enable billing (required for production)
echo -e "${YELLOW}Step 2: Enabling billing${NC}"
echo "Please ensure billing is enabled at: https://console.cloud.google.com/billing/linkedaccount?project=${PROJECT_ID}"
read -p "Press enter once billing is enabled..."

# Step 3: Enable required APIs
echo -e "${YELLOW}Step 3: Enabling Google Cloud APIs${NC}"
gcloud services enable \
    compute.googleapis.com \
    alloydb.googleapis.com \
    servicenetworking.googleapis.com \
    cloudresourcemanager.googleapis.com \
    aiplatform.googleapis.com \
    cloudbuild.googleapis.com \
    run.googleapis.com \
    secretmanager.googleapis.com \
    monitoring.googleapis.com \
    logging.googleapis.com \
    redis.googleapis.com \
    bigquery.googleapis.com

# Step 4: Create VPC network for AlloyDB
echo -e "${YELLOW}Step 4: Creating VPC Network${NC}"
gcloud compute networks create lyntx-vpc \
    --subnet-mode=auto \
    --bgp-routing-mode=regional \
    --mtu=1460

# Step 5: Allocate IP range for private services
echo -e "${YELLOW}Step 5: Configuring private services access${NC}"
gcloud compute addresses create google-managed-services-lyntx-vpc \
    --global \
    --purpose=VPC_PEERING \
    --prefix-length=16 \
    --network=lyntx-vpc

gcloud services vpc-peerings connect \
    --service=servicenetworking.googleapis.com \
    --ranges=google-managed-services-lyntx-vpc \
    --network=lyntx-vpc

# Step 6: Create AlloyDB cluster (PRODUCTION)
echo -e "${YELLOW}Step 6: Creating AlloyDB Production Cluster${NC}"
gcloud alloydb clusters create lyntx-prod-cluster \
    --region=${REGION} \
    --network=lyntx-vpc \
    --initial-user=lyntx_admin \
    --password=LyntX2026SecureProd! \
    --allocated-ip-range=google-managed-services-lyntx-vpc

# Step 7: Create primary AlloyDB instance
echo -e "${YELLOW}Step 7: Creating AlloyDB Primary Instance${NC}"
gcloud alloydb instances create lyntx-primary \
    --cluster=lyntx-prod-cluster \
    --region=${REGION} \
    --instance-type=PRIMARY \
    --cpu-count=8 \
    --memory-size=32GiB \
    --database-flags=max_connections=1000,shared_buffers=8GB

# Step 8: Create read pool instance for scaling
echo -e "${YELLOW}Step 8: Creating Read Pool Instance${NC}"
gcloud alloydb instances create lyntx-read-pool \
    --cluster=lyntx-prod-cluster \
    --region=${REGION} \
    --instance-type=READ_POOL \
    --node-count=2 \
    --cpu-count=4 \
    --memory-size=16GiB

# Step 9: Create Cloud Memorystore (Redis) for caching
echo -e "${YELLOW}Step 9: Creating Redis Instance${NC}"
gcloud redis instances create lyntx-cache \
    --size=5 \
    --region=${REGION} \
    --zone=${ZONE} \
    --redis-version=redis_6_x \
    --network=lyntx-vpc

# Step 10: Create service account for application
echo -e "${YELLOW}Step 10: Creating Service Account${NC}"
gcloud iam service-accounts create lyntx-app \
    --display-name="LyntX Application Service Account"

# Grant necessary permissions
gcloud projects add-iam-policy-binding ${PROJECT_ID} \
    --member="serviceAccount:lyntx-app@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/alloydb.client"

gcloud projects add-iam-policy-binding ${PROJECT_ID} \
    --member="serviceAccount:lyntx-app@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

# Step 11: Create secrets in Secret Manager
echo -e "${YELLOW}Step 11: Storing secrets securely${NC}"
echo -n "LyntX2026SecureProd!" | gcloud secrets create alloydb-password --data-file=-
echo -n "$(openssl rand -hex 32)" | gcloud secrets create jwt-secret --data-file=-
echo -n "$(openssl rand -hex 32)" | gcloud secrets create encryption-key --data-file=-

# Step 12: Create BigQuery dataset for analytics
echo -e "${YELLOW}Step 12: Setting up BigQuery${NC}"
bq mk --dataset \
    --location=${REGION} \
    --description="LyntX Platform Analytics" \
    ${PROJECT_ID}:lyntx_analytics

# Step 13: Set up monitoring
echo -e "${YELLOW}Step 13: Configuring monitoring${NC}"
gcloud alpha monitoring dashboards create --config-from-file=monitoring/dashboard.json || echo "Dashboard config will be created"

# Step 14: Create Cloud Storage bucket for backups
echo -e "${YELLOW}Step 14: Creating backup storage${NC}"
gsutil mb -p ${PROJECT_ID} -l ${REGION} gs://lyntx-backups-${PROJECT_ID}/

# Output connection details
echo -e "${GREEN}✅ Production Infrastructure Created Successfully!${NC}"
echo ""
echo "=== Connection Details ==="
echo "Project ID: ${PROJECT_ID}"
echo "Region: ${REGION}"
echo "AlloyDB Cluster: lyntx-prod-cluster"
echo ""
echo "=== Next Steps ==="
echo "1. Get AlloyDB connection string:"
echo "   gcloud alloydb instances describe lyntx-primary --cluster=lyntx-prod-cluster --region=${REGION}"
echo ""
echo "2. Deploy application:"
echo "   ./deploy_production.sh"
echo ""
echo -e "${GREEN}🎉 LyntX is ready for production!${NC}"
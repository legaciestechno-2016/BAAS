#!/bin/bash

# LyntX AlloyDB Production Deployment
# Creates production database infrastructure

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Load configuration
if [ -f .env.production ]; then
    source .env.production
else
    echo -e "${RED}Error: .env.production not found. Run ./use_existing_project.sh first${NC}"
    exit 1
fi

echo -e "${BLUE}🚀 LyntX AlloyDB Deployment${NC}"
echo "=============================="
echo ""
echo "Project: ${GCP_PROJECT_ID}"
echo "Region: ${GCP_REGION}"
echo ""

# Check if billing is enabled
BILLING_ENABLED=$(gcloud beta billing projects describe ${GCP_PROJECT_ID} --format="value(billingEnabled)" 2>/dev/null || echo "false")

if [ "$BILLING_ENABLED" != "True" ]; then
    echo -e "${RED}❌ Billing is not enabled. AlloyDB requires billing.${NC}"
    echo "Enable billing at: https://console.cloud.google.com/billing/linkedaccount?project=${GCP_PROJECT_ID}"
    exit 1
fi

# Step 1: Check/Create VPC
echo -e "${YELLOW}Step 1: VPC Network Setup${NC}"
if gcloud compute networks describe lyntx-vpc --project=${GCP_PROJECT_ID} &>/dev/null; then
    echo "✅ VPC exists"
else
    echo "Creating VPC..."
    gcloud compute networks create lyntx-vpc \
        --subnet-mode=auto \
        --bgp-routing-mode=regional \
        --project=${GCP_PROJECT_ID}
fi

# Step 2: Allocate IP range for private services
echo -e "${YELLOW}Step 2: Private Services Access${NC}"
if gcloud compute addresses describe google-managed-services-lyntx-vpc --global --project=${GCP_PROJECT_ID} &>/dev/null; then
    echo "✅ IP range already allocated"
else
    echo "Allocating IP range..."
    gcloud compute addresses create google-managed-services-lyntx-vpc \
        --global \
        --purpose=VPC_PEERING \
        --prefix-length=16 \
        --network=lyntx-vpc \
        --project=${GCP_PROJECT_ID}
    
    gcloud services vpc-peerings connect \
        --service=servicenetworking.googleapis.com \
        --ranges=google-managed-services-lyntx-vpc \
        --network=lyntx-vpc \
        --project=${GCP_PROJECT_ID}
fi

# Step 3: Create AlloyDB cluster
echo -e "${YELLOW}Step 3: Creating AlloyDB Cluster${NC}"
CLUSTER_NAME="lyntx-cluster-prod"
DB_PASSWORD="LyntX2026Prod!"  # Change this in production!

if gcloud alloydb clusters describe ${CLUSTER_NAME} --region=${GCP_REGION} --project=${GCP_PROJECT_ID} &>/dev/null; then
    echo "✅ Cluster already exists"
else
    echo "Creating AlloyDB cluster (this takes 10-15 minutes)..."
    gcloud alloydb clusters create ${CLUSTER_NAME} \
        --password=${DB_PASSWORD} \
        --region=${GCP_REGION} \
        --network=lyntx-vpc \
        --project=${GCP_PROJECT_ID}
    echo "✅ Cluster created"
fi

# Step 4: Create primary instance
echo -e "${YELLOW}Step 4: Creating Primary Instance${NC}"
INSTANCE_NAME="lyntx-primary"

if gcloud alloydb instances describe ${INSTANCE_NAME} --cluster=${CLUSTER_NAME} --region=${GCP_REGION} --project=${GCP_PROJECT_ID} &>/dev/null; then
    echo "✅ Instance already exists"
else
    echo "Creating primary instance..."
    gcloud alloydb instances create ${INSTANCE_NAME} \
        --cluster=${CLUSTER_NAME} \
        --region=${GCP_REGION} \
        --instance-type=PRIMARY \
        --cpu-count=2 \
        --project=${GCP_PROJECT_ID}
    echo "✅ Instance created"
fi

# Note: The default user 'postgres' is created with the password specified during cluster creation

# Step 5: Get connection details
echo -e "${YELLOW}Step 5: Getting Connection Details${NC}"

# Get instance IP
INSTANCE_IP=$(gcloud alloydb instances describe ${INSTANCE_NAME} \
    --cluster=${CLUSTER_NAME} \
    --region=${GCP_REGION} \
    --project=${GCP_PROJECT_ID} \
    --format="value(ipAddress)")

# Step 6: Create Cloud Run service for API
echo -e "${YELLOW}Step 6: Deploying API to Cloud Run${NC}"

# Build the backend container
echo "Building container..."
cd backend
gcloud builds submit --tag gcr.io/${GCP_PROJECT_ID}/lyntx-api --project=${GCP_PROJECT_ID} .

# Deploy to Cloud Run with VPC connector
echo "Deploying to Cloud Run..."
gcloud run deploy lyntx-api \
    --image gcr.io/${GCP_PROJECT_ID}/lyntx-api \
    --platform managed \
    --region ${GCP_REGION} \
    --allow-unauthenticated \
    --set-env-vars="DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@${INSTANCE_IP}:5432/postgres" \
    --set-env-vars="ENVIRONMENT=production" \
    --project=${GCP_PROJECT_ID}

# Get Cloud Run URL
SERVICE_URL=$(gcloud run services describe lyntx-api \
    --region=${GCP_REGION} \
    --project=${GCP_PROJECT_ID} \
    --format="value(status.url)")

cd ..

# Summary
echo ""
echo -e "${GREEN}=========================================="
echo "✅ ALLOYDB DEPLOYMENT COMPLETE!"
echo "=========================================="
echo ""
echo "Cluster: ${CLUSTER_NAME}"
echo "Instance: ${INSTANCE_NAME}"
echo "IP Address: ${INSTANCE_IP}"
echo "Database: postgres"
echo "Username: postgres"
echo "Password: ${DB_PASSWORD}"
echo ""
echo "API URL: ${SERVICE_URL}"
echo "API Docs: ${SERVICE_URL}/docs"
echo ""
echo "Connection String:"
echo "postgresql://postgres:${DB_PASSWORD}@${INSTANCE_IP}:5432/postgres"
echo ""
echo "⚠️  IMPORTANT:"
echo "1. Change the password in production"
echo "2. Set up VPC connector for Cloud Run to access AlloyDB"
echo "3. Configure firewall rules as needed"
echo ""
echo "View in Console:"
echo "https://console.cloud.google.com/alloydb/clusters/${CLUSTER_NAME}/overview?project=${GCP_PROJECT_ID}"
echo "==========================================${NC}"

# Save production configuration
cat > .env.production.alloydb << EOF
ALLOYDB_CLUSTER=${CLUSTER_NAME}
ALLOYDB_INSTANCE=${INSTANCE_NAME}
ALLOYDB_IP=${INSTANCE_IP}
ALLOYDB_USER=postgres
ALLOYDB_PASSWORD=${DB_PASSWORD}
DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@${INSTANCE_IP}:5432/postgres
API_URL=${SERVICE_URL}
EOF

echo ""
echo -e "${YELLOW}AlloyDB configuration saved to .env.production.alloydb${NC}"
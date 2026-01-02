#!/bin/bash

# LyntX Production Initialization
# This prepares your environment for production deployment

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
PROJECT_ID="lyntx-platform-prod"
REGION="asia-south1"
ZONE="asia-south1-a"

echo -e "${BLUE}🚀 LyntX Production Setup - Step by Step${NC}"
echo "=========================================="
echo ""

# Step 1: Authentication
echo -e "${YELLOW}Step 1: Google Cloud Authentication${NC}"
echo "Please follow these steps:"
echo "1. Run this command in your terminal:"
echo -e "${GREEN}   gcloud auth login${NC}"
echo "2. A browser will open - sign in with your Google account"
echo "3. Grant the requested permissions"
echo ""
read -p "Press enter after you've completed authentication..."

# Verify authentication
echo -e "${YELLOW}Verifying authentication...${NC}"
if gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q "@"; then
    ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)")
    echo -e "${GREEN}✅ Authenticated as: $ACCOUNT${NC}"
else
    echo -e "${RED}❌ Authentication failed. Please run 'gcloud auth login' manually${NC}"
    exit 1
fi

# Step 2: Create or select project
echo ""
echo -e "${YELLOW}Step 2: Project Setup${NC}"
echo "Creating new project: ${PROJECT_ID}"

# Check if project exists
if gcloud projects describe ${PROJECT_ID} &>/dev/null; then
    echo -e "${YELLOW}Project ${PROJECT_ID} already exists. Using existing project.${NC}"
else
    echo "Creating new project..."
    gcloud projects create ${PROJECT_ID} --name="LyntX Platform Production"
    echo -e "${GREEN}✅ Project created successfully${NC}"
fi

# Set as active project
gcloud config set project ${PROJECT_ID}
gcloud config set compute/region ${REGION}
gcloud config set compute/zone ${ZONE}
echo -e "${GREEN}✅ Project configured${NC}"

# Step 3: Enable billing
echo ""
echo -e "${YELLOW}Step 3: Enable Billing${NC}"
echo -e "${RED}IMPORTANT: You must enable billing for production resources!${NC}"
echo ""
echo "Please do the following:"
echo "1. Open this link in your browser:"
echo -e "${BLUE}   https://console.cloud.google.com/billing/linkedaccount?project=${PROJECT_ID}${NC}"
echo "2. Link a billing account to the project"
echo "3. Come back here when done"
echo ""
read -p "Press enter once billing is enabled..."

# Step 4: Enable APIs
echo ""
echo -e "${YELLOW}Step 4: Enabling Required APIs${NC}"
echo "This will take a few minutes..."

gcloud services enable compute.googleapis.com --project=${PROJECT_ID}
echo "✅ Compute Engine enabled"

gcloud services enable alloydb.googleapis.com --project=${PROJECT_ID}
echo "✅ AlloyDB enabled"

gcloud services enable servicenetworking.googleapis.com --project=${PROJECT_ID}
echo "✅ Service Networking enabled"

gcloud services enable cloudresourcemanager.googleapis.com --project=${PROJECT_ID}
echo "✅ Resource Manager enabled"

gcloud services enable aiplatform.googleapis.com --project=${PROJECT_ID}
echo "✅ Vertex AI enabled"

gcloud services enable cloudbuild.googleapis.com --project=${PROJECT_ID}
echo "✅ Cloud Build enabled"

gcloud services enable run.googleapis.com --project=${PROJECT_ID}
echo "✅ Cloud Run enabled"

gcloud services enable secretmanager.googleapis.com --project=${PROJECT_ID}
echo "✅ Secret Manager enabled"

gcloud services enable monitoring.googleapis.com --project=${PROJECT_ID}
echo "✅ Monitoring enabled"

gcloud services enable logging.googleapis.com --project=${PROJECT_ID}
echo "✅ Logging enabled"

gcloud services enable redis.googleapis.com --project=${PROJECT_ID}
echo "✅ Redis enabled"

gcloud services enable bigquery.googleapis.com --project=${PROJECT_ID}
echo "✅ BigQuery enabled"

echo -e "${GREEN}✅ All APIs enabled successfully!${NC}"

# Step 5: Create minimal infrastructure for testing
echo ""
echo -e "${YELLOW}Step 5: Creating Test Infrastructure${NC}"

# Create VPC network
echo "Creating VPC network..."
gcloud compute networks create lyntx-vpc \
    --subnet-mode=auto \
    --bgp-routing-mode=regional \
    --mtu=1460 \
    --project=${PROJECT_ID} || echo "VPC already exists"

echo -e "${GREEN}✅ VPC network ready${NC}"

# Summary
echo ""
echo -e "${GREEN}=========================================="
echo "✅ PRODUCTION ENVIRONMENT READY!"
echo "=========================================="
echo ""
echo "Project ID: ${PROJECT_ID}"
echo "Region: ${REGION}"
echo "Account: ${ACCOUNT}"
echo ""
echo "Next Steps:"
echo "1. Run: ./setup_production.sh"
echo "   This will create all production resources"
echo ""
echo "2. Check the console:"
echo "   https://console.cloud.google.com/home/dashboard?project=${PROJECT_ID}"
echo ""
echo "LyntX is ready for production deployment! 🚀"
echo "==========================================${NC}"
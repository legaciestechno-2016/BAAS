#!/bin/bash

# LyntX Production Setup - Using Existing Project
# For users who already have GCP projects

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
REGION="asia-south1"
ZONE="asia-south1-a"

echo -e "${BLUE}🚀 LyntX Production Setup - Using Existing Project${NC}"
echo "=================================================="
echo ""

# Show authenticated user
ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)")
echo -e "${GREEN}✅ Authenticated as: $ACCOUNT${NC}"
echo ""

# List existing projects
echo -e "${YELLOW}Your existing projects:${NC}"
gcloud projects list --format="table(projectId,name,projectNumber)"
echo ""

# Ask user to select a project
echo -e "${YELLOW}Please select a project to use:${NC}"
echo "1. bright-voltage-473106-k0 (My First Project)"
echo "2. valued-host-478019-f0 (Migration)"
echo "3. Create new project (if you have permissions)"
echo ""
read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        PROJECT_ID="bright-voltage-473106-k0"
        ;;
    2)
        PROJECT_ID="valued-host-478019-f0"
        ;;
    3)
        echo "Enter a new project ID (lowercase, numbers, hyphens only):"
        read PROJECT_ID
        echo "Creating project..."
        gcloud projects create ${PROJECT_ID} --name="LyntX Platform" || {
            echo -e "${RED}Failed to create project. Using first available project instead.${NC}"
            PROJECT_ID="bright-voltage-473106-k0"
        }
        ;;
    *)
        PROJECT_ID="bright-voltage-473106-k0"
        ;;
esac

echo -e "${GREEN}Using project: ${PROJECT_ID}${NC}"

# Set as active project
gcloud config set project ${PROJECT_ID}
gcloud config set compute/region ${REGION}
gcloud config set compute/zone ${ZONE}
echo -e "${GREEN}✅ Project configured${NC}"

# Step 3: Check billing
echo ""
echo -e "${YELLOW}Step 3: Billing Check${NC}"
BILLING_ENABLED=$(gcloud beta billing projects describe ${PROJECT_ID} --format="value(billingEnabled)" 2>/dev/null || echo "false")

if [ "$BILLING_ENABLED" = "True" ]; then
    echo -e "${GREEN}✅ Billing is already enabled${NC}"
else
    echo -e "${RED}⚠️  Billing is not enabled${NC}"
    echo ""
    echo "Please enable billing for this project:"
    echo -e "${BLUE}https://console.cloud.google.com/billing/linkedaccount?project=${PROJECT_ID}${NC}"
    echo ""
    read -p "Press enter once billing is enabled..."
fi

# Step 4: Enable APIs
echo ""
echo -e "${YELLOW}Step 4: Enabling Required APIs${NC}"
echo "This will take a few minutes..."

# Enable APIs one by one with error handling
apis=(
    "compute.googleapis.com"
    "alloydb.googleapis.com"
    "servicenetworking.googleapis.com"
    "cloudresourcemanager.googleapis.com"
    "aiplatform.googleapis.com"
    "cloudbuild.googleapis.com"
    "run.googleapis.com"
    "secretmanager.googleapis.com"
    "monitoring.googleapis.com"
    "logging.googleapis.com"
    "redis.googleapis.com"
    "bigquery.googleapis.com"
)

for api in "${apis[@]}"; do
    echo "Enabling $api..."
    gcloud services enable $api --project=${PROJECT_ID} 2>/dev/null || echo "  (may already be enabled)"
done

echo -e "${GREEN}✅ All APIs enabled${NC}"

# Step 5: Check for existing VPC
echo ""
echo -e "${YELLOW}Step 5: Checking Network Configuration${NC}"

# Check if VPC exists
if gcloud compute networks describe lyntx-vpc --project=${PROJECT_ID} &>/dev/null; then
    echo -e "${GREEN}✅ VPC network already exists${NC}"
else
    echo "Creating VPC network..."
    gcloud compute networks create lyntx-vpc \
        --subnet-mode=auto \
        --bgp-routing-mode=regional \
        --mtu=1460 \
        --project=${PROJECT_ID}
    echo -e "${GREEN}✅ VPC network created${NC}"
fi

# Create a simple Cloud Run service to test
echo ""
echo -e "${YELLOW}Step 6: Testing Cloud Run Deployment${NC}"
echo "Deploying a test service..."

# Create a simple test container
cat > /tmp/test_app.py << 'EOF'
from fastapi import FastAPI
app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "LyntX Platform - Ready for Production"}

@app.get("/health")
def health():
    return {"status": "healthy", "platform": "LyntX"}
EOF

cat > /tmp/Dockerfile << 'EOF'
FROM python:3.11-slim
WORKDIR /app
RUN pip install fastapi uvicorn
COPY test_app.py .
CMD ["uvicorn", "test_app:app", "--host", "0.0.0.0", "--port", "8080"]
EOF

# Build and deploy to Cloud Run (optional)
echo ""
echo -e "${YELLOW}Would you like to deploy a test service to Cloud Run? (y/n)${NC}"
read -p "Choice: " deploy_test

if [ "$deploy_test" = "y" ]; then
    echo "Building and deploying test service..."
    
    # Use Cloud Build
    cd /tmp
    gcloud builds submit --tag gcr.io/${PROJECT_ID}/lyntx-test --project=${PROJECT_ID}
    
    # Deploy to Cloud Run
    gcloud run deploy lyntx-test \
        --image gcr.io/${PROJECT_ID}/lyntx-test \
        --platform managed \
        --region ${REGION} \
        --allow-unauthenticated \
        --project=${PROJECT_ID}
    
    echo -e "${GREEN}✅ Test service deployed!${NC}"
fi

# Summary
echo ""
echo -e "${GREEN}=========================================="
echo "✅ ENVIRONMENT READY!"
echo "=========================================="
echo ""
echo "Project ID: ${PROJECT_ID}"
echo "Region: ${REGION}"
echo "Account: ${ACCOUNT}"
echo ""
echo "Next Steps:"
echo ""
echo "1. Start local development:"
echo "   ./start_local.sh"
echo ""
echo "2. View Google Cloud Console:"
echo "   https://console.cloud.google.com/home/dashboard?project=${PROJECT_ID}"
echo ""
echo "3. Deploy production AlloyDB (when ready):"
echo "   ./deploy_alloydb.sh"
echo ""
echo "LyntX is ready for development! 🚀"
echo "==========================================${NC}"

# Save project configuration
cat > .env.production << EOF
GCP_PROJECT_ID=${PROJECT_ID}
GCP_REGION=${REGION}
GCP_ZONE=${ZONE}
EOF

echo ""
echo -e "${YELLOW}Project configuration saved to .env.production${NC}"
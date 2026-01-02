#!/bin/bash

# Deploy LyntX API to Cloud Run

set -e

# Configuration
PROJECT_ID="bright-voltage-473106-k0"
REGION="asia-south1"
SERVICE_NAME="lyntx-api"

echo "🚀 Deploying LyntX API to Cloud Run"
echo "===================================="

# Step 1: Build container locally and push to Google Container Registry
echo "Building Docker container..."

cd backend

# Create a production-ready Dockerfile
cat > Dockerfile.prod << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV PORT=8080

# Run the application
CMD exec gunicorn main:app --bind :$PORT --workers 2 --worker-class uvicorn.workers.UvicornWorker --timeout 0
EOF

# Build and push using docker
echo "Configuring Docker for GCR..."
gcloud auth configure-docker --quiet

echo "Building container..."
docker build -f Dockerfile.prod -t gcr.io/${PROJECT_ID}/${SERVICE_NAME} .

echo "Pushing to Google Container Registry..."
docker push gcr.io/${PROJECT_ID}/${SERVICE_NAME}

# Step 2: Deploy to Cloud Run
echo "Deploying to Cloud Run..."

# Get AlloyDB IP
ALLOYDB_IP="10.29.0.2"

gcloud run deploy ${SERVICE_NAME} \
    --image gcr.io/${PROJECT_ID}/${SERVICE_NAME} \
    --platform managed \
    --region ${REGION} \
    --allow-unauthenticated \
    --set-env-vars="DATABASE_URL=postgresql://postgres:LyntX2026Prod!@${ALLOYDB_IP}:5432/postgres" \
    --set-env-vars="ENVIRONMENT=production" \
    --set-env-vars="REDIS_URL=redis://localhost:6379" \
    --cpu=1 \
    --memory=512Mi \
    --min-instances=0 \
    --max-instances=100 \
    --project=${PROJECT_ID}

# Get service URL
SERVICE_URL=$(gcloud run services describe ${SERVICE_NAME} \
    --region=${REGION} \
    --project=${PROJECT_ID} \
    --format="value(status.url)")

cd ..

echo ""
echo "==========================================="
echo "✅ API DEPLOYED SUCCESSFULLY!"
echo "==========================================="
echo ""
echo "🌐 API URL: ${SERVICE_URL}"
echo "📚 API Docs: ${SERVICE_URL}/docs"
echo "📊 ReDoc: ${SERVICE_URL}/redoc"
echo ""
echo "Test your API:"
echo "curl ${SERVICE_URL}/health"
echo ""
echo "Create a database:"
echo "curl -X POST ${SERVICE_URL}/api/v1/databases \\"
echo "  -H 'X-API-Key: test-key' \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{\"name\": \"my-app\", \"region\": \"asia-south1\", \"tier\": \"free\"}'"
echo ""
echo "==========================================="
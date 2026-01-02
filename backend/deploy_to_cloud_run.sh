#!/bin/bash

PROJECT_ID="bright-voltage-473106-k0"
REGION="asia-south1"
SERVICE_NAME="lyntx-api"
VPC_CONNECTOR="lyntx-vpc-connector"

echo "🚀 Deploying LyntX API to Cloud Run..."

# Create VPC connector if not exists
echo "📡 Setting up VPC connector..."
gcloud compute networks vpc-access connectors create $VPC_CONNECTOR \
  --region=$REGION \
  --network=lyntx-vpc \
  --range=10.8.0.0/28 \
  --project=$PROJECT_ID 2>/dev/null || echo "VPC connector already exists"

# Build and push container
echo "🏗️ Building container..."
gcloud builds submit --tag gcr.io/$PROJECT_ID/$SERVICE_NAME \
  --project=$PROJECT_ID

# Deploy to Cloud Run
echo "☁️ Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME \
  --image gcr.io/$PROJECT_ID/$SERVICE_NAME \
  --region=$REGION \
  --platform managed \
  --vpc-connector=$VPC_CONNECTOR \
  --vpc-egress=all-traffic \
  --allow-unauthenticated \
  --set-env-vars="ALLOYDB_HOST=10.29.0.2,ALLOYDB_PORT=5432,ALLOYDB_USER=postgres" \
  --set-secrets="ALLOYDB_PASSWORD=alloydb-password:latest" \
  --project=$PROJECT_ID

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
  --region=$REGION \
  --format='value(status.url)' \
  --project=$PROJECT_ID)

echo "✅ Deployment complete!"
echo "🌐 API URL: $SERVICE_URL"
echo ""
echo "Test with:"
echo "curl $SERVICE_URL/health"
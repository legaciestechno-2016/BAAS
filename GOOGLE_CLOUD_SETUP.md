# Google Cloud Setup for LyntX

## Step 1: Initial Setup

### Create GCP Account
```bash
# Go to: https://cloud.google.com
# Get $300 free credits (90 days)
# Apply for startup credits: https://cloud.google.com/startup
```

### Install Google Cloud CLI
```bash
# macOS
brew install google-cloud-sdk

# Or download from: https://cloud.google.com/sdk/docs/install
```

### Initialize and Create Project
```bash
# Login
gcloud auth login

# Create project
gcloud projects create lyntx-platform-2026 --name="LyntX Platform"

# Set as default
gcloud config set project lyntx-platform-2026

# Set default region (Mumbai for MENA proximity)
gcloud config set compute/region asia-south1
gcloud config set compute/zone asia-south1-a
```

## Step 2: Enable Required APIs

```bash
# Core APIs
gcloud services enable compute.googleapis.com
gcloud services enable cloudapis.googleapis.com
gcloud services enable servicemanagement.googleapis.com

# Database
gcloud services enable alloydb.googleapis.com
gcloud services enable sqladmin.googleapis.com

# AI/ML
gcloud services enable aiplatform.googleapis.com
gcloud services enable ml.googleapis.com

# Data
gcloud services enable bigquery.googleapis.com
gcloud services enable bigquerydatatransfer.googleapis.com

# Serverless
gcloud services enable run.googleapis.com
gcloud services enable cloudfunctions.googleapis.com

# Storage
gcloud services enable storage.googleapis.com

# Security
gcloud services enable iap.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

## Step 3: Set Up AlloyDB (PostgreSQL + Vectors)

```bash
# Create AlloyDB cluster
gcloud alloydb clusters create lyntx-cluster \
    --region=asia-south1 \
    --network=default \
    --initial-user=lyntx_admin \
    --password=LyntX2026Secure!

# Create primary instance
gcloud alloydb instances create lyntx-primary \
    --cluster=lyntx-cluster \
    --region=asia-south1 \
    --instance-type=PRIMARY \
    --cpu-count=2 \
    --memory-size=8GiB

# Enable pgvector extension (built-in!)
# AlloyDB has native vector support - no Qdrant needed!
```

## Step 4: Set Up Vertex AI

```bash
# Initialize Vertex AI
gcloud ai platform settings set \
    --project=lyntx-platform-2026 \
    --region=asia-south1

# Create endpoint for Gemini Pro
gcloud ai endpoints create \
    --region=asia-south1 \
    --display-name="lyntx-ai-endpoint"
```

## Step 5: BigQuery Setup

```bash
# Create dataset
bq mk --dataset \
    --location=asia-south1 \
    --description="LyntX federated query dataset" \
    lyntx_platform_2026:lyntx_data

# Enable external connections (for federated queries)
bq mk --connection \
    --connection_type=CLOUD_SQL \
    --location=asia-south1 \
    --display-name="AlloyDB Connection" \
    alloydb_connection
```

## Step 6: Cloud Run Setup (Serverless Backend)

```bash
# Deploy backend service
gcloud run deploy lyntx-backend \
    --source . \
    --region=asia-south1 \
    --platform=managed \
    --allow-unauthenticated \
    --memory=2Gi \
    --cpu=2 \
    --max-instances=100 \
    --min-instances=1
```

## Service Comparison

| Service | AWS Equivalent | Azure Equivalent | Why GCP Wins |
|---------|---------------|------------------|--------------|
| AlloyDB | Aurora | Azure PostgreSQL | 100x faster, built-in vectors |
| Vertex AI | SageMaker | Azure ML | Better models, cheaper |
| BigQuery | Redshift | Synapse | Serverless, faster |
| Cloud Run | Lambda/Fargate | Container Apps | True serverless containers |
| Cloud Storage | S3 | Blob Storage | Better pricing |

## Estimated Monthly Costs

### Development Phase (Month 1-3)
- AlloyDB (2 vCPU): $50/mo
- Vertex AI: $30/mo (limited usage)
- BigQuery: $10/mo
- Cloud Run: $20/mo
- Storage: $5/mo
- **Total: ~$115/month**

### Growth Phase (Month 4-6)
- AlloyDB (4 vCPU): $150/mo
- Vertex AI: $200/mo
- BigQuery: $50/mo
- Cloud Run: $100/mo
- Storage: $20/mo
- **Total: ~$520/month**

### Scale Phase (Month 7-12)
- AlloyDB (8 vCPU): $400/mo
- Vertex AI: $1000/mo
- BigQuery: $200/mo
- Cloud Run: $500/mo
- Storage: $100/mo
- **Total: ~$2,200/month**

## Key Advantages Over Azure

1. **AlloyDB** has built-in vector search (no separate Qdrant needed)
2. **Gemini Pro 1.5** has 1 million token context (vs 128k on GPT-4)
3. **BigQuery** can directly query external databases (federated queries)
4. **Cloud Run** scales to zero (true serverless)
5. **40% cheaper** overall for same capabilities

## Next Steps

1. Create GCP account
2. Run setup commands above
3. Start with AlloyDB + Vertex AI
4. Build MVP using Cloud Run
5. Scale with BigQuery for analytics

---

Ready to build on Google Cloud! 🚀
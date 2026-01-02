# LyntX Deployment Guide

## Deploy Dashboard to Vercel (Recommended)

### Why Vercel for Enterprise SaaS:
- **99.99% SLA** with global edge network (100+ PoPs)
- **Enterprise Security**: SOC 2 Type II, GDPR compliant
- **Performance**: <50ms global latency, automatic image optimization
- **Developer Experience**: Preview deployments, Git integration, team collaboration
- **Scale**: Handles millions of requests, auto-scaling built-in

### Manual Deployment Steps:

1. **Visit Vercel Dashboard**
   - Go to https://vercel.com
   - Sign up/Login with GitHub

2. **Import Project**
   - Click "Add New Project"
   - Import from Git repository or upload folder
   - Select the `/dashboard` directory

3. **Configure Build Settings**
   ```
   Framework Preset: Next.js
   Root Directory: ./
   Build Command: npm run build
   Output Directory: .next
   Install Command: npm ci --legacy-peer-deps
   ```

4. **Set Environment Variables**
   ```
   NEXT_PUBLIC_API_URL = https://lyntx-api-1076381664461.asia-south1.run.app
   NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY = pk_test_YWJsZS1ncmlmZm9uLTIzLmNsZXJrLmFjY291bnRzLmRldiQ
   CLERK_SECRET_KEY = sk_test_Z4wY3gl2CdSIUVCQgwHPDfVdWgLfKKxIWVUbBE7rNf
   ```

5. **Deploy**
   - Click "Deploy"
   - Wait for build to complete (~2-3 minutes)
   - You'll get a production URL: `https://lyntx-dashboard.vercel.app`

### Custom Domain Setup:
1. Go to Project Settings > Domains
2. Add your domain (e.g., `dashboard.lyntx.com`)
3. Update DNS records as instructed
4. SSL certificate auto-provisioned

### GitHub Integration (CI/CD):
1. Connect GitHub repository
2. Auto-deploy on push to main branch
3. Preview deployments for PRs

## Backend API (Already Deployed)

- **Production URL**: https://lyntx-api-1076381664461.asia-south1.run.app
- **Health Check**: https://lyntx-api-1076381664461.asia-south1.run.app/health
- **Status**: ✅ Connected to AlloyDB

## Architecture Overview

```
┌─────────────────────────────────────────────────┐
│                   VERCEL EDGE                    │
│         (Dashboard - Global CDN, 100+ PoPs)       │
└────────────────────┬────────────────────────────┘
                     │ HTTPS
                     ▼
┌─────────────────────────────────────────────────┐
│              GOOGLE CLOUD RUN                    │
│            (Backend API - asia-south1)           │
└────────────────────┬────────────────────────────┘
                     │ VPC
                     ▼
┌─────────────────────────────────────────────────┐
│                  ALLOYDB                         │
│        (PostgreSQL + pgvector - Private VPC)     │
└─────────────────────────────────────────────────┘
```

## Why This Architecture is A+ Grade:

1. **Vercel Dashboard**: Best-in-class frontend hosting
   - Global edge network for <50ms latency
   - Automatic image/font optimization
   - Built-in Web Vitals monitoring

2. **Cloud Run API**: Serverless, auto-scaling backend
   - Pay-per-use pricing
   - Automatic HTTPS
   - Zero-downtime deployments

3. **AlloyDB**: Enterprise PostgreSQL
   - 4x faster than standard PostgreSQL
   - Built-in AI with pgvector
   - 99.99% availability SLA

## Monitoring & Analytics

- **Vercel Analytics**: Real-time performance metrics
- **Google Cloud Operations**: API monitoring, logging
- **Clerk Dashboard**: Authentication metrics

## Support

For deployment issues, contact: admin@lyntxglobal.com
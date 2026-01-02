"""
LyntX Stripe Billing API
Handles subscription management, payments, and usage-based billing
"""

import os
import json
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import stripe
from enum import Enum
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LyntX Billing API",
    description="Stripe-powered billing system",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Stripe Configuration (use test keys for now)
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_demo_key")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "whsec_demo_secret")

# Pricing Tiers
class PricingTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    SCALE = "scale"
    ENTERPRISE = "enterprise"

# Pricing Configuration (in cents)
PRICING = {
    PricingTier.FREE: {
        "monthly_price": 0,
        "databases": 1,
        "storage_gb": 1,
        "queries_per_month": 10000,
        "ai_queries_per_month": 100,
        "vector_searches_per_month": 100,
        "features": ["Basic support", "Community forum", "1 database", "1GB storage"]
    },
    PricingTier.PRO: {
        "monthly_price": 4900,  # $49/month
        "stripe_price_id": "price_demo_pro",
        "databases": 5,
        "storage_gb": 50,
        "queries_per_month": 1000000,
        "ai_queries_per_month": 10000,
        "vector_searches_per_month": 50000,
        "features": [
            "Priority support",
            "5 databases",
            "50GB storage",
            "AI query assistant",
            "Vector search",
            "Auto backups",
            "99.9% SLA"
        ]
    },
    PricingTier.SCALE: {
        "monthly_price": 29900,  # $299/month
        "stripe_price_id": "price_demo_scale",
        "databases": 50,
        "storage_gb": 500,
        "queries_per_month": 10000000,
        "ai_queries_per_month": 100000,
        "vector_searches_per_month": 500000,
        "features": [
            "24/7 dedicated support",
            "50 databases",
            "500GB storage",
            "Advanced AI features",
            "Custom models",
            "Multi-region",
            "99.99% SLA",
            "HIPAA compliance"
        ]
    },
    PricingTier.ENTERPRISE: {
        "monthly_price": None,  # Custom pricing
        "databases": -1,  # Unlimited
        "storage_gb": -1,  # Unlimited
        "queries_per_month": -1,
        "ai_queries_per_month": -1,
        "vector_searches_per_month": -1,
        "features": [
            "White-glove support",
            "Unlimited everything",
            "Custom SLA",
            "On-premise option",
            "Training & onboarding",
            "Custom integrations",
            "SOC 2 Type II"
        ]
    }
}

# Models
class CreateCheckoutSession(BaseModel):
    tier: PricingTier
    success_url: str
    cancel_url: str
    user_email: str
    user_id: str

class CustomerPortalRequest(BaseModel):
    customer_id: str
    return_url: str

class UsageReport(BaseModel):
    customer_id: str
    database_count: int
    storage_gb: float
    queries: int
    ai_queries: int
    vector_searches: int

# API Endpoints
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "stripe_connected": stripe.api_key != "sk_test_demo_key"
    }

@app.get("/api/v1/pricing")
async def get_pricing():
    """Get all pricing tiers and features"""
    return {"tiers": PRICING}

@app.post("/api/v1/checkout/session")
async def create_checkout_session(
    request: CreateCheckoutSession,
    authorization: Optional[str] = Header(None)
):
    """Create a Stripe Checkout session for subscription"""
    
    if request.tier == PricingTier.FREE:
        return {"error": "Free tier doesn't require payment"}
    
    if request.tier == PricingTier.ENTERPRISE:
        return {"error": "Contact sales for enterprise pricing"}
    
    # Demo mode response
    if stripe.api_key == "sk_test_demo_key":
        return {
            "session_id": f"cs_demo_{secrets.token_hex(16)}",
            "url": f"https://checkout.stripe.com/demo/{request.tier}",
            "demo_mode": True
        }
    
    try:
        # Create Stripe customer
        customer = stripe.Customer.create(
            email=request.user_email,
            metadata={"user_id": request.user_id}
        )
        
        # Create checkout session
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price": PRICING[request.tier]["stripe_price_id"],
                "quantity": 1,
            }],
            mode="subscription",
            customer=customer.id,
            success_url=request.success_url,
            cancel_url=request.cancel_url,
            metadata={
                "tier": request.tier,
                "user_id": request.user_id
            }
        )
        
        return {
            "session_id": session.id,
            "url": session.url
        }
    except Exception as e:
        logger.error(f"Stripe error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/customer-portal")
async def create_portal_session(
    request: CustomerPortalRequest,
    authorization: Optional[str] = Header(None)
):
    """Create a Stripe Customer Portal session for subscription management"""
    
    # Demo mode
    if stripe.api_key == "sk_test_demo_key":
        return {
            "url": "https://billing.stripe.com/demo/portal",
            "demo_mode": True
        }
    
    try:
        session = stripe.billing_portal.Session.create(
            customer=request.customer_id,
            return_url=request.return_url,
        )
        return {"url": session.url}
    except Exception as e:
        logger.error(f"Portal error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/v1/webhooks/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks for subscription events"""
    
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    # Demo mode
    if stripe.api_key == "sk_test_demo_key":
        logger.info("Webhook received in demo mode")
        return {"received": True}
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        logger.error("Invalid payload")
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        logger.error("Invalid signature")
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle different event types
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        handle_checkout_completed(session)
    
    elif event["type"] == "customer.subscription.created":
        subscription = event["data"]["object"]
        handle_subscription_created(subscription)
    
    elif event["type"] == "customer.subscription.updated":
        subscription = event["data"]["object"]
        handle_subscription_updated(subscription)
    
    elif event["type"] == "customer.subscription.deleted":
        subscription = event["data"]["object"]
        handle_subscription_deleted(subscription)
    
    elif event["type"] == "invoice.payment_succeeded":
        invoice = event["data"]["object"]
        handle_payment_succeeded(invoice)
    
    elif event["type"] == "invoice.payment_failed":
        invoice = event["data"]["object"]
        handle_payment_failed(invoice)
    
    return {"received": True}

@app.post("/api/v1/usage/report")
async def report_usage(
    usage: UsageReport,
    authorization: Optional[str] = Header(None)
):
    """Report usage metrics for metered billing"""
    
    # Store usage metrics in database
    logger.info(f"Usage reported for customer {usage.customer_id}")
    
    # Demo response
    return {
        "status": "recorded",
        "customer_id": usage.customer_id,
        "timestamp": datetime.utcnow().isoformat(),
        "overage_charges": calculate_overage(usage)
    }

@app.get("/api/v1/subscription/{user_id}")
async def get_subscription(
    user_id: str,
    authorization: Optional[str] = Header(None)
):
    """Get user's subscription details"""
    
    # Demo response
    return {
        "user_id": user_id,
        "tier": PricingTier.PRO,
        "status": "active",
        "current_period_start": datetime.utcnow().isoformat(),
        "current_period_end": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "usage": {
            "databases": 3,
            "databases_limit": 5,
            "storage_gb": 12.5,
            "storage_gb_limit": 50,
            "queries": 450000,
            "queries_limit": 1000000,
            "ai_queries": 3500,
            "ai_queries_limit": 10000
        }
    }

# Helper functions
def handle_checkout_completed(session: Dict[str, Any]):
    """Handle successful checkout"""
    user_id = session["metadata"]["user_id"]
    tier = session["metadata"]["tier"]
    customer_id = session["customer"]
    
    logger.info(f"Checkout completed for user {user_id}, tier {tier}")
    # Update user's subscription in database

def handle_subscription_created(subscription: Dict[str, Any]):
    """Handle new subscription"""
    logger.info(f"Subscription created: {subscription['id']}")
    # Store subscription details in database

def handle_subscription_updated(subscription: Dict[str, Any]):
    """Handle subscription updates (upgrades/downgrades)"""
    logger.info(f"Subscription updated: {subscription['id']}")
    # Update subscription details in database

def handle_subscription_deleted(subscription: Dict[str, Any]):
    """Handle subscription cancellation"""
    logger.info(f"Subscription cancelled: {subscription['id']}")
    # Mark subscription as cancelled in database

def handle_payment_succeeded(invoice: Dict[str, Any]):
    """Handle successful payment"""
    logger.info(f"Payment succeeded for invoice {invoice['id']}")
    # Update payment status in database

def handle_payment_failed(invoice: Dict[str, Any]):
    """Handle failed payment"""
    logger.info(f"Payment failed for invoice {invoice['id']}")
    # Send notification to user
    # Potentially suspend services after grace period

def calculate_overage(usage: UsageReport) -> Dict[str, float]:
    """Calculate overage charges based on usage"""
    # Implement overage calculation logic
    return {
        "database_overage": 0,
        "storage_overage": 0,
        "query_overage": 0,
        "total": 0
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
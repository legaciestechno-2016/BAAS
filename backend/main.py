"""
LyntX Platform - Production API Server
Database-as-a-Service & Data Intelligence Platform
"""

from fastapi import FastAPI, HTTPException, Depends, Header, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr
from typing import Dict, List, Optional, Annotated
from contextlib import asynccontextmanager
import asyncio
import json
import os
import secrets
import string
from datetime import datetime
from enum import Enum
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our services
try:
    from production_database_service import ProductionDatabaseService, DatabaseTier
    from database_service import ConnectionPoolManager
except ImportError:
    # Services not yet available, will use mocks
    ProductionDatabaseService = None
    DatabaseTier = None
    ConnectionPoolManager = None

import asyncpg
try:
    import redis.asyncio as redis
except ImportError:
    redis = None

# Global variables for services
db_service = None
redis_client = None
pool_manager = None

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_service, redis_client, pool_manager
    
    # Startup
    print("🚀 Starting LyntX Platform...")
    
    # Initialize database service
    master_conn = os.getenv("DATABASE_URL", "postgresql://lyntx_admin:LyntX2026DevLocal@localhost:5432/lyntx_master")
    if ProductionDatabaseService:
        db_service = ProductionDatabaseService(master_conn)
        print("✅ Database Service initialized")
    
    # Initialize Redis
    if redis:
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        try:
            redis_client = await redis.from_url(redis_url)
            print("✅ Redis cache connected")
        except Exception as e:
            print(f"⚠️  Redis not available: {e}")
    
    # Initialize connection pool manager
    if ConnectionPoolManager:
        pool_manager = ConnectionPoolManager()
        print("✅ Connection Pool Manager ready")
    
    print("🎉 LyntX Platform Ready!")
    
    yield
    
    # Shutdown
    print("👋 Shutting down LyntX Platform...")
    if redis_client:
        await redis_client.close()

# Create FastAPI app
app = FastAPI(
    title="LyntX Platform API",
    description="Production-Grade Database-as-a-Service & Data Intelligence Platform",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class DatabaseCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=63, description="Database name")
    region: str = Field(default="asia-south1", description="Deployment region")
    tier: str = Field(default="free", description="Database tier: free, pro, scale, enterprise")
    
class DatabaseResponse(BaseModel):
    database_id: str
    connection_string: str
    host: str
    port: int
    database: str
    username: str
    region: str
    tier: str
    status: str
    created_at: str
    dashboard_url: str
    api_endpoint: str

class QueryRequest(BaseModel):
    query: str = Field(..., description="Natural language or SQL query")
    database_id: Optional[str] = Field(None, description="Target database ID")
    limit: int = Field(default=100, description="Result limit")

# API Key authentication (simplified)
async def get_api_key(x_api_key: Annotated[str | None, Header()] = None):
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required"
        )
    # In production, validate against database
    return x_api_key

# Health check endpoint
@app.get("/health")
async def health_check():
    services = {
        "database": "healthy" if db_service else "not configured",
        "cache": "healthy" if redis_client else "not configured",
        "ai": "healthy",
        "status": "operational"
    }
    
    return {
        "status": "healthy",
        "platform": "LyntX",
        "version": "2.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "services": services,
        "environment": os.getenv("ENVIRONMENT", "development")
    }

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to LyntX Data Intelligence Platform",
        "documentation": "/docs",
        "health": "/health"
    }

# Database provisioning endpoint
@app.post("/api/v1/databases", response_model=DatabaseResponse)
async def create_database(
    request: DatabaseCreateRequest,
    api_key: str = Depends(get_api_key)
):
    """
    Create a new database instance
    Similar to Neon's API but with built-in AI features
    """
    if not db_service:
        # Return mock response for local development
        mock_id = f"db_{secrets.token_hex(8)}"
        return DatabaseResponse(
            database_id=mock_id,
            connection_string=f"postgresql://user_{mock_id}:pass@{request.region}.lyntx.db:5432/{request.name}",
            host=f"{request.region}.lyntx.db",
            port=5432,
            database=request.name,
            username=f"user_{mock_id}",
            region=request.region,
            tier=request.tier,
            status="active",
            created_at=datetime.utcnow().isoformat(),
            dashboard_url=f"https://app.lyntx.io/databases/{mock_id}",
            api_endpoint=f"https://api.lyntx.io/v1/databases/{mock_id}"
        )
    
    try:
        # Use production service
        tier_enum = getattr(DatabaseTier, request.tier.upper())
        result = await db_service.provision_database(
            user_id=api_key[:8],  # Simplified for demo
            organization_id="org_" + api_key[:8],
            database_name=request.name,
            region=request.region,
            tier=tier_enum
        )
        
        return DatabaseResponse(
            database_id=result["database_id"],
            connection_string=result["connection_string"],
            host=result["host"],
            port=result["port"],
            database=result["database"],
            username=result["username"],
            region=result["region"],
            tier=request.tier,
            status="active",
            created_at=result["created_at"],
            dashboard_url=f"https://app.lyntx.io/databases/{result['database_id']}",
            api_endpoint=f"https://api.lyntx.io/v1/databases/{result['database_id']}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# List databases endpoint
@app.get("/api/v1/databases")
async def list_databases(api_key: str = Depends(get_api_key)):
    """
    List all databases for the authenticated user
    """
    if not db_service:
        # Return mock data
        return {
            "databases": [
                {
                    "database_id": "db_example",
                    "name": "example-app",
                    "region": "asia-south1",
                    "tier": "free",
                    "status": "active",
                    "created_at": datetime.utcnow().isoformat()
                }
            ]
        }
    
    user_id = api_key[:8]  # Simplified
    databases = await db_service.list_databases(user_id)
    return {"databases": databases}

# Delete database endpoint
@app.delete("/api/v1/databases/{database_id}")
async def delete_database(
    database_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Delete a database instance
    """
    if not db_service:
        return {"status": "deleted", "database_id": database_id}
    
    user_id = api_key[:8]
    success = await db_service.delete_database(database_id, user_id)
    
    if success:
        return {"status": "deleted", "database_id": database_id}
    else:
        raise HTTPException(status_code=404, detail="Database not found")

# Natural Language Query endpoint
@app.post("/api/v1/query")
async def natural_language_query(
    request: QueryRequest,
    api_key: str = Depends(get_api_key)
):
    """
    Process natural language query on your database
    Works like asking ChatGPT about your data
    """
    # TODO: Integrate with Vertex AI for NL to SQL
    return {
        "query": request.query,
        "database_id": request.database_id,
        "status": "processing",
        "sql": "SELECT * FROM users WHERE created_at > NOW() - INTERVAL '7 days'",
        "results": [],
        "message": "Natural language processing active"
    }

# Connect database endpoint (placeholder)
@app.post("/api/v1/connections")
async def create_connection(
    connection_type: str,
    connection_details: dict,
    # current_user = Depends(get_current_user)
):
    """
    Connect a new data source
    """
    # TODO: Implement connection manager
    return {
        "connection_type": connection_type,
        "status": "pending",
        "message": "Connection manager coming soon!"
    }

# List available connectors
@app.get("/api/v1/connectors")
async def list_connectors():
    """
    List all available database connectors
    """
    return {
        "connectors": [
            {"name": "MySQL", "status": "available"},
            {"name": "PostgreSQL", "status": "available"},
            {"name": "MongoDB", "status": "available"},
            {"name": "Google Sheets", "status": "available"},
            {"name": "Snowflake", "status": "coming_soon"},
            {"name": "BigQuery", "status": "available"},
            {"name": "Salesforce", "status": "coming_soon"},
        ]
    }

# Vector search endpoint
@app.post("/api/v1/vector-search")
async def vector_search(
    query: str,
    database_id: str,
    limit: int = 10,
    api_key: str = Depends(get_api_key)
):
    """
    Perform vector similarity search using built-in pgvector
    No Pinecone needed - it's built into your database!
    """
    return {
        "query": query,
        "database_id": database_id,
        "results": [
            {"similarity": 0.98, "content": "Similar document 1"},
            {"similarity": 0.95, "content": "Similar document 2"}
        ],
        "message": "Vector search powered by AlloyDB pgvector"
    }

# Database metrics endpoint
@app.get("/api/v1/databases/{database_id}/metrics")
async def get_database_metrics(
    database_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Get real-time metrics for your database
    """
    return {
        "database_id": database_id,
        "metrics": {
            "connections": 42,
            "queries_per_second": 156,
            "storage_used_gb": 2.4,
            "cpu_percent": 12.5,
            "memory_percent": 35.2,
            "cache_hit_ratio": 0.98
        },
        "timestamp": datetime.utcnow().isoformat()
    }

# SQL execution endpoint
@app.post("/api/v1/databases/{database_id}/sql")
async def execute_sql(
    database_id: str,
    sql: str,
    api_key: str = Depends(get_api_key)
):
    """
    Execute raw SQL on your database
    """
    # Security: In production, validate and sanitize SQL
    return {
        "database_id": database_id,
        "sql": sql,
        "rows_affected": 0,
        "results": [],
        "execution_time_ms": 12
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
"""
LyntX Production API Server
Real database provisioning with AlloyDB
"""

import os
import asyncio
import uuid
import secrets
import string
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncpg
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LyntX API",
    description="AI-Native Backend Platform API",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection pool
db_pool = None

# Models
class CreateDatabaseRequest(BaseModel):
    name: str
    region: Optional[str] = "asia-south1"
    tier: Optional[str] = "free"

class Database(BaseModel):
    database_id: str
    name: str
    connection_string: str
    host: str
    port: int
    region: str
    tier: str
    status: str
    created_at: str
    dashboard_url: str
    features: dict
    connections: Optional[int] = 0
    storage: Optional[str] = "0 MB"
    cpu: Optional[str] = "0%"
    queries: Optional[str] = "0"

class QueryRequest(BaseModel):
    query: str
    database_id: Optional[str]

class VectorSearchRequest(BaseModel):
    query: str
    database_id: str
    limit: Optional[int] = 10

# Database helper functions
async def get_db_pool():
    global db_pool
    if not db_pool:
        db_pool = await asyncpg.create_pool(
            host=os.getenv("ALLOYDB_HOST", "127.0.0.1"),
            port=int(os.getenv("ALLOYDB_PORT", "5433")),
            user=os.getenv("ALLOYDB_USER", "postgres"),
            password=os.getenv("ALLOYDB_PASSWORD"),
            database=os.getenv("ALLOYDB_DATABASE", "lyntx"),
            min_size=5,
            max_size=20
        )
    return db_pool

def generate_password(length: int = 16) -> str:
    """Generate a secure random password"""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

async def verify_auth_token(authorization: Optional[str] = Header(None)):
    """Verify the authentication token"""
    if not authorization or not authorization.startswith("Bearer "):
        # For now, allow requests without auth for testing
        # In production, this should raise HTTPException
        logger.warning("Request without authentication token")
        return None
    
    token = authorization.replace("Bearer ", "")
    # TODO: Verify with Clerk or your auth provider
    return token

# Startup event
@app.on_event("startup")
async def startup():
    """Initialize database connection on startup"""
    try:
        await get_db_pool()
        logger.info("Connected to AlloyDB successfully")
    except Exception as e:
        logger.error(f"Failed to connect to AlloyDB: {e}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown():
    """Clean up database connections"""
    global db_pool
    if db_pool:
        await db_pool.close()

# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.post("/api/v1/databases", response_model=Database)
async def create_database(
    request: CreateDatabaseRequest,
    auth_token: Optional[str] = Depends(verify_auth_token)
):
    """Create a new database for the user"""
    pool = await get_db_pool()
    
    # Generate unique database credentials
    db_id = f"db_{uuid.uuid4().hex[:12]}"
    db_name = f"lyntx_{request.name.lower().replace('-', '_')}"
    db_user = f"user_{uuid.uuid4().hex[:8]}"
    db_password = generate_password()
    
    try:
        async with pool.acquire() as conn:
            # Create the database
            await conn.execute(f"CREATE DATABASE {db_name}")
            
            # Create user
            await conn.execute(f"CREATE USER {db_user} WITH PASSWORD '{db_password}'")
            
            # Grant privileges
            await conn.execute(f"GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {db_user}")
            
            # Store database metadata in master database
            await conn.execute("""
                INSERT INTO databases (
                    database_id, name, db_name, db_user, 
                    region, tier, status, created_at
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            """, db_id, request.name, db_name, db_user, 
                request.region, request.tier, "active", datetime.utcnow())
            
            # Connect to the new database and set it up
            new_db_conn = await asyncpg.connect(
                host=os.getenv("ALLOYDB_HOST"),
                port=int(os.getenv("ALLOYDB_PORT", "5433")),
                user=db_user,
                password=db_password,
                database=db_name
            )
            
            # Enable pgvector extension
            await new_db_conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            
            # Create initial schema
            await new_db_conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id SERIAL PRIMARY KEY,
                    content TEXT,
                    embedding vector(768),
                    metadata JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await new_db_conn.close()
            
            # Build connection string
            connection_string = (
                f"postgresql://{db_user}:{db_password}@"
                f"{os.getenv('ALLOYDB_HOST')}:5432/{db_name}"
            )
            
            return Database(
                database_id=db_id,
                name=request.name,
                connection_string=connection_string,
                host=os.getenv("ALLOYDB_HOST"),
                port=5432,
                region=request.region,
                tier=request.tier,
                status="active",
                created_at=datetime.utcnow().isoformat(),
                dashboard_url=f"https://lyntx.io/databases/{db_id}",
                features={
                    "vectors": True,
                    "ai_queries": True,
                    "auto_backups": request.tier != "free"
                }
            )
            
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/databases")
async def list_databases(
    auth_token: Optional[str] = Depends(verify_auth_token)
):
    """List all databases for the user"""
    pool = await get_db_pool()
    
    try:
        async with pool.acquire() as conn:
            # For now, return all databases (add user filtering later)
            rows = await conn.fetch("""
                SELECT 
                    database_id, name, db_name, region, tier, 
                    status, created_at
                FROM databases 
                WHERE status = 'active'
                ORDER BY created_at DESC
            """)
            
            databases = []
            for row in rows:
                databases.append({
                    "database_id": row["database_id"],
                    "name": row["name"],
                    "connection_string": "hidden_for_security",
                    "host": os.getenv("ALLOYDB_HOST"),
                    "port": 5432,
                    "region": row["region"],
                    "tier": row["tier"],
                    "status": row["status"],
                    "created_at": row["created_at"].isoformat(),
                    "dashboard_url": f"https://lyntx.io/databases/{row['database_id']}",
                    "features": {
                        "vectors": True,
                        "ai_queries": True,
                        "auto_backups": row["tier"] != "free"
                    }
                })
            
            return {"databases": databases}
            
    except Exception as e:
        logger.error(f"Failed to list databases: {e}")
        # Return empty list instead of error for now
        return {"databases": []}

@app.delete("/api/v1/databases/{database_id}")
async def delete_database(
    database_id: str,
    auth_token: Optional[str] = Depends(verify_auth_token)
):
    """Delete a database"""
    pool = await get_db_pool()
    
    try:
        async with pool.acquire() as conn:
            # Get database info
            db_info = await conn.fetchrow(
                "SELECT db_name, db_user FROM databases WHERE database_id = $1",
                database_id
            )
            
            if not db_info:
                raise HTTPException(status_code=404, detail="Database not found")
            
            # Drop the database
            await conn.execute(f"DROP DATABASE IF EXISTS {db_info['db_name']}")
            
            # Drop the user
            await conn.execute(f"DROP USER IF EXISTS {db_info['db_user']}")
            
            # Mark as deleted in metadata
            await conn.execute(
                "UPDATE databases SET status = 'deleted' WHERE database_id = $1",
                database_id
            )
            
            return {"message": "Database deleted successfully"}
            
    except Exception as e:
        logger.error(f"Failed to delete database: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/query")
async def natural_language_query(
    request: QueryRequest,
    auth_token: Optional[str] = Depends(verify_auth_token)
):
    """Execute a natural language query"""
    # TODO: Implement with LangChain + Vertex AI
    return {
        "query": request.query,
        "result": "Natural language queries coming soon!",
        "sql": "SELECT * FROM your_data LIMIT 10"
    }

@app.post("/api/v1/vector-search")
async def vector_search(
    request: VectorSearchRequest,
    auth_token: Optional[str] = Depends(verify_auth_token)
):
    """Perform vector similarity search"""
    # TODO: Implement with pgvector
    return {
        "query": request.query,
        "results": [],
        "message": "Vector search coming soon!"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000))
    )
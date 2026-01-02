"""
LyntX Production API - Ready for Cloud Run deployment
Connects to AlloyDB and provides Neon-like features
"""

import os
import asyncio
import asyncpg
import secrets
import json
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LyntX Platform API",
    description="Enterprise PostgreSQL Database Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# AlloyDB Configuration (will be set via environment variables in Cloud Run)
ALLOYDB_HOST = os.getenv("ALLOYDB_HOST", "10.29.0.2")
ALLOYDB_PORT = int(os.getenv("ALLOYDB_PORT", "5432"))
ALLOYDB_USER = os.getenv("ALLOYDB_USER", "postgres")
ALLOYDB_PASSWORD = os.getenv("ALLOYDB_PASSWORD", "LyntX2026Prod!")
PUBLIC_ENDPOINT = os.getenv("PUBLIC_ENDPOINT", "db.lyntx.io")

# In-memory storage (in production, use Cloud Firestore or Redis)
active_databases: Dict[str, dict] = {}

class DatabaseRequest(BaseModel):
    name: str
    region: str = "asia-south1"
    tier: str = "free"

class QueryRequest(BaseModel):
    sql: str

async def get_master_connection():
    """Get connection to AlloyDB master database"""
    return await asyncpg.connect(
        host=ALLOYDB_HOST,
        port=ALLOYDB_PORT,
        user=ALLOYDB_USER,
        password=ALLOYDB_PASSWORD,
        database="postgres"
    )

@app.get("/")
async def root():
    return {
        "platform": "LyntX",
        "message": "The only backend that thinks",
        "status": "production",
        "region": "asia-south1"
    }

@app.get("/health")
async def health():
    """Health check endpoint for Cloud Run"""
    try:
        conn = await get_master_connection()
        version = await conn.fetchval("SELECT version()")
        await conn.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "version": version,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }

@app.post("/api/v1/databases")
async def create_database(request: DatabaseRequest):
    """Create a new database in AlloyDB"""
    
    # Generate unique identifiers
    db_id = f"db_{secrets.token_hex(6)}"
    safe_db_name = f"lyntx_{db_id}".lower()
    username = f"user_{secrets.token_hex(4)}"
    password = secrets.token_urlsafe(16)
    
    try:
        conn = await get_master_connection()
        
        try:
            # Create user
            await conn.execute(f"CREATE USER {username} WITH PASSWORD '{password}'")
            
            # Create database
            await conn.execute(f"CREATE DATABASE {safe_db_name} OWNER {username}")
            
            # Grant permissions
            await conn.execute(f"GRANT ALL PRIVILEGES ON DATABASE {safe_db_name} TO {username}")
            
        finally:
            await conn.close()
        
        # Connect to new database to set it up
        new_conn = await asyncpg.connect(
            host=ALLOYDB_HOST,
            port=ALLOYDB_PORT,
            user=username,
            password=password,
            database=safe_db_name
        )
        
        try:
            # Enable UUID extension
            await new_conn.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"")
            
            # Try to enable pgvector if available
            try:
                await new_conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
                vectors_enabled = True
            except:
                vectors_enabled = False
                logger.info("pgvector not available")
            
            # Create metadata table
            await new_conn.execute("""
                CREATE TABLE _lyntx_metadata (
                    key VARCHAR(255) PRIMARY KEY,
                    value TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Insert metadata
            await new_conn.execute("""
                INSERT INTO _lyntx_metadata (key, value) VALUES 
                ('database_info', $1),
                ('created_at', $2)
            """, 
                json.dumps({
                    "name": request.name,
                    "tier": request.tier,
                    "region": request.region,
                    "vectors_enabled": vectors_enabled
                }),
                datetime.utcnow().isoformat()
            )
            
        finally:
            await new_conn.close()
        
        # Generate connection strings
        connection_string = f"postgresql://{username}:{password}@{PUBLIC_ENDPOINT}:{ALLOYDB_PORT}/{safe_db_name}?sslmode=require"
        
        database_info = {
            "database_id": db_id,
            "name": request.name,
            "connection_string": connection_string,
            "connection_parameters": {
                "host": PUBLIC_ENDPOINT,
                "port": ALLOYDB_PORT,
                "database": safe_db_name,
                "username": username,
                "password": password
            },
            "region": request.region,
            "tier": request.tier,
            "features": {
                "vectors_enabled": vectors_enabled,
                "max_connections": 20 if request.tier == "free" else 100
            },
            "status": "active",
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Store in memory (should use Firestore/Redis in production)
        active_databases[db_id] = database_info
        
        logger.info(f"Successfully created database {db_id}")
        return database_info
        
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/databases")
async def list_databases():
    """List all databases"""
    return {
        "databases": list(active_databases.values()),
        "total": len(active_databases)
    }

@app.get("/api/v1/databases/{database_id}")
async def get_database(database_id: str):
    """Get database details"""
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    return active_databases[database_id]

@app.delete("/api/v1/databases/{database_id}")
async def delete_database(database_id: str):
    """Delete a database"""
    
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db_info = active_databases[database_id]
    
    try:
        conn = await get_master_connection()
        
        try:
            # Terminate connections
            await conn.execute(f"""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = '{db_info['connection_parameters']['database']}'
                AND pid <> pg_backend_pid()
            """)
            
            # Drop database
            await conn.execute(f"DROP DATABASE IF EXISTS {db_info['connection_parameters']['database']}")
            
            # Drop user  
            await conn.execute(f"DROP USER IF EXISTS {db_info['connection_parameters']['username']}")
            
        finally:
            await conn.close()
        
        del active_databases[database_id]
        
        return {"message": f"Database {database_id} deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete database: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/databases/{database_id}/query")
async def execute_query(database_id: str, request: QueryRequest):
    """Execute SQL query on a database"""
    
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db_info = active_databases[database_id]
    
    try:
        conn = await asyncpg.connect(
            host=ALLOYDB_HOST,
            port=ALLOYDB_PORT,
            user=db_info['connection_parameters']['username'],
            password=db_info['connection_parameters']['password'],
            database=db_info['connection_parameters']['database']
        )
        
        try:
            if request.sql.strip().upper().startswith("SELECT"):
                results = await conn.fetch(request.sql)
                return {
                    "results": [dict(row) for row in results],
                    "row_count": len(results)
                }
            else:
                result = await conn.execute(request.sql)
                return {
                    "message": "Query executed successfully",
                    "result": result
                }
        finally:
            await conn.close()
            
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
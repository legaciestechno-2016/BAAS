"""
LyntX Real Database Provisioning API
Actually creates databases that developers can connect to
"""

import os
import asyncio
import asyncpg
import secrets
import hashlib
from fastapi import FastAPI, HTTPException, Header, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LyntX Database API",
    description="Real Database Provisioning Service",
    version="3.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# AlloyDB Connection Configuration
MASTER_DB_HOST = os.getenv("ALLOYDB_HOST", "localhost")
MASTER_DB_PORT = int(os.getenv("ALLOYDB_PORT", "5433"))
MASTER_DB_USER = os.getenv("ALLOYDB_USER", "postgres")
MASTER_DB_PASSWORD = os.getenv("ALLOYDB_PASSWORD", "postgres")
MASTER_DB_NAME = "postgres"

# Public endpoint for customer connections
PUBLIC_ENDPOINT = os.getenv("PUBLIC_DB_ENDPOINT", "db.lyntx.io")

# Store active databases (in production, use Redis or database)
active_databases: Dict[str, dict] = {}

class DatabaseRequest(BaseModel):
    name: str
    region: str = "asia-south1"
    tier: str = "free"

class DatabaseResponse(BaseModel):
    database_id: str
    name: str
    connection_string: str
    host: str
    port: int
    username: str
    password: str
    region: str
    tier: str
    status: str
    created_at: str
    dashboard_url: str
    features: dict

async def get_master_connection():
    """Get connection to master database"""
    return await asyncpg.connect(
        host=MASTER_DB_HOST,
        port=MASTER_DB_PORT,
        user=MASTER_DB_USER,
        password=MASTER_DB_PASSWORD,
        database=MASTER_DB_NAME
    )

async def create_database_user(conn: asyncpg.Connection, username: str, password: str):
    """Create a new database user"""
    await conn.execute(f"""
        CREATE USER {username} WITH PASSWORD '{password}'
    """)

async def create_user_database(conn: asyncpg.Connection, db_name: str, owner: str):
    """Create a new database owned by user"""
    await conn.execute(f"""
        CREATE DATABASE {db_name} OWNER {owner}
    """)
    
async def grant_database_permissions(conn: asyncpg.Connection, db_name: str, username: str):
    """Grant all permissions on database to user"""
    await conn.execute(f"""
        GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {username}
    """)

async def setup_database_extensions(db_name: str, username: str, password: str):
    """Enable extensions in the new database"""
    conn = await asyncpg.connect(
        host=MASTER_DB_HOST,
        port=MASTER_DB_PORT,
        user=username,
        password=password,
        database=db_name
    )
    
    try:
        # Enable essential extensions
        await conn.execute("CREATE EXTENSION IF NOT EXISTS pgvector")
        await conn.execute("CREATE EXTENSION IF NOT EXISTS uuid-ossp")
        await conn.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
        
        # Create initial schema
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS _lyntx_metadata (
                key VARCHAR(255) PRIMARY KEY,
                value JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Insert metadata
        await conn.execute("""
            INSERT INTO _lyntx_metadata (key, value) 
            VALUES ('database_info', $1)
        """, {
            "version": "1.0.0",
            "created_at": datetime.utcnow().isoformat(),
            "tier": "free",
            "features": ["vectors", "ai_queries", "auto_backups"]
        })
        
    finally:
        await conn.close()

@app.get("/health")
async def health():
    """Check if we can connect to AlloyDB"""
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
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

@app.post("/api/v1/databases", response_model=DatabaseResponse)
async def create_database(
    request: DatabaseRequest,
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(None)
):
    """
    Actually create a real PostgreSQL database that developers can connect to
    """
    
    # Generate unique identifiers
    db_id = f"db_{secrets.token_hex(6)}"
    safe_db_name = f"lyntx_{db_id}"
    username = f"user_{secrets.token_hex(4)}"
    password = secrets.token_urlsafe(16)
    
    try:
        # Connect to master database
        conn = await get_master_connection()
        
        try:
            # Create user
            logger.info(f"Creating user {username}")
            await create_database_user(conn, username, password)
            
            # Create database
            logger.info(f"Creating database {safe_db_name}")
            await create_user_database(conn, safe_db_name, username)
            
            # Grant permissions
            logger.info(f"Granting permissions")
            await grant_database_permissions(conn, safe_db_name, username)
            
        finally:
            await conn.close()
        
        # Setup extensions in background
        background_tasks.add_task(
            setup_database_extensions, 
            safe_db_name, 
            username, 
            password
        )
        
        # Create connection string
        connection_string = f"postgresql://{username}:{password}@{PUBLIC_ENDPOINT}:{MASTER_DB_PORT}/{safe_db_name}?sslmode=require"
        
        # Store in active databases
        database_info = {
            "database_id": db_id,
            "name": request.name,
            "safe_db_name": safe_db_name,
            "connection_string": connection_string,
            "host": PUBLIC_ENDPOINT,
            "port": MASTER_DB_PORT,
            "username": username,
            "password": password,
            "region": request.region,
            "tier": request.tier,
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "dashboard_url": f"https://app.lyntx.io/databases/{db_id}",
            "features": {
                "vectors": True,
                "ai_queries": True,
                "auto_backups": True,
                "max_connections": 20 if request.tier == "free" else 100,
                "storage_gb": 1 if request.tier == "free" else 50
            }
        }
        
        active_databases[db_id] = database_info
        
        logger.info(f"Successfully created database {db_id}")
        
        return DatabaseResponse(**database_info)
        
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create database: {str(e)}")

@app.get("/api/v1/databases")
async def list_databases(authorization: Optional[str] = Header(None)):
    """List all databases for the authenticated user"""
    # In production, filter by user ID from auth token
    return {
        "databases": list(active_databases.values())
    }

@app.get("/api/v1/databases/{database_id}")
async def get_database(database_id: str, authorization: Optional[str] = Header(None)):
    """Get details for a specific database"""
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    return active_databases[database_id]

@app.delete("/api/v1/databases/{database_id}")
async def delete_database(
    database_id: str, 
    authorization: Optional[str] = Header(None)
):
    """Delete a database and its user"""
    
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db_info = active_databases[database_id]
    
    try:
        conn = await get_master_connection()
        
        try:
            # Terminate all connections to the database
            await conn.execute(f"""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = '{db_info['safe_db_name']}'
                AND pid <> pg_backend_pid()
            """)
            
            # Drop database
            await conn.execute(f"DROP DATABASE IF EXISTS {db_info['safe_db_name']}")
            
            # Drop user
            await conn.execute(f"DROP USER IF EXISTS {db_info['username']}")
            
        finally:
            await conn.close()
        
        # Remove from active databases
        del active_databases[database_id]
        
        return {"message": f"Database {database_id} deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete database: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete database: {str(e)}")

@app.post("/api/v1/databases/{database_id}/query")
async def execute_query(
    database_id: str,
    query: dict,
    authorization: Optional[str] = Header(None)
):
    """Execute a query on the database"""
    
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db_info = active_databases[database_id]
    sql_query = query.get("sql", "")
    
    if not sql_query:
        raise HTTPException(status_code=400, detail="SQL query is required")
    
    try:
        # Connect to user's database
        conn = await asyncpg.connect(
            host=MASTER_DB_HOST,
            port=MASTER_DB_PORT,
            user=db_info['username'],
            password=db_info['password'],
            database=db_info['safe_db_name']
        )
        
        try:
            # Execute query
            if sql_query.strip().upper().startswith("SELECT"):
                results = await conn.fetch(sql_query)
                return {
                    "results": [dict(row) for row in results],
                    "row_count": len(results)
                }
            else:
                result = await conn.execute(sql_query)
                return {
                    "message": "Query executed successfully",
                    "result": result
                }
        finally:
            await conn.close()
            
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        raise HTTPException(status_code=400, detail=f"Query failed: {str(e)}")

@app.get("/api/v1/databases/{database_id}/metrics")
async def get_database_metrics(
    database_id: str,
    authorization: Optional[str] = Header(None)
):
    """Get database metrics and usage"""
    
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db_info = active_databases[database_id]
    
    try:
        conn = await get_master_connection()
        
        try:
            # Get database size
            size_query = await conn.fetchrow(f"""
                SELECT pg_database_size('{db_info['safe_db_name']}') as size_bytes,
                       pg_size_pretty(pg_database_size('{db_info['safe_db_name']}')) as size_pretty
            """)
            
            # Get connection count
            conn_query = await conn.fetchrow(f"""
                SELECT count(*) as connection_count
                FROM pg_stat_activity
                WHERE datname = '{db_info['safe_db_name']}'
            """)
            
            # Get table count
            table_count_query = await conn.fetchrow(f"""
                SELECT count(*) as table_count
                FROM information_schema.tables
                WHERE table_catalog = '{db_info['safe_db_name']}'
                AND table_schema = 'public'
            """)
            
            return {
                "database_id": database_id,
                "size_bytes": size_query['size_bytes'],
                "size_pretty": size_query['size_pretty'],
                "connection_count": conn_query['connection_count'],
                "table_count": table_count_query['table_count'] if table_count_query else 0,
                "tier_limits": db_info['features'],
                "timestamp": datetime.utcnow().isoformat()
            }
            
        finally:
            await conn.close()
            
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
"""
LyntX Local Database API - Actually creates real databases!
This works with local PostgreSQL for immediate functionality
"""

import os
import asyncio
import asyncpg
import secrets
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LyntX Database API (Local)",
    description="Real Database Provisioning - Local PostgreSQL",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Local PostgreSQL Configuration
DB_HOST = "localhost"
DB_PORT = 5432
MASTER_USER = "postgres"  # Your local postgres superuser
MASTER_PASSWORD = ""  # Usually empty for local
MASTER_DB = "postgres"

# For external access (we'll use ngrok later)
PUBLIC_HOST = os.getenv("PUBLIC_HOST", "localhost")

# Store active databases
active_databases: Dict[str, dict] = {}

class DatabaseRequest(BaseModel):
    name: str
    region: str = "local"
    tier: str = "free"

async def get_master_connection():
    """Get connection to master database"""
    return await asyncpg.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=MASTER_USER,
        database=MASTER_DB
    )

@app.get("/health")
async def health():
    """Check if PostgreSQL is running"""
    try:
        conn = await get_master_connection()
        version = await conn.fetchval("SELECT version()")
        await conn.close()
        
        return {
            "status": "healthy",
            "database": "PostgreSQL connected",
            "version": version,
            "host": DB_HOST
        }
    except Exception as e:
        return {
            "status": "unhealthy", 
            "error": str(e),
            "hint": "Make sure PostgreSQL is running: brew services start postgresql@16"
        }

@app.post("/api/v1/databases")
async def create_database(request: DatabaseRequest):
    """
    Actually creates a REAL PostgreSQL database that developers can connect to!
    """
    
    # Generate unique identifiers
    db_id = f"db_{secrets.token_hex(6)}"
    safe_db_name = f"lyntx_{db_id}".lower()
    username = f"user_{secrets.token_hex(4)}"
    password = secrets.token_urlsafe(16)
    
    try:
        conn = await get_master_connection()
        
        try:
            # Create user
            logger.info(f"Creating user {username}")
            await conn.execute(f"""
                CREATE USER {username} WITH PASSWORD '{password}'
            """)
            
            # Create database
            logger.info(f"Creating database {safe_db_name}")
            await conn.execute(f"""
                CREATE DATABASE {safe_db_name} OWNER {username}
            """)
            
            # Grant permissions
            await conn.execute(f"""
                GRANT ALL PRIVILEGES ON DATABASE {safe_db_name} TO {username}
            """)
            
        finally:
            await conn.close()
        
        # Now connect to the new database to set it up
        new_conn = await asyncpg.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=username,
            password=password,
            database=safe_db_name
        )
        
        try:
            # Create extensions
            await new_conn.execute("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\"")
            
            # Create a sample table
            await new_conn.execute("""
                CREATE TABLE IF NOT EXISTS _lyntx_info (
                    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
                    key VARCHAR(255),
                    value JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Insert metadata
            import json
            await new_conn.execute("""
                INSERT INTO _lyntx_info (key, value) VALUES 
                ('database_info', $1::jsonb)
            """, json.dumps({
                "created": datetime.utcnow().isoformat(),
                "tier": request.tier,
                "name": request.name
            }))
            
        finally:
            await new_conn.close()
        
        # Create connection string
        connection_string = f"postgresql://{username}:{password}@{PUBLIC_HOST}:{DB_PORT}/{safe_db_name}"
        
        # Store database info
        database_info = {
            "database_id": db_id,
            "name": request.name,
            "connection_string": connection_string,
            "host": PUBLIC_HOST,
            "port": DB_PORT,
            "database": safe_db_name,
            "username": username,
            "password": password,
            "region": "local",
            "tier": request.tier,
            "status": "active",
            "created_at": datetime.utcnow().isoformat()
        }
        
        active_databases[db_id] = database_info
        
        logger.info(f"✅ Successfully created database {db_id}")
        
        return {
            **database_info,
            "message": "Database created successfully! You can connect using the connection_string."
        }
        
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/databases")
async def list_databases():
    """List all created databases"""
    return {"databases": list(active_databases.values())}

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
                WHERE datname = '{db_info['database']}'
                AND pid <> pg_backend_pid()
            """)
            
            # Drop database
            await conn.execute(f"DROP DATABASE IF EXISTS {db_info['database']}")
            
            # Drop user
            await conn.execute(f"DROP USER IF EXISTS {db_info['username']}")
            
        finally:
            await conn.close()
        
        del active_databases[database_id]
        
        return {"message": f"Database {database_id} deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete database: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/databases/{database_id}/test")
async def test_connection(database_id: str):
    """Test if the database connection works"""
    
    if database_id not in active_databases:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db_info = active_databases[database_id]
    
    try:
        # Try to connect
        conn = await asyncpg.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=db_info['username'],
            password=db_info['password'],
            database=db_info['database']
        )
        
        try:
            # Run a simple query
            result = await conn.fetchval("SELECT COUNT(*) FROM _lyntx_info")
            version = await conn.fetchval("SELECT version()")
            
            return {
                "status": "success",
                "message": "Connection successful!",
                "database_version": version,
                "test_query_result": f"Found {result} rows in _lyntx_info table"
            }
            
        finally:
            await conn.close()
            
    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    print("🚀 LyntX Local Database API")
    print("📦 Creates REAL PostgreSQL databases")
    print("🔗 Developers can actually connect to these!")
    print("")
    uvicorn.run(app, host="0.0.0.0", port=8000)
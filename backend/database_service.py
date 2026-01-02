"""
LyntX Database Service
Provides PostgreSQL databases with built-in vectors and AI
Similar to Neon but with our enhancements
"""

from typing import Optional, Dict
import asyncpg
import secrets
import string
from datetime import datetime

class DatabaseService:
    """
    Manages database provisioning for users
    Each user gets their own database within our AlloyDB cluster
    """
    
    def __init__(self, master_connection_string: str):
        self.master_conn = master_connection_string
        self.regions = {
            "dubai": "dubai.lyntx.db",
            "mumbai": "mumbai.lyntx.db",
            "singapore": "singapore.lyntx.db"
        }
    
    async def create_database(self, user_id: str, db_name: str, region: str) -> Dict:
        """
        Create a new database for a user
        Similar to how Neon provisions databases
        """
        # Generate unique database name
        db_id = f"lyntx_{user_id}_{db_name}".lower()
        username = f"user_{user_id}"
        password = self._generate_password()
        
        # Connect to master database
        conn = await asyncpg.connect(self.master_conn)
        
        try:
            # Create database
            await conn.execute(f"CREATE DATABASE {db_id}")
            
            # Create user
            await conn.execute(f"""
                CREATE USER {username} WITH PASSWORD '{password}'
            """)
            
            # Grant permissions
            await conn.execute(f"""
                GRANT ALL PRIVILEGES ON DATABASE {db_id} TO {username}
            """)
            
            # Connect to new database to set up extensions
            db_conn_string = f"postgresql://postgres@localhost/{db_id}"
            db_conn = await asyncpg.connect(db_conn_string)
            
            # Enable extensions
            await db_conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            await db_conn.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
            await db_conn.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
            
            # Create AI functions
            await db_conn.execute("""
                CREATE OR REPLACE FUNCTION ai_query(prompt TEXT)
                RETURNS TABLE(result JSONB) AS $$
                BEGIN
                    -- This will call our AI engine
                    -- For now, return placeholder
                    RETURN QUERY SELECT '{"status": "AI query processing"}'::JSONB;
                END;
                $$ LANGUAGE plpgsql;
            """)
            
            await db_conn.close()
            
        finally:
            await conn.close()
        
        # Generate connection details
        host = self.regions[region]
        connection_string = f"postgresql://{username}:{password}@{host}:5432/{db_id}"
        
        return {
            "database_id": db_id,
            "connection_string": connection_string,
            "host": host,
            "port": 5432,
            "database": db_id,
            "username": username,
            "password": password,
            "region": region,
            "features": {
                "vectors": True,
                "ai_queries": True,
                "natural_language": True
            },
            "created_at": datetime.utcnow().isoformat()
        }
    
    async def delete_database(self, db_id: str, user_id: str) -> bool:
        """
        Delete a user's database
        """
        username = f"user_{user_id}"
        
        conn = await asyncpg.connect(self.master_conn)
        try:
            # Terminate connections
            await conn.execute(f"""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = '{db_id}'
            """)
            
            # Drop database
            await conn.execute(f"DROP DATABASE IF EXISTS {db_id}")
            
            # Drop user
            await conn.execute(f"DROP USER IF EXISTS {username}")
            
            return True
        finally:
            await conn.close()
    
    async def list_databases(self, user_id: str) -> list:
        """
        List all databases for a user
        """
        conn = await asyncpg.connect(self.master_conn)
        try:
            result = await conn.fetch(f"""
                SELECT datname, pg_size_pretty(pg_database_size(datname)) as size
                FROM pg_database
                WHERE datname LIKE 'lyntx_{user_id}_%'
            """)
            return [dict(row) for row in result]
        finally:
            await conn.close()
    
    def _generate_password(self, length: int = 24) -> str:
        """Generate secure password"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(length))


class ConnectionPoolManager:
    """
    Manages connection pooling for multi-tenant databases
    """
    
    def __init__(self):
        self.pools = {}
    
    async def get_pool(self, connection_string: str):
        """
        Get or create connection pool for a database
        """
        if connection_string not in self.pools:
            self.pools[connection_string] = await asyncpg.create_pool(
                connection_string,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
        return self.pools[connection_string]


# API Endpoints that will use this service
"""
POST /api/v1/databases
{
    "name": "my-app",
    "region": "dubai"
}

Response:
{
    "connection_string": "postgresql://user_123:pass@dubai.lyntx.db/lyntx_123_my-app",
    "api_endpoint": "https://api.lyntx.io",
    "dashboard": "https://app.lyntx.io/databases/123"
}

GET /api/v1/databases
- List all user's databases

DELETE /api/v1/databases/{id}
- Delete a database

POST /api/v1/databases/{id}/query
{
    "query": "Show me all users who signed up last week"
}
- Natural language query on specific database
"""
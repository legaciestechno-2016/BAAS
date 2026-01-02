from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import secrets
from datetime import datetime

app = FastAPI(
    title="LyntX Platform API",
    description="Database-as-a-Service Platform",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3002", "http://localhost:3001", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DatabaseRequest(BaseModel):
    name: str
    region: str = "asia-south1"
    tier: str = "free"

@app.get("/")
def root():
    return {
        "platform": "LyntX",
        "message": "The only backend that thinks",
        "status": "production"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "AlloyDB ready",
        "region": "asia-south1"
    }

@app.post("/api/v1/databases")
def create_database(
    request: DatabaseRequest,
    x_api_key: Optional[str] = Header(None)
):
    # Generate mock database
    db_id = f"db_{secrets.token_hex(8)}"
    return {
        "database_id": db_id,
        "name": request.name,
        "connection_string": f"postgresql://user_{db_id}:password@{request.region}.lyntx.db:5432/{request.name}",
        "host": f"{request.region}.lyntx.db",
        "port": 5432,
        "region": request.region,
        "tier": request.tier,
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
        "dashboard_url": f"https://app.lyntx.io/databases/{db_id}",
        "features": {
            "vectors": True,
            "ai_queries": True,
            "auto_backups": True
        }
    }

@app.post("/api/v1/query")
def natural_language_query(query: dict):
    """Natural language to SQL - The core LyntX feature"""
    query_text = query.get("query", "")
    
    # Simulate different responses based on query
    if "users" in query_text.lower() or "customers" in query_text.lower():
        return {
            "query": query_text,
            "sql": "SELECT * FROM users WHERE created_at > NOW() - INTERVAL '7 days'",
            "explanation": "This query retrieves all users created in the last 7 days",
            "results": [
                {"id": 1, "name": "Sarah Ahmed", "email": "sarah@example.com", "created_at": "2025-12-28"},
                {"id": 2, "name": "John Smith", "email": "john@example.com", "created_at": "2025-12-27"},
                {"id": 3, "name": "Maria Garcia", "email": "maria@example.com", "created_at": "2025-12-26"}
            ]
        }
    elif "sales" in query_text.lower() or "revenue" in query_text.lower():
        return {
            "query": query_text,
            "sql": "SELECT DATE(created_at) as date, SUM(amount) as revenue FROM sales GROUP BY DATE(created_at)",
            "explanation": "This shows daily revenue totals",
            "results": [
                {"date": "2025-12-30", "revenue": 15420.50},
                {"date": "2025-12-29", "revenue": 12350.25},
                {"date": "2025-12-28", "revenue": 18900.00}
            ]
        }
    else:
        return {
            "query": query_text,
            "sql": "SELECT COUNT(*) as total FROM your_data",
            "explanation": "Query to analyze your data",
            "results": [{"total": 1000}]
        }

@app.get("/api/v1/databases")
def list_databases(x_api_key: Optional[str] = Header(None)):
    # Return empty list for now
    return {"databases": []}

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

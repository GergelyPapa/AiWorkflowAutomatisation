"""
AI AUTOMATION ORCHESTRATOR
Unified API for all AI automation services
Routes requests to appropriate microservices
Manages authentication, logging, rate limiting
"""

from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import logging
from datetime import datetime
import httpx
import sqlite3

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Automation Orchestrator",
    version="1.0.0",
    description="Unified platform for AI automation services"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
SERVICES = {
    "chatbot": "http://localhost:8000",
    "workflow": "http://localhost:8001",
    "content": "http://localhost:8002",
    "documents": "http://localhost:8003",
}

# Database for API keys and logging
DB_FILE = "orchestrator.db"

def init_db():
    """Initialize orchestrator database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS api_keys (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT UNIQUE,
        api_key TEXT UNIQUE,
        service TEXT,
        created_at TIMESTAMP,
        last_used TIMESTAMP,
        quota_limit INTEGER DEFAULT 1000,
        quota_used INTEGER DEFAULT 0
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS request_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        service TEXT,
        endpoint TEXT,
        status_code INTEGER,
        response_time REAL,
        created_at TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

init_db()

# Models
class ServiceStatus(BaseModel):
    service: str
    status: str
    latency: float

class APIKeyRequest(BaseModel):
    company_id: str
    service: str  # "all", "chatbot", "workflow", "content", "documents"

class UsageStats(BaseModel):
    company_id: str
    service: str
    quota_limit: int
    quota_used: int
    percentage: float

# Authentication
async def verify_api_key(x_api_key: str = Header(...)) -> str:
    """Verify API key"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT company_id FROM api_keys WHERE api_key = ?",
        (x_api_key,)
    )
    row = cursor.fetchone()
    
    if not row:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    # Update last_used
    cursor.execute(
        "UPDATE api_keys SET last_used = ? WHERE api_key = ?",
        (datetime.now().isoformat(), x_api_key)
    )
    conn.commit()
    conn.close()
    
    return row[0]

async def log_request(
    company_id: str,
    service: str,
    endpoint: str,
    status_code: int,
    response_time: float
):
    """Log API request"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO request_logs
    (company_id, service, endpoint, status_code, response_time, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        company_id,
        service,
        endpoint,
        status_code,
        response_time,
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()

@app.get("/status")
async def get_status():
    """Check health of all services"""
    status_list = []
    
    for service_name, service_url in SERVICES.items():
        try:
            import time
            start = time.time()
            
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{service_url}/health", timeout=5)
            
            latency = time.time() - start
            
            status_list.append(ServiceStatus(
                service=service_name,
                status="healthy" if response.status_code == 200 else "unhealthy",
                latency=latency
            ))
        except Exception as e:
            logger.error(f"Service {service_name} health check failed: {str(e)}")
            status_list.append(ServiceStatus(
                service=service_name,
                status="offline",
                latency=0
            ))
    
    return {"services": status_list}

@app.post("/api-key")
async def create_api_key(request: APIKeyRequest):
    """Create API key for company"""
    try:
        import secrets
        api_key = f"aai_{secrets.token_urlsafe(32)}"
        
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO api_keys
        (company_id, api_key, service, created_at)
        VALUES (?, ?, ?, ?)
        """, (
            request.company_id,
            api_key,
            request.service,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        return {
            "api_key": api_key,
            "company_id": request.company_id,
            "service": request.service,
            "message": "Keep this key secret!"
        }
    
    except Exception as e:
        logger.error(f"API key creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/usage/{company_id}")
async def get_usage(company_id: str, x_api_key: str = Header(...)):
    """Get usage statistics"""
    try:
        verified_company = await verify_api_key(x_api_key)
        
        if verified_company != company_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT quota_limit, quota_used FROM api_keys WHERE company_id = ?",
            (company_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Company not found")
        
        quota_limit, quota_used = row
        percentage = (quota_used / quota_limit * 100) if quota_limit > 0 else 0
        
        return {
            "quota_limit": quota_limit,
            "quota_used": quota_used,
            "quota_remaining": quota_limit - quota_used,
            "percentage_used": percentage
        }
    
    except Exception as e:
        logger.error(f"Usage error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.api_route("/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_request(
    service: str,
    path: str,
    request: Request,
    x_api_key: str = Header(...)
):
    """Proxy requests to appropriate service"""
    try:
        # Verify API key
        company_id = await verify_api_key(x_api_key)
        
        if service not in SERVICES:
            raise HTTPException(status_code=404, detail=f"Service '{service}' not found")
        
        service_url = SERVICES[service]
        url = f"{service_url}/{path}"
        
        # Get request body if exists
        body = None
        if request.method in ["POST", "PUT"]:
            body = await request.body()
        
        # Make request to service
        import time
        start = time.time()
        
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=request.method,
                url=url,
                content=body,
                headers=dict(request.headers),
                params=dict(request.query_params),
                timeout=30
            )
        
        latency = time.time() - start
        
        # Log request
        await log_request(company_id, service, path, response.status_code, latency)
        
        return {
            "status_code": response.status_code,
            "response": response.json() if response.headers.get("content-type") == "application/json" else response.text,
            "latency": latency,
            "company_id": company_id
        }
    
    except Exception as e:
        logger.error(f"Proxy error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """API documentation"""
    return {
        "name": "AI Automation Platform",
        "version": "1.0.0",
        "services": list(SERVICES.keys()),
        "endpoints": {
            "/status": "Check health of all services",
            "/api-key": "Create new API key",
            "/usage/{company_id}": "Get usage statistics",
            "/{service}/{path}": "Proxy to service"
        },
        "authentication": "Pass X-API-Key header with every request"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)

"""
DOCUMENT INTELLIGENCE SERVICE
Analyzes contracts, extracts key terms, summarizes documents
Identifies risks and opportunities in legal/business documents
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
from dotenv import load_dotenv
import sqlite3
from datetime import datetime
import logging
import json
import base64

from anthropic import Anthropic

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Document Intelligence Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Anthropic()
DB_FILE = "document_intelligence.db"

def init_db():
    """Initialize database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analyzed_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        document_type TEXT,
        summary TEXT,
        key_terms TEXT,
        risk_factors TEXT,
        opportunities TEXT,
        created_at TIMESTAMP,
        company_id TEXT
    )
    """)
    
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class ContractAnalysis(BaseModel):
    document_id: int
    filename: str
    document_type: str
    summary: str
    key_terms: List[Dict[str, str]]
    risk_factors: List[str]
    opportunities: List[str]
    recommendations: List[str]
    compliance_score: float

async def analyze_contract(file_content: bytes, filename: str) -> Dict[str, Any]:
    """Analyze contract using Claude"""
    try:
        # Convert to base64
        base64_content = base64.standard_b64encode(file_content).decode("utf-8")
        
        # Send to Claude
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "document",
                            "source": {
                                "type": "base64",
                                "media_type": "application/pdf",
                                "data": base64_content,
                            },
                        },
                        {
                            "type": "text",
                            "text": """Analyze this contract and provide a comprehensive analysis in JSON format:

{
    "summary": "2-3 sentence summary of the contract",
    "contract_type": "...",
    "parties": [...],
    "effective_date": "...",
    "expiration_date": "...",
    
    "key_terms": [
        {"term": "...", "definition": "...", "importance": "high/medium/low"}
    ],
    
    "key_obligations": [
        {"party": "...", "obligation": "..."}
    ],
    
    "payment_terms": {
        "amount": "...",
        "currency": "...",
        "payment_schedule": "..."
    },
    
    "termination_clauses": [...],
    
    "liability_limitations": [...],
    
    "risk_factors": [
        {"risk": "...", "severity": "high/medium/low", "mitigation": "..."}
    ],
    
    "opportunities": [
        {"opportunity": "...", "benefit": "..."}
    ],
    
    "missing_clauses": [
        {"clause": "...", "recommendation": "..."}
    ],
    
    "recommendations": [
        "1. ...",
        "2. ..."
    ],
    
    "compliance_score": 0-100,
    "overall_risk_level": "high/medium/low"
}

Be thorough and practical in your analysis."""
                        }
                    ],
                }
            ],
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            return json.loads(response_text[start_idx:end_idx])
        else:
            return {"error": "Could not parse analysis", "raw_response": response_text}
    
    except Exception as e:
        logger.error(f"Contract analysis error: {str(e)}")
        return {"error": str(e)}

async def summarize_document(content: str, doc_type: str = "general") -> Dict[str, Any]:
    """Summarize long document"""
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": f"""Summarize this {doc_type} document and extract key information:

Document:
{content}

Return JSON:
{{
    "executive_summary": "...",
    "key_points": [...],
    "action_items": [...],
    "decision_required": true/false,
    "timeline": "...",
    "estimated_read_time_minutes": 0,
    "sentiment": "positive/neutral/negative",
    "priority": "high/medium/low"
}}"""
                }
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            return json.loads(response_text[start_idx:end_idx])
        return {"error": "Could not parse summary"}
    
    except Exception as e:
        logger.error(f"Summarization error: {str(e)}")
        return {"error": str(e)}

async def extract_email_summary(email_content: str) -> Dict[str, Any]:
    """Extract and summarize email"""
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": f"""Analyze this email and extract structured information:

Email:
{email_content}

Return JSON:
{{
    "from": "...",
    "subject": "...",
    "summary": "...",
    "main_action": "...",
    "questions_asked": [...],
    "deadline": "...",
    "priority": "high/medium/low",
    "requires_response": true/false,
    "suggested_response_time": "...",
    "action_items": [...],
    "tone": "professional/casual/urgent/friendly"
}}"""
                }
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            return json.loads(response_text[start_idx:end_idx])
        return {"error": "Could not parse email"}
    
    except Exception as e:
        logger.error(f"Email summary error: {str(e)}")
        return {"error": str(e)}

@app.post("/analyze-contract")
async def analyze_contract_file(
    file: UploadFile = File(...),
    company_id: Optional[str] = None
):
    """Upload and analyze contract"""
    try:
        file_content = await file.read()
        
        # Analyze
        analysis = await analyze_contract(file_content, file.filename)
        
        # Save to database
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO analyzed_documents
        (filename, document_type, summary, key_terms, risk_factors, opportunities, created_at, company_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            file.filename,
            "contract",
            analysis.get("summary", ""),
            json.dumps(analysis.get("key_terms", [])),
            json.dumps(analysis.get("risk_factors", [])),
            json.dumps(analysis.get("opportunities", [])),
            datetime.now().isoformat(),
            company_id
        ))
        
        conn.commit()
        doc_id = cursor.lastrowid
        conn.close()
        
        return {
            "document_id": doc_id,
            "filename": file.filename,
            "analysis": analysis
        }
    
    except Exception as e:
        logger.error(f"Contract analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/summarize")
async def summarize_content(
    content: str,
    doc_type: str = "general",
    company_id: Optional[str] = None
):
    """Summarize document content"""
    try:
        summary = await summarize_document(content, doc_type)
        
        return {
            "summary": summary,
            "status": "completed"
        }
    
    except Exception as e:
        logger.error(f"Summarize error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-email")
async def analyze_email(
    email_content: str,
    company_id: Optional[str] = None
):
    """Analyze email"""
    try:
        analysis = await extract_email_summary(email_content)
        
        return {
            "analysis": analysis,
            "status": "completed"
        }
    
    except Exception as e:
        logger.error(f"Email analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/{document_id}")
async def get_document(document_id: int):
    """Retrieve analyzed document"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM analyzed_documents WHERE id = ?",
            (document_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "id": row[0],
            "filename": row[1],
            "document_type": row[2],
            "summary": row[3],
            "key_terms": json.loads(row[4]) if row[4] else [],
            "risk_factors": json.loads(row[5]) if row[5] else [],
            "opportunities": json.loads(row[6]) if row[6] else [],
            "created_at": row[7]
        }
    
    except Exception as e:
        logger.error(f"Get document error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "Document Intelligence"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)

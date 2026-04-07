"""
WORKFLOW AUTOMATION SERVICE
Automates email processing, invoice extraction, data validation
Uses Claude AI for intelligent document understanding
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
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
from pathlib import Path

from anthropic import Anthropic

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Workflow Automation Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Anthropic()
DB_FILE = "workflow_automation.db"
UPLOAD_DIR = "uploaded_documents"

os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_db():
    """Initialize database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS processed_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        document_type TEXT,
        extracted_data TEXT,
        status TEXT,
        created_at TIMESTAMP,
        company_id TEXT
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS workflow_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        rule_name TEXT,
        trigger_type TEXT,
        action TEXT,
        enabled BOOLEAN DEFAULT 1,
        created_at TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS email_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        template_name TEXT,
        template_content TEXT,
        created_at TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class DocumentUpload(BaseModel):
    document_type: str  # "invoice", "contract", "email", "receipt"
    company_id: Optional[str] = None
    extraction_prompt: Optional[str] = None

class ExtractionResult(BaseModel):
    document_id: int
    filename: str
    document_type: str
    extracted_data: Dict[str, Any]
    confidence: float
    needs_review: bool

class WorkflowRule(BaseModel):
    company_id: str
    rule_name: str
    trigger_type: str  # "invoice_received", "email_keyword", "amount_threshold"
    action: str  # "send_email", "create_task", "update_database"
    action_params: Dict[str, Any]

class EmailTemplate(BaseModel):
    company_id: str
    template_name: str
    template_content: str

async def extract_invoice_data(file_content: bytes, filename: str) -> Dict[str, Any]:
    """Extract data from invoice using Claude vision"""
    try:
        # Convert to base64
        base64_content = base64.standard_b64encode(file_content).decode("utf-8")
        
        # Determine file type
        if filename.lower().endswith(('.pdf', '.jpg', '.png', '.jpeg')):
            media_type = "application/pdf" if filename.lower().endswith('.pdf') else "image/jpeg"
        else:
            media_type = "image/jpeg"
        
        # Send to Claude with vision capability
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": base64_content,
                            },
                        },
                        {
                            "type": "text",
                            "text": """Analyze this invoice and extract the following information in JSON format:
{
    "invoice_number": "...",
    "date": "...",
    "vendor": "...",
    "vendor_address": "...",
    "total_amount": "...",
    "currency": "...",
    "due_date": "...",
    "line_items": [...],
    "payment_terms": "...",
    "account_number": "...",
    "tax_amount": "..."
}

Be precise and extract only what you can see. If a field is not visible, mark as null."""
                        }
                    ],
                }
            ],
        )
        
        # Parse response
        response_text = message.content[0].text
        
        # Extract JSON
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        else:
            return {"raw_text": response_text, "error": "Could not parse JSON"}
    
    except Exception as e:
        logger.error(f"Invoice extraction error: {str(e)}")
        return {"error": str(e)}

async def extract_email_data(email_content: str) -> Dict[str, Any]:
    """Extract structured data from email"""
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": f"""Analyze this email and extract:
1. Sender name and email
2. Subject
3. Main intent/category
4. Action items
5. Urgency level (low/medium/high)
6. Required response

Email:
{email_content}

Return as JSON."""
                }
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            return json.loads(response_text[start_idx:end_idx])
        return {"raw": response_text}
    
    except Exception as e:
        logger.error(f"Email extraction error: {str(e)}")
        return {"error": str(e)}

async def validate_extracted_data(data: Dict[str, Any], document_type: str) -> tuple[float, bool]:
    """Validate extracted data and return confidence score"""
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": f"""Validate this extracted data from a {document_type}:

{json.dumps(data, indent=2)}

Return JSON with:
{{
    "confidence": 0.0-1.0,
    "issues": [...],
    "needs_review": true/false,
    "suggestions": [...]
}}"""
                }
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            result = json.loads(response_text[start_idx:end_idx])
            return result.get("confidence", 0.7), result.get("needs_review", False)
        
        return 0.7, False
    
    except Exception as e:
        logger.error(f"Validation error: {str(e)}")
        return 0.6, True

@app.post("/extract", response_model=ExtractionResult)
async def extract_document(
    file: UploadFile = File(...),
    document_type: str = "invoice",
    company_id: Optional[str] = None
):
    """Upload and extract document"""
    try:
        # Save file
        file_content = await file.read()
        file_path = Path(UPLOAD_DIR) / file.filename
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Extract based on type
        if document_type == "invoice":
            extracted_data = await extract_invoice_data(file_content, file.filename)
        elif document_type == "email":
            extracted_data = await extract_email_data(file_content.decode('utf-8', errors='ignore'))
        else:
            extracted_data = {"error": "Unknown document type"}
        
        # Validate
        confidence, needs_review = await validate_extracted_data(extracted_data, document_type)
        
        # Save to database
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO processed_documents 
        (filename, document_type, extracted_data, status, created_at, company_id)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            file.filename,
            document_type,
            json.dumps(extracted_data),
            "review_needed" if needs_review else "completed",
            datetime.now().isoformat(),
            company_id
        ))
        
        conn.commit()
        doc_id = cursor.lastrowid
        conn.close()
        
        return ExtractionResult(
            document_id=doc_id,
            filename=file.filename,
            document_type=document_type,
            extracted_data=extracted_data,
            confidence=confidence,
            needs_review=needs_review
        )
    
    except Exception as e:
        logger.error(f"Extraction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/workflow-rules")
async def create_workflow_rule(rule: WorkflowRule):
    """Create automation workflow rule"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO workflow_rules 
        (company_id, rule_name, trigger_type, action, enabled, created_at)
        VALUES (?, ?, ?, ?, 1, ?)
        """, (
            rule.company_id,
            rule.rule_name,
            rule.trigger_type,
            json.dumps({"action": rule.action, "params": rule.action_params}),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        rule_id = cursor.lastrowid
        conn.close()
        
        return {"rule_id": rule_id, "status": "created"}
    
    except Exception as e:
        logger.error(f"Rule creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/email-templates")
async def create_email_template(template: EmailTemplate):
    """Create email response template"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO email_templates 
        (company_id, template_name, template_content, created_at)
        VALUES (?, ?, ?, ?)
        """, (
            template.company_id,
            template.template_name,
            template.template_content,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        template_id = cursor.lastrowid
        conn.close()
        
        return {"template_id": template_id, "status": "created"}
    
    except Exception as e:
        logger.error(f"Template creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/{document_id}")
async def get_document(document_id: int):
    """Retrieve extracted document data"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM processed_documents WHERE id = ?",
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
            "extracted_data": json.loads(row[3]),
            "status": row[4],
            "created_at": row[5]
        }
    
    except Exception as e:
        logger.error(f"Get document error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "Workflow Automation"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

"""
AI CHATBOT SERVICE
Multi-platform customer service bot (Telegram, WhatsApp, Web)
Uses Anthropic Claude for intelligent responses
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
from dotenv import load_dotenv
import asyncio
import sqlite3
from datetime import datetime
import logging

# Import Claude API
from anthropic import Anthropic

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(title="AI Customer Service Chatbot", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Claude client
client = Anthropic()

# Database setup
DB_FILE = "chatbot_conversations.db"

def init_db():
    """Initialize SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT UNIQUE,
        platform TEXT,
        conversation_history TEXT,
        created_at TIMESTAMP,
        updated_at TIMESTAMP,
        resolved BOOLEAN DEFAULT 0
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS company_knowledge (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        knowledge_text TEXT,
        category TEXT,
        created_at TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class ChatMessage(BaseModel):
    user_id: str
    platform: str  # "telegram", "whatsapp", "web"
    message: str
    company_id: Optional[str] = None

class KnowledgeBase(BaseModel):
    company_id: str
    content: str
    category: str = "general"

class ChatResponse(BaseModel):
    response: str
    is_human_needed: bool
    category: str

# System prompt for the bot
SYSTEM_PROMPT = """You are a professional customer service AI assistant for a business.

Your responsibilities:
1. Answer customer questions helpfully and professionally
2. Provide information about products/services
3. Help with ordering, pricing, and availability questions
4. Escalate to human agent when needed (complex issues, complaints, billing)

Response guidelines:
- Be concise and friendly
- Use the provided company knowledge base
- If you don't know something, offer to connect with a human
- Offer solutions, not excuses
- Include relevant offers/information when appropriate

Output format: Keep responses under 200 characters unless complex explanation needed.
Hungarian or English based on customer preference."""

def get_company_knowledge(company_id: Optional[str]) -> str:
    """Fetch company knowledge base"""
    if not company_id:
        return ""
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT knowledge_text FROM company_knowledge WHERE company_id = ? ORDER BY created_at DESC LIMIT 10",
        (company_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    return "\n".join([row[0] for row in rows]) if rows else ""

def get_conversation_history(user_id: str) -> List[dict]:
    """Get previous conversation messages"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT conversation_history FROM conversations WHERE user_id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    if row and row[0]:
        import json
        try:
            return json.loads(row[0])
        except:
            return []
    return []

def save_conversation(user_id: str, platform: str, user_msg: str, bot_response: str):
    """Save conversation to database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Get existing conversation
    cursor.execute(
        "SELECT conversation_history FROM conversations WHERE user_id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    
    import json
    if row:
        history = json.loads(row[0]) if row[0] else []
    else:
        history = []
    
    # Add new messages
    history.append({"role": "user", "content": user_msg})
    history.append({"role": "assistant", "content": bot_response})
    
    # Keep only last 20 messages
    history = history[-20:]
    
    history_json = json.dumps(history)
    now = datetime.now().isoformat()
    
    if row:
        cursor.execute(
            "UPDATE conversations SET conversation_history = ?, updated_at = ? WHERE user_id = ?",
            (history_json, now, user_id)
        )
    else:
        cursor.execute(
            "INSERT INTO conversations (user_id, platform, conversation_history, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, platform, history_json, now, now)
        )
    
    conn.commit()
    conn.close()

def should_escalate(response: str) -> bool:
    """Determine if conversation should be escalated to human"""
    escalation_keywords = [
        "complaint", "angry", "angry", "refund", "broken", "broken",
        "billing issue", "fraud", "urgent", "emergency",
        "representative", "manager", "escalate"
    ]
    
    return any(keyword in response.lower() for keyword in escalation_keywords)

@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Main chatbot endpoint
    Processes customer message and returns AI response
    """
    try:
        # Get conversation history
        history = get_conversation_history(message.user_id)
        
        # Get company knowledge
        knowledge = get_company_knowledge(message.company_id)
        
        # Build system prompt with knowledge
        full_system = SYSTEM_PROMPT
        if knowledge:
            full_system += f"\n\nCompany Knowledge Base:\n{knowledge}"
        
        # Prepare messages for Claude
        messages = [
            {"role": "user" if msg["role"] == "user" else "assistant", "content": msg["content"]}
            for msg in history
        ]
        messages.append({"role": "user", "content": message.message})
        
        # Get response from Claude
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            system=full_system,
            messages=messages
        )
        
        bot_response = response.content[0].text
        
        # Check if escalation needed
        is_escalated = should_escalate(message.message) or should_escalate(bot_response)
        
        # Save conversation
        save_conversation(message.user_id, message.platform, message.message, bot_response)
        
        # Categorize
        category = "general"
        if any(kw in message.message.lower() for kw in ["price", "cost", "how much"]):
            category = "pricing"
        elif any(kw in message.message.lower() for kw in ["order", "buy", "purchase"]):
            category = "orders"
        elif any(kw in message.message.lower() for kw in ["problem", "issue", "help"]):
            category = "support"
        
        return ChatResponse(
            response=bot_response,
            is_human_needed=is_escalated,
            category=category
        )
    
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/knowledge/add")
async def add_knowledge(kb: KnowledgeBase):
    """Add company knowledge to the bot"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO company_knowledge (company_id, knowledge_text, category, created_at) VALUES (?, ?, ?, ?)",
            (kb.company_id, kb.content, kb.category, datetime.now().isoformat())
        )
        
        conn.commit()
        conn.close()
        
        return {"status": "success", "message": "Knowledge added"}
    
    except Exception as e:
        logger.error(f"Knowledge add error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/conversations/{user_id}")
async def get_conversation(user_id: str):
    """Retrieve full conversation history for a user"""
    try:
        history = get_conversation_history(user_id)
        
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT platform, created_at, updated_at, resolved FROM conversations WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {
            "user_id": user_id,
            "platform": row[0],
            "created_at": row[1],
            "updated_at": row[2],
            "resolved": row[3],
            "messages": history
        }
    
    except Exception as e:
        logger.error(f"Get conversation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/conversations/{user_id}/resolve")
async def resolve_conversation(user_id: str):
    """Mark conversation as resolved"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE conversations SET resolved = 1 WHERE user_id = ?",
            (user_id,)
        )
        
        conn.commit()
        conn.close()
        
        return {"status": "success", "message": "Conversation marked as resolved"}
    
    except Exception as e:
        logger.error(f"Resolve error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "AI Chatbot"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
CONTENT GENERATION PIPELINE
Automatically generates product descriptions, blog posts, SEO content
Manages content calendars and publishing workflows
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
from dotenv import load_dotenv
import sqlite3
from datetime import datetime, timedelta
import logging
import json

from anthropic import Anthropic

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Content Generation Pipeline", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Anthropic()
DB_FILE = "content_generation.db"

def init_db():
    """Initialize database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS content_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        content_type TEXT,
        title TEXT,
        description TEXT,
        content TEXT,
        status TEXT,
        created_at TIMESTAMP,
        published_at TIMESTAMP,
        seo_score REAL
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS content_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        template_name TEXT,
        template_structure TEXT,
        created_at TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS content_calendar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT,
        scheduled_date TIMESTAMP,
        content_id INTEGER,
        status TEXT,
        created_at TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class ProductDescription(BaseModel):
    company_id: str
    product_name: str
    product_category: str
    key_features: List[str]
    target_audience: str
    tone: str = "professional"  # "professional", "casual", "luxury"

class BlogPost(BaseModel):
    company_id: str
    topic: str
    keywords: List[str]
    target_length: int = 1500  # words
    tone: str = "informative"

class ContentTemplate(BaseModel):
    company_id: str
    template_name: str
    template_structure: str  # JSON structure for the template

class ScheduleContent(BaseModel):
    company_id: str
    content_id: int
    scheduled_date: str  # ISO format

async def generate_product_description(request: ProductDescription) -> dict:
    """Generate product description using AI"""
    try:
        prompt = f"""
Generate a compelling product description for e-commerce.

Product: {request.product_name}
Category: {request.product_category}
Key Features: {', '.join(request.key_features)}
Target Audience: {request.target_audience}
Tone: {request.tone}

Requirements:
1. Attention-grabbing headline (under 70 characters)
2. Compelling short description (100-150 words)
3. Detailed description (200-300 words)
4. Benefits list (5-7 points)
5. SEO-optimized meta description (155 characters max)
6. 5-10 relevant keywords

Format as JSON:
{{
    "headline": "...",
    "short_description": "...",
    "detailed_description": "...",
    "benefits": [...],
    "meta_description": "...",
    "keywords": [...],
    "estimated_seo_score": 0-100
}}"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            return json.loads(response_text[start_idx:end_idx])
        else:
            return {"error": "Could not parse response", "raw": response_text}
    
    except Exception as e:
        logger.error(f"Product description error: {str(e)}")
        return {"error": str(e)}

async def generate_blog_post(request: BlogPost) -> dict:
    """Generate blog post content"""
    try:
        prompt = f"""
Write a professional blog post.

Topic: {request.topic}
Target Keywords: {', '.join(request.keywords)}
Target Length: {request.target_length} words
Tone: {request.tone}

Requirements:
1. Compelling headline
2. Meta description (160 characters max)
3. Introduction (100-150 words)
4. Main sections (3-5 sections, 300-500 words each)
5. Conclusion (100-150 words)
6. Call-to-action
7. Relevant internal/external link suggestions
8. SEO analysis

Format as JSON:
{{
    "headline": "...",
    "meta_description": "...",
    "introduction": "...",
    "sections": [
        {{"title": "...", "content": "..."}}
    ],
    "conclusion": "...",
    "cta": "...",
    "suggested_links": [...],
    "estimated_word_count": 0,
    "seo_score": 0-100,
    "keywords_used": [...]
}}"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            return json.loads(response_text[start_idx:end_idx])
        else:
            return {"error": "Could not parse response"}
    
    except Exception as e:
        logger.error(f"Blog post error: {str(e)}")
        return {"error": str(e)}

async def generate_social_media_posts(topic: str, platform: str = "all") -> dict:
    """Generate social media content"""
    try:
        platform_specs = {
            "twitter": {"max_chars": 280, "hashtags": 2},
            "linkedin": {"max_chars": 3000, "tone": "professional"},
            "instagram": {"max_chars": 2200, "tone": "engaging"},
            "facebook": {"max_chars": 500, "tone": "conversational"}
        }
        
        if platform == "all":
            platforms_to_generate = list(platform_specs.keys())
        else:
            platforms_to_generate = [platform]
        
        prompt = f"""
Generate social media posts for topic: {topic}

Platforms: {', '.join(platforms_to_generate)}

Requirements:
1. Platform-appropriate tone and length
2. Engaging hooks
3. Relevant hashtags/emojis
4. Call-to-action
5. Posting time recommendations

Format as JSON:
{{
    "posts": [
        {{
            "platform": "...",
            "content": "...",
            "hashtags": [...],
            "best_posting_time": "...",
            "estimated_engagement": "high/medium/low"
        }}
    ]
}}"""

        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        response_text = message.content[0].text
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        
        if start_idx != -1:
            return json.loads(response_text[start_idx:end_idx])
        else:
            return {"error": "Could not parse response"}
    
    except Exception as e:
        logger.error(f"Social media error: {str(e)}")
        return {"error": str(e)}

@app.post("/generate/product-description")
async def create_product_description(request: ProductDescription, background_tasks: BackgroundTasks):
    """Generate product description"""
    try:
        content = await generate_product_description(request)
        
        # Save to database
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO content_tasks
        (company_id, content_type, title, description, content, status, created_at, seo_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.company_id,
            "product_description",
            content.get("headline", request.product_name),
            request.product_name,
            json.dumps(content),
            "draft",
            datetime.now().isoformat(),
            content.get("estimated_seo_score", 0)
        ))
        
        conn.commit()
        content_id = cursor.lastrowid
        conn.close()
        
        return {
            "content_id": content_id,
            "content": content,
            "status": "created"
        }
    
    except Exception as e:
        logger.error(f"Product generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/blog-post")
async def create_blog_post(request: BlogPost):
    """Generate blog post"""
    try:
        content = await generate_blog_post(request)
        
        # Save to database
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO content_tasks
        (company_id, content_type, title, description, content, status, created_at, seo_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.company_id,
            "blog_post",
            content.get("headline", request.topic),
            request.topic,
            json.dumps(content),
            "draft",
            datetime.now().isoformat(),
            content.get("seo_score", 0)
        ))
        
        conn.commit()
        content_id = cursor.lastrowid
        conn.close()
        
        return {
            "content_id": content_id,
            "content": content,
            "status": "created"
        }
    
    except Exception as e:
        logger.error(f"Blog generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/social-media")
async def create_social_posts(topic: str, platform: str = "all"):
    """Generate social media posts"""
    try:
        content = await generate_social_media_posts(topic, platform)
        return {"content": content, "status": "generated"}
    
    except Exception as e:
        logger.error(f"Social media generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/content/{content_id}")
async def get_content(content_id: int):
    """Retrieve generated content"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM content_tasks WHERE id = ?",
            (content_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=404, detail="Content not found")
        
        return {
            "id": row[0],
            "content_type": row[2],
            "title": row[3],
            "content": json.loads(row[5]),
            "status": row[6],
            "created_at": row[7],
            "seo_score": row[9]
        }
    
    except Exception as e:
        logger.error(f"Get content error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/schedule")
async def schedule_content(request: ScheduleContent):
    """Schedule content for publishing"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        cursor.execute("""
        INSERT INTO content_calendar
        (company_id, scheduled_date, content_id, status, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (
            request.company_id,
            request.scheduled_date,
            request.content_id,
            "scheduled",
            datetime.now().isoformat()
        ))
        
        conn.commit()
        schedule_id = cursor.lastrowid
        conn.close()
        
        return {"schedule_id": schedule_id, "status": "scheduled"}
    
    except Exception as e:
        logger.error(f"Schedule error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "Content Generation Pipeline"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)

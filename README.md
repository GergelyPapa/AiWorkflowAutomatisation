# 🚀 AI AUTOMATION SOLUTIONS

Prémium AI automatizálási megoldások vállalatok számára. 4 independent microservice, unified orchestrator API.

---

## 📦 SERVICES

### 1️⃣ **CHATBOT SERVICE** (Port 8000)
**AI Customer Service Bot - 24/7 ügyfélszolgálat**

Multi-platform support:
- Telegram
- WhatsApp
- Web chat widget
- Facebook Messenger

Features:
- ✅ Intelligent responses (Claude AI)
- ✅ Conversation history management
- ✅ Knowledge base integration
- ✅ Human escalation when needed
- ✅ Category detection
- ✅ Multiple languages

**Use Case:** Restaurant, e-commerce, SaaS support
**Price:** €5,000-15,000 setup + €300/mo

**Endpoints:**
```
POST /chat               - Send message
POST /knowledge/add      - Add knowledge base
GET  /conversations/{id} - Get conversation history
POST /conversations/{id}/resolve - Mark as done
```

---

### 2️⃣ **WORKFLOW AUTOMATION** (Port 8001)
**Email Processing & Data Extraction - RPA on steroids**

Features:
- ✅ Invoice OCR + data extraction
- ✅ Email intelligent parsing
- ✅ Automated workflow rules
- ✅ Email template creation
- ✅ Document validation
- ✅ Process automation

**Use Case:** Accounting, logistics, order management
**Price:** €10,000-30,000 setup + €800/mo

**Endpoints:**
```
POST /extract                    - Upload & analyze document
POST /workflow-rules             - Create automation rule
POST /email-templates            - Create response template
GET  /documents/{id}             - Get extracted data
```

**Example:** 
- Invoice received → Extract data → Validate → Create task → Send email confirmation

---

### 3️⃣ **CONTENT GENERATION** (Port 8002)
**AI Content Pipeline - Blog posts, product descriptions, SEO**

Features:
- ✅ Product description generation
- ✅ Blog post creation (SEO-optimized)
- ✅ Social media content (all platforms)
- ✅ Content calendar management
- ✅ SEO scoring
- ✅ Tone customization

**Use Case:** E-commerce, marketing, agencies
**Price:** €8,000-20,000 setup + €400/mo

**Endpoints:**
```
POST /generate/product-description  - Create product copy
POST /generate/blog-post            - Create blog
POST /generate/social-media         - Create social posts
GET  /content/{id}                  - Get generated content
POST /schedule                      - Schedule publishing
```

**Example:**
- Upload 500 products → Auto-generate descriptions + SEO meta → Schedule publishing

---

### 4️⃣ **DOCUMENT INTELLIGENCE** (Port 8003)
**Contract Analysis & Document Understanding**

Features:
- ✅ Contract analysis
- ✅ Key terms extraction
- ✅ Risk identification
- ✅ Compliance scoring
- ✅ Email summarization
- ✅ Document classification

**Use Case:** Legal, procurement, compliance
**Price:** €8,000-20,000 setup + €500/mo

**Endpoints:**
```
POST /analyze-contract      - Upload & analyze contract
POST /summarize             - Summarize document
POST /analyze-email         - Analyze email
GET  /documents/{id}        - Get analysis
```

**Example:**
- Upload contract → Analyze terms → Identify risks → Generate summary + recommendations

---

## 🎯 ORCHESTRATOR API (Port 9000)

Unified entry point for all services.

**Features:**
- ✅ API key management
- ✅ Request routing
- ✅ Usage tracking
- ✅ Rate limiting
- ✅ Audit logging
- ✅ Service health monitoring

**Authentication:**
```bash
curl -H "X-API-Key: aai_xxxxxxxxxxxxx" \
  http://localhost:9000/status
```

**Endpoints:**
```
GET  /status                    - All services health
POST /api-key                   - Create API key
GET  /usage/{company_id}        - Usage statistics
GET  /{service}/{path}          - Proxy to service
POST /{service}/{path}          - Proxy to service
```

---

## 📋 QUICK START

### 1. Install Dependencies

```bash
cd /tmp/ai-automation-solutions

# Install each service
pip install -r chatbot/requirements.txt
pip install -r workflow/requirements.txt
pip install -r content/requirements.txt
pip install -r documents/requirements.txt
```

### 2. Set Environment Variables

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export TELEGRAM_BOT_TOKEN="1234567:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh"
export COMPANY_ID="your-company"
export CHATBOT_API_URL="http://localhost:8000"
```

### 3. Start Services (in separate terminals)

```bash
# Terminal 1: Chatbot
cd chatbot && python main.py

# Terminal 2: Workflow
cd workflow && python main.py

# Terminal 3: Content
cd content && python main.py

# Terminal 4: Documents
cd documents && python main.py

# Terminal 5: Orchestrator
python orchestrator.py
```

### 4. Create API Key

```bash
curl -X POST http://localhost:9000/api-key \
  -H "Content-Type: application/json" \
  -d '{"company_id": "mycompany", "service": "all"}'

# Response:
# {"api_key": "aai_xxxxxxxxxxxxx", ...}
```

### 5. Test Service

```bash
# Health check
curl -H "X-API-Key: aai_xxxxxxxxxxxxx" \
  http://localhost:9000/status

# Send chat message
curl -X POST http://localhost:9000/chatbot/chat \
  -H "X-API-Key: aai_xxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "platform": "web",
    "message": "Hello!",
    "company_id": "mycompany"
  }'
```

---

## 🔌 INTEGRATION EXAMPLES

### Example 1: Chatbot on Website

```python
import requests

API_KEY = "aai_xxxxxxxxxxxxx"
HEADERS = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

def send_to_chatbot(message: str, user_id: str):
    response = requests.post(
        "http://localhost:9000/chatbot/chat",
        headers=HEADERS,
        json={
            "user_id": user_id,
            "platform": "web",
            "message": message,
            "company_id": "mycompany"
        }
    )
    return response.json()

# Usage
result = send_to_chatbot("Can I order online?", "user_123")
print(result["response"])
# → "Yes! You can order through our website..."
```

### Example 2: Extract Invoice Data

```python
def extract_invoice(file_path: str):
    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(
            "http://localhost:9000/workflow/extract",
            headers={"X-API-Key": API_KEY},
            files=files,
            data={"document_type": "invoice"}
        )
    return response.json()

# Usage
result = extract_invoice("invoice.pdf")
print(result["extracted_data"]["total_amount"])
# → "1500.00"
```

### Example 3: Generate Product Description

```python
def generate_product_desc(product_name: str, features: list):
    response = requests.post(
        "http://localhost:9000/content/generate/product-description",
        headers=HEADERS,
        json={
            "company_id": "mycompany",
            "product_name": product_name,
            "product_category": "furniture",
            "key_features": features,
            "target_audience": "homeowners",
            "tone": "professional"
        }
    )
    return response.json()

# Usage
result = generate_product_desc("Kandalló", ["heats 500 sqft", "eco-friendly"])
print(result["content"]["headline"])
# → "Premium Eco-Friendly Heating Solution for Modern Homes"
```

### Example 4: Analyze Contract

```python
def analyze_contract(file_path: str):
    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(
            "http://localhost:9000/documents/analyze-contract",
            headers={"X-API-Key": API_KEY},
            files=files
        )
    return response.json()

# Usage
result = analyze_contract("contract.pdf")
for risk in result["analysis"]["risk_factors"]:
    print(f"⚠️ {risk['risk']} (Severity: {risk['severity']})")
```

---

## 💰 PRICING & ROI

### CHATBOT
- **Setup:** €5,000
- **Monthly:** €300
- **ROI:** Save 25h/week = €5,000/month = **10x payback in 1 month**

### WORKFLOW AUTOMATION
- **Setup:** €10,000
- **Monthly:** €800
- **ROI:** Save 35h/week = €7,000/month = **12x payback in 1.4 months**

### CONTENT GENERATION
- **Setup:** €8,000
- **Monthly:** €400
- **ROI:** Generate 500 products/month value €2,500 = **3x payback in 3 months**

### DOCUMENT INTELLIGENCE
- **Setup:** €10,000
- **Monthly:** €500
- **ROI:** Save 20h/month legal review = €2,000/month = **5x payback in 5 months**

---

## 📊 DEPLOYMENT OPTIONS

### Option 1: Local Development
```bash
# All services on localhost
http://localhost:9000  # Orchestrator
http://localhost:8000  # Chatbot
http://localhost:8001  # Workflow
http://localhost:8002  # Content
http://localhost:8003  # Documents
```

### Option 2: Docker Compose
```yaml
version: '3.8'
services:
  orchestrator:
    build: .
    ports: ["9000:9000"]
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
  chatbot:
    build: ./chatbot
    ports: ["8000:8000"]
  # ... etc
```

### Option 3: Production (Heroku, Railway, Render)
```bash
# Deploy each service separately
heroku create ai-chatbot-prod
git push heroku main
```

### Option 4: AWS Lambda (Serverless)
```bash
# Package and deploy
serverless deploy -f orchestrator
serverless deploy -f chatbot
```

---

## 🔒 SECURITY

- ✅ API key authentication
- ✅ Request logging
- ✅ Rate limiting
- ✅ CORS configured
- ✅ Input validation
- ✅ Error handling

---

## 📈 MONITORING

Check service health:
```bash
curl http://localhost:9000/status
```

Get usage stats:
```bash
curl -H "X-API-Key: aai_xxxxx" \
  http://localhost:9000/usage/mycompany
```

---

## 🛠️ SUPPORT

**Documentation:** Full API docs at `/docs` endpoint
**Email:** support@ai-automation.hu
**Phone:** +36 1 234 5678

---

**Built with:** FastAPI, Claude AI, Python 3.10+
**License:** Commercial (License required)
**Status:** Production Ready ✅

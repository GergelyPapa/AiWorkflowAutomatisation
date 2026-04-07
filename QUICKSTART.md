# ⚡ QUICK START - 5 MINUTES

Gyorsabb mint az ég!

---

## 1️⃣ START SERVICES

```bash
cd /tmp/ai-automation-solutions

# Terminal 1
cd chatbot && pip install -r requirements.txt && python main.py

# Terminal 2 (new)
cd workflow && pip install -r requirements.txt && python main.py

# Terminal 3 (new)
cd content && pip install -r requirements.txt && python main.py

# Terminal 4 (new)
cd documents && pip install -r requirements.txt && python main.py

# Terminal 5 (new)
pip install httpx && python orchestrator.py
```

---

## 2️⃣ GET API KEY

```bash
curl -X POST http://localhost:9000/api-key \
  -H "Content-Type: application/json" \
  -d '{"company_id": "test", "service": "all"}'
```

Copy the `api_key` from response.

---

## 3️⃣ TEST CHATBOT

```bash
export API_KEY="aai_xxxxxxxxxxxxx"

curl -X POST http://localhost:9000/chatbot/chat \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user1",
    "platform": "web",
    "message": "Hello! Can I order online?",
    "company_id": "test"
  }'
```

**Response:**
```json
{
  "response": "Yes! You can order through our website...",
  "is_human_needed": false,
  "category": "orders"
}
```

---

## 4️⃣ TEST CONTENT GENERATION

```bash
curl -X POST http://localhost:9000/content/generate/product-description \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "company_id": "test",
    "product_name": "Premium Kandalló",
    "product_category": "Home Heating",
    "key_features": ["eco-friendly", "900W heating", "smart controls"],
    "target_audience": "homeowners",
    "tone": "professional"
  }'
```

---

## 5️⃣ TEST DOCUMENT ANALYSIS

```bash
curl -X POST http://localhost:9000/documents/summarize \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Subject: New contract proposal. Dear partner, we propose...",
    "doc_type": "contract"
  }'
```

---

## 6️⃣ ADD CHATBOT KNOWLEDGE

```bash
curl -X POST http://localhost:9000/chatbot/knowledge/add \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "company_id": "test",
    "content": "We open 9am-6pm Monday-Saturday. Sunday closed.",
    "category": "opening_hours"
  }'
```

---

## 🔗 API ENDPOINTS REFERENCE

### Chatbot
```
POST /chat
POST /knowledge/add
GET  /conversations/{id}
POST /conversations/{id}/resolve
```

### Workflow
```
POST /extract               (upload document)
POST /workflow-rules        (create automation)
POST /email-templates       (create template)
GET  /documents/{id}
```

### Content
```
POST /generate/product-description
POST /generate/blog-post
POST /generate/social-media
GET  /content/{id}
POST /schedule
```

### Documents
```
POST /analyze-contract
POST /summarize
POST /analyze-email
GET  /documents/{id}
```

---

## 💬 TELEGRAM BOT (Optional)

```bash
# Set TELEGRAM_BOT_TOKEN env var
export TELEGRAM_BOT_TOKEN="123456:ABCDEFG..."

# Run telegram bot
cd chatbot && python telegram_bot.py
```

Send message to bot on Telegram → AI responds!

---

## 📊 CHECK STATUS

```bash
curl -H "X-API-Key: $API_KEY" \
  http://localhost:9000/status
```

**Response:**
```json
{
  "services": [
    {"service": "chatbot", "status": "healthy", "latency": 0.045},
    {"service": "workflow", "status": "healthy", "latency": 0.052},
    {"service": "content", "status": "healthy", "latency": 0.048},
    {"service": "documents", "status": "healthy", "latency": 0.051}
  ]
}
```

---

## 📈 CHECK USAGE

```bash
curl -H "X-API-Key: $API_KEY" \
  http://localhost:9000/usage/test
```

---

## 🎯 READY FOR CLIENTS

Your AI automation platform is live!

**Next steps:**
1. Customize knowledge base for client
2. Set up Telegram bot for their account
3. Connect to their systems
4. Start using!

---

## 🆘 TROUBLESHOOTING

### Service not starting?
```bash
# Check port already in use
lsof -i :8000
lsof -i :9000

# Kill process
kill -9 <PID>
```

### API key not working?
```bash
# Verify key format
curl http://localhost:9000/

# Recreate key
curl -X POST http://localhost:9000/api-key ...
```

### Slow response?
```bash
# Check service health
curl http://localhost:9000/status

# Restart slow service
# (from its terminal: Ctrl+C, run again)
```

---

**Done! 🎉 Your AI automation platform is ready!**

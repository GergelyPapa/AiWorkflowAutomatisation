# 🚀 DEPLOYMENT GUIDE

Gyors deployment opciók mindegyik platformra.

---

## 📍 LOCAL DEVELOPMENT

```bash
# 1. Clone / Setup
cd /tmp/ai-automation-solutions

# 2. Install dependencies
pip install -r chatbot/requirements.txt
pip install -r workflow/requirements.txt
pip install -r content/requirements.txt
pip install -r documents/requirements.txt

# 3. Set env vars
export ANTHROPIC_API_KEY="sk-ant-..."
export TELEGRAM_BOT_TOKEN="123:ABC..."

# 4. Start all services (in separate terminals)
python chatbot/main.py &
python workflow/main.py &
python content/main.py &
python documents/main.py &
python orchestrator.py

# 5. Test
curl http://localhost:9000/status
```

---

## 🐳 DOCKER

### Dockerfile (each service)

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

ENV ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}

CMD ["python", "main.py"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  chatbot:
    build:
      context: .
      dockerfile: chatbot/Dockerfile
    ports:
      - "8000:8000"
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    restart: always

  workflow:
    build:
      context: .
      dockerfile: workflow/Dockerfile
    ports:
      - "8001:8001"
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    restart: always

  content:
    build:
      context: .
      dockerfile: content/Dockerfile
    ports:
      - "8002:8002"
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    restart: always

  documents:
    build:
      context: .
      dockerfile: documents/Dockerfile
    ports:
      - "8003:8003"
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    restart: always

  orchestrator:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "9000:9000"
    depends_on:
      - chatbot
      - workflow
      - content
      - documents
    environment:
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
    restart: always

volumes:
  chatbot_data:
  workflow_data:
  content_data:
  documents_data:
```

### Run Docker Compose

```bash
docker-compose up -d

# View logs
docker-compose logs -f orchestrator

# Stop
docker-compose down
```

---

## 🌐 VERCEL (Frontend) + RAILWAY (Backend)

### Step 1: Deploy Backend on Railway

```bash
# 1. Install Railway CLI
npm i -g @railway/cli

# 2. Login
railway login

# 3. Create new project
railway init

# 4. Configure services
# Add environment variables:
ANTHROPIC_API_KEY=sk-ant-...
TELEGRAM_BOT_TOKEN=123:ABC...

# 5. Deploy
railway up
```

### Step 2: Create Next.js Frontend

```bash
# Create dashboard for managing automations
npx create-next-app@latest ai-automation-dashboard

# Add API integration
# pages/api/proxy.ts - proxy to orchestrator
```

### Step 3: Deploy Frontend on Vercel

```bash
git push origin main
# Vercel auto-deploys from GitHub
```

---

## ☁️ AWS DEPLOYMENT (Production-Grade)

### 1. Create Lambda Functions

```python
# lambda_handler.py
import json
import requests

def lambda_handler(event, context):
    service = event['pathParameters']['service']
    path = event['pathParameters']['path']
    
    response = requests.post(
        f"https://orchestrator.example.com/{service}/{path}",
        headers={"X-API-Key": os.getenv("API_KEY")},
        json=json.loads(event['body'])
    )
    
    return {
        "statusCode": response.status_code,
        "body": json.dumps(response.json())
    }
```

### 2. Create RDS Database

```bash
# Create PostgreSQL RDS instance
aws rds create-db-instance \
  --db-instance-identifier ai-automation \
  --engine postgres \
  --allocated-storage 20
```

### 3. Deploy with SAM

```yaml
# template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Globals:
  Function:
    Timeout: 60
    MemorySize: 512
    Runtime: python3.10
    Environment:
      Variables:
        ANTHROPIC_API_KEY: !Ref AnthropicKey

Parameters:
  AnthropicKey:
    Type: String
    NoEcho: true

Resources:
  OrchestratorFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: orchestrator/
      Handler: orchestrator.lambda_handler
      Runtime: python3.10
      Events:
        ApiEvent:
          Type: Api
          Properties:
            RestApiId: !Ref ApiGateway
            Path: /{service}/{proxy+}
            Method: ANY

  ApiGateway:
    Type: AWS::ApiGateway::RestApi
    Properties:
      Name: ai-automation-api

Outputs:
  ApiEndpoint:
    Value: !Sub 'https://${ApiGateway}.execute-api.${AWS::Region}.amazonaws.com/Prod'
```

```bash
# Deploy
sam deploy --guided
```

---

## 🚀 HEROKU DEPLOYMENT

### 1. Create Heroku App

```bash
heroku create ai-automation-orchestrator
heroku create ai-automation-chatbot
heroku create ai-automation-workflow
heroku create ai-automation-content
heroku create ai-automation-documents
```

### 2. Create Procfile

```
# Procfile
web: gunicorn -w 4 -k uvicorn.workers.UvicornWorker orchestrator:app
```

### 3. Set Environment Variables

```bash
heroku config:set ANTHROPIC_API_KEY=sk-ant-...
heroku config:set TELEGRAM_BOT_TOKEN=123:ABC...
```

### 4. Deploy

```bash
git push heroku main

# View logs
heroku logs --tail

# Scale dyno
heroku dyno:scale web=2
```

---

## 📦 RENDER DEPLOYMENT

### 1. Connect GitHub

```bash
# Push to GitHub
git push origin main
```

### 2. Create Web Services

Go to https://dashboard.render.com

- Service name: `ai-automation-orchestrator`
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker orchestrator:app`
- Environment: Add API keys

### 3. Configure PostgreSQL

- Create PostgreSQL instance
- Set DATABASE_URL env var

### 4. Deploy

Click "Deploy" - done!

---

## 🔧 SYSTEMD (Linux Server)

### 1. Create Service File

```ini
# /etc/systemd/system/ai-automation.service
[Unit]
Description=AI Automation Platform
After=network.target

[Service]
Type=simple
User=ai-automation
WorkingDirectory=/opt/ai-automation
Environment="PATH=/opt/ai-automation/venv/bin"
Environment="ANTHROPIC_API_KEY=sk-ant-..."
ExecStart=/opt/ai-automation/venv/bin/python orchestrator.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 2. Enable & Start

```bash
sudo systemctl daemon-reload
sudo systemctl enable ai-automation
sudo systemctl start ai-automation

# Check status
sudo systemctl status ai-automation
```

### 3. Setup Nginx Reverse Proxy

```nginx
# /etc/nginx/sites-available/ai-automation
server {
    listen 80;
    server_name api.ai-automation.hu;

    location / {
        proxy_pass http://localhost:9000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo nginx -t
sudo systemctl restart nginx
```

---

## 🔐 SSL CERTIFICATE (Let's Encrypt)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d api.ai-automation.hu

# Auto-renew
sudo systemctl enable certbot.timer
```

---

## 📊 MONITORING & LOGGING

### Datadog Integration

```python
# Add to main.py
from datadog import initialize, api

options = {
    'api_key': os.getenv('DATADOG_API_KEY'),
    'app_key': os.getenv('DATADOG_APP_KEY')
}

initialize(**options)

# Log metrics
api.Metric.send(
    metric='ai_automation.requests',
    points=1,
    tags=['service:chatbot']
)
```

### Sentry Error Tracking

```python
import sentry_sdk

sentry_sdk.init(
    dsn="https://...@sentry.io/...",
    traces_sample_rate=1.0
)
```

---

## 🚨 HEALTH CHECKS & AUTO-HEALING

### Setup Health Check

```bash
# Every 5 minutes, check service health
*/5 * * * * curl -f http://localhost:9000/status || systemctl restart ai-automation
```

### Cloudflare Configuration

- Set health check endpoint: `/status`
- Failover to backup servers
- Auto-healing enabled

---

## 📈 LOAD BALANCING

### NGINX Load Balancer

```nginx
upstream ai_automation {
    server orchestrator1.example.com:9000;
    server orchestrator2.example.com:9000;
    server orchestrator3.example.com:9000;
}

server {
    listen 80;
    location / {
        proxy_pass http://ai_automation;
    }
}
```

---

## 🎯 PRODUCTION CHECKLIST

- ✅ API keys secured (use .env)
- ✅ Database backups configured
- ✅ SSL/TLS enabled
- ✅ Rate limiting configured
- ✅ Logging & monitoring active
- ✅ Auto-scaling enabled
- ✅ Health checks working
- ✅ Error handling robust
- ✅ Documentation updated
- ✅ Team trained

---

**Deployment Complete! 🎉**

Service available at: https://api.ai-automation.hu
Dashboard: https://dashboard.ai-automation.hu
Documentation: https://docs.ai-automation.hu

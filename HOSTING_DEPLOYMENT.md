# 🚀 FREE HOSTING DEPLOYMENT GUIDE

Deploy your AI automation platform to free hosting!

---

## 📍 OPTION 1: RAILWAY (Recommended - Free Tier)

Railway has a generous free tier: **$5/month credits** = usually free!

### Step 1: Sign Up
```bash
# Go to: https://railway.app
# Click "Sign up"
# Connect GitHub account
```

### Step 2: Create New Project
```bash
# Click "New Project"
# Select "Deploy from GitHub"
# Find: ai-automation-solutions
# Click "Deploy"
```

### Step 3: Set Environment Variable
```bash
# In Railway Dashboard:
# Settings > Variables
# Add:
#   ANTHROPIC_API_KEY: sk-ant-xxxxx
#   (Get from https://console.anthropic.com)
```

### Step 4: Deploy
```bash
# Railway auto-deploys from GitHub
# Watch the build logs
# When green ✅ = Live!
```

### Step 5: Get URL
```bash
# In Railway > Settings > Deployment
# Your URL: https://ai-automation-solutions-prod.railway.app
```

### Test Endpoint
```bash
curl https://ai-automation-solutions-prod.railway.app/status
# Should return: {"services": [...]}
```

**Cost:** FREE (€5/month credits usually covers it)
**Time:** 5 minutes
**Auto-deploy:** Yes, on every git push

---

## 📍 OPTION 2: RENDER (Free Tier)

Completely free, but with limitations (auto-spins down after 15 min inactivity).

### Step 1: Sign Up
```bash
# Go to: https://render.com
# Sign up with GitHub
```

### Step 2: Create Web Service
```bash
# Dashboard > New > Web Service
# Connect Repository: ai-automation-solutions
# Name: ai-automation-orchestrator
# Environment: Python 3
# Build Command: pip install --upgrade pip && pip install httpx fastapi uvicorn anthropic
# Start Command: python -u orchestrator.py
# Plan: Free
```

### Step 3: Set Environment
```bash
# Environment > Add Environment Variable
# ANTHROPIC_API_KEY: sk-ant-xxxxx
```

### Step 4: Deploy
```bash
# Click "Create Web Service"
# Wait for build (~2 min)
# When green ✅ = Live!
```

### Step 5: Get URL
```bash
# Dashboard shows your URL
# Example: https://ai-automation-orchestrator.onrender.com
```

### Test
```bash
curl https://ai-automation-orchestrator.onrender.com/status
```

**Cost:** FREE (with 15-min inactivity spin-down)
**Time:** 5 minutes
**Auto-deploy:** Yes

**Note:** Free tier spins down after 15 min idle. Requests wake it up (~30 sec). For production, upgrade to paid tier.

---

## 📍 OPTION 3: HEROKU (Free Tier Removed - Use Railway/Render)

Heroku removed free tier in November 2022. Use Railway or Render instead.

---

## 📍 OPTION 4: REPLIT (Super Easy, Free)

For beginners - no config needed!

### Step 1: Create Replit
```bash
# Go to: https://replit.com
# Click "Create Repl"
# Select "Python"
# Name: ai-automation-solutions
```

### Step 2: Upload Files
```bash
# Drag & drop all files
# Or: git clone from GitHub
git clone https://github.com/YOURUSERNAME/ai-automation-solutions
```

### Step 3: Install Dependencies
```bash
# In Replit terminal:
pip install httpx fastapi uvicorn anthropic
```

### Step 4: Create .env
```bash
# Create file: .env
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### Step 5: Run
```bash
# Click "Run"
# Select: python orchestrator.py
```

### Step 6: Get URL
```bash
# Replit gives you: https://ai-automation-solutions.replit.dev
# Already public!
```

**Cost:** FREE
**Time:** 10 minutes
**Best for:** Quick demos, learning

---

## 🔄 GITHUB + AUTO-DEPLOY SETUP

Once you deploy to Railway/Render, every `git push` auto-deploys!

### Step 1: Push to GitHub
```bash
cd /tmp/ai-automation-solutions

# If not done yet:
git remote add origin https://github.com/YOURUSERNAME/ai-automation-solutions.git
git branch -M main
git push -u origin main
```

### Step 2: Railway/Render Connects
```bash
# Railway/Render watch your GitHub repo
# On every push: auto-build, auto-deploy
```

### Step 3: Make Changes
```bash
# Locally:
# Edit code, test, commit

git add -A
git commit -m "Feature: add new endpoint"
git push origin main

# Railway/Render auto-deploys in 2-5 minutes! ✨
```

---

## 📊 COMPARISON TABLE

| Platform | Cost | Speed | Ease | Auto-Deploy | Uptime |
|----------|------|-------|------|-------------|--------|
| Railway | FREE* | 2-5m | ⭐⭐⭐⭐⭐ | ✅ | 99.9% |
| Render | FREE** | 2-5m | ⭐⭐⭐⭐ | ✅ | 95% |
| Replit | FREE | 1m | ⭐⭐⭐⭐⭐ | ✅ | 90% |
| Heroku | Paid | - | ⭐⭐⭐ | ✅ | 99.9% |

*Railway: €5/month free credits
**Render: Free tier spins down after 15 min

---

## 🎯 RECOMMENDED: RAILWAY

**Why?**
- Most reliable free tier
- Best for production
- No spin-downs
- Easy to upgrade later
- 5 minutes setup

---

## 🌐 CUSTOM DOMAIN (Optional)

Once deployed:

### Railway
```bash
# Dashboard > Settings > Custom Domains
# Add: api.mycompany.com
# Point DNS: CNAME to railway domain
```

### Render
```bash
# Settings > Custom Domains
# Add your domain
# Update DNS records
```

---

## 📈 NEXT STEPS

### Day 1: Deploy ✅
1. Choose platform (Railway recommended)
2. Connect GitHub
3. Set ANTHROPIC_API_KEY
4. Deploy (2-5 min)
5. Get public URL

### Day 2: Test Production
```bash
# Get your public URL from Railway/Render
export API_URL="https://your-url.railway.app"

# Create API key
curl -X POST $API_URL/api-key \
  -H "Content-Type: application/json" \
  -d '{"company_id": "test"}'

# Test chatbot
curl -X POST $API_URL/chatbot/chat \
  -H "X-API-Key: YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

### Day 3: Share with Clients
```
"Your AI automation platform is live at:"
https://your-url.railway.app

"API Documentation:"
https://github.com/YOURUSERNAME/ai-automation-solutions

"Get started in 5 minutes:"
See QUICKSTART.md
```

---

## 🆘 TROUBLESHOOTING

### "Build failed"
- Check logs in Railway/Render dashboard
- Ensure Dockerfile is correct
- Check Python version (3.10+)

### "Environment variable not set"
- Verify ANTHROPIC_API_KEY is in dashboard
- Redeploy after adding variable
- Check: curl https://your-url/status

### "Service unavailable"
- Railway: Check build logs
- Render: May be spinning up (first request is slow)
- Wait 1-2 minutes, try again

### "API key not working"
- Make sure ANTHROPIC_API_KEY is set
- Restart service after changing variable
- Test: curl https://your-url/status

---

## 🎉 DEPLOYED!

Your AI platform is now:
- ✅ Live on the internet
- ✅ Auto-deployed from GitHub
- ✅ Free forever (or cheap)
- ✅ Ready for clients
- ✅ Scalable

### Tell the world:
```
🚀 Just deployed AI Automation Solutions!

📍 Live at: [YOUR_URL]
📊 4 AI microservices
🤖 Powered by Claude AI
💻 Open source on GitHub

Ready to automate your business!
```

---

**Questions? Check README.md or QUICKSTART.md**

Happy deploying! 🚀

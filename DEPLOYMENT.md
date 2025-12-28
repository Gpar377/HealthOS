# 🚀 HealthOS Deployment Guide

Complete guide for deploying HealthOS to various platforms.

---

## 🌐 Streamlit Cloud (Easiest - FREE)

### Prerequisites
- GitHub account
- Google Gemini API key

### Steps

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

2. **Deploy on Streamlit Cloud**
- Go to [share.streamlit.io](https://share.streamlit.io)
- Click "New app"
- Select your repository
- Set main file: `app.py`
- Click "Advanced settings"

3. **Add Secrets**
In the secrets section, add:
```toml
GOOGLE_API_KEY = "your_gemini_api_key_here"
```

4. **Deploy!**
- Click "Deploy"
- Wait 2-3 minutes
- Your app will be live at: `https://your-app.streamlit.app`

### Updating
```bash
git add .
git commit -m "Update"
git push
# Streamlit auto-deploys on push!
```

---

## 🚂 Railway (Alternative - FREE Tier)

### Prerequisites
- Railway account
- GitHub repository

### Steps

1. **Connect GitHub**
- Go to [railway.app](https://railway.app)
- Click "New Project"
- Select "Deploy from GitHub repo"

2. **Configure**
- Select your repository
- Railway auto-detects Dockerfile

3. **Add Environment Variables**
```
GOOGLE_API_KEY=your_key_here
PORT=8501
```

4. **Deploy**
- Click "Deploy"
- Railway provides a public URL

---

## 🎨 Render (Alternative - FREE Tier)

### Prerequisites
- Render account
- GitHub repository

### Steps

1. **Create Web Service**
- Go to [render.com](https://render.com)
- Click "New +" → "Web Service"
- Connect GitHub repository

2. **Configure**
- Name: `healthos`
- Environment: `Docker`
- Instance Type: `Free`

3. **Environment Variables**
```
GOOGLE_API_KEY=your_key_here
```

4. **Deploy**
- Click "Create Web Service"
- Wait for build to complete

---

## 🐳 Docker (Local/Self-Hosted)

### Quick Start

```bash
# Build image
docker build -t healthos .

# Run container
docker run -p 8501:8501 \
  -e GOOGLE_API_KEY=your_key \
  healthos
```

### Using Docker Compose

```bash
# Create .env file
echo "GOOGLE_API_KEY=your_key" > .env

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Docker

```bash
# Build for production
docker build -t healthos:prod \
  --build-arg ENVIRONMENT=production .

# Run with restart policy
docker run -d \
  --name healthos \
  --restart unless-stopped \
  -p 8501:8501 \
  -e GOOGLE_API_KEY=your_key \
  -v $(pwd)/memory:/app/memory \
  healthos:prod
```

---

## ☁️ AWS (Advanced)

### Using AWS App Runner

1. **Push to ECR**
```bash
# Authenticate
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag
docker build -t healthos .
docker tag healthos:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/healthos:latest

# Push
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/healthos:latest
```

2. **Create App Runner Service**
- Go to AWS App Runner console
- Create service from ECR
- Set port: 8501
- Add environment variable: `GOOGLE_API_KEY`

### Using ECS Fargate

```bash
# Create task definition
aws ecs register-task-definition \
  --cli-input-json file://ecs-task-def.json

# Create service
aws ecs create-service \
  --cluster healthos-cluster \
  --service-name healthos \
  --task-definition healthos:1 \
  --desired-count 1 \
  --launch-type FARGATE
```

---

## 🔧 Environment Variables

### Required
```bash
GOOGLE_API_KEY=your_gemini_api_key
```

### Optional
```bash
ENVIRONMENT=production          # development or production
PORT=8501                       # Streamlit port
```

---

## 🔒 Security Best Practices

### API Key Management

**DO NOT** commit API keys to Git!

**Streamlit Cloud**: Use secrets management
```toml
# .streamlit/secrets.toml (gitignored)
GOOGLE_API_KEY = "your_key"
```

**Docker**: Use environment variables
```bash
docker run -e GOOGLE_API_KEY=$(cat .env | grep GOOGLE_API_KEY | cut -d '=' -f2) healthos
```

**Production**: Use secrets manager
- AWS Secrets Manager
- HashiCorp Vault
- Environment variables from CI/CD

### HTTPS
- Streamlit Cloud: Automatic HTTPS
- Railway/Render: Automatic HTTPS
- Self-hosted: Use nginx with Let's Encrypt

---

## 📊 Monitoring

### Streamlit Cloud
- Built-in analytics dashboard
- View logs in real-time

### Docker
```bash
# View logs
docker logs -f healthos

# Monitor resources
docker stats healthos
```

### Production
- Use CloudWatch (AWS)
- Use Datadog/New Relic
- Set up health checks

---

## 🐛 Troubleshooting

### "No module named 'agents'"
```bash
# Ensure you're in the project root
cd healthos
python app.py
```

### "GOOGLE_API_KEY not found"
```bash
# Check .env file exists
cat .env

# Verify environment variable
echo $GOOGLE_API_KEY
```

### "Port already in use"
```bash
# Change port
streamlit run app.py --server.port=8502
```

### Docker build fails
```bash
# Clear cache and rebuild
docker build --no-cache -t healthos .
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

```yaml
# .github/workflows/deploy.yml
name: Deploy to Streamlit Cloud

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Trigger Streamlit Deploy
        run: echo "Streamlit auto-deploys on push"
```

---

## 📈 Scaling

### Horizontal Scaling
- Deploy multiple instances behind load balancer
- Use Redis for shared state
- Implement session affinity

### Vertical Scaling
- Increase container resources
- Use larger instance types
- Optimize LLM calls

---

## 💰 Cost Optimization

### Free Tier Options
1. **Streamlit Cloud**: 1 free app
2. **Railway**: $5 free credit/month
3. **Render**: 750 hours/month free
4. **Gemini API**: Generous free quota

### Production Costs
- Streamlit Cloud: Free for public apps
- Railway: ~$5-10/month
- AWS App Runner: ~$10-20/month
- Self-hosted: VPS from $5/month

---

## ✅ Pre-Deployment Checklist

- [ ] API key configured
- [ ] Data generated (`python data/generate_data.py`)
- [ ] Dependencies installed
- [ ] `.env` file created (local only)
- [ ] Secrets configured (cloud)
- [ ] Tested locally
- [ ] README updated
- [ ] `.gitignore` includes sensitive files
- [ ] Health check endpoint working
- [ ] Error handling implemented

---

## 🎉 Post-Deployment

### Verify Deployment
1. Visit your app URL
2. Click "Run Daily Planning"
3. Verify agents respond
4. Check decision output
5. Test demo scenario

### Share Your App
- Add URL to README
- Create demo video
- Share on social media
- Submit to hackathon

---

## 📞 Support

If you encounter issues:
1. Check logs
2. Verify API key
3. Review troubleshooting section
4. Open GitHub issue

---

**Happy Deploying! 🚀**

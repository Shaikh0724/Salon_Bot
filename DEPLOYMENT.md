# Deployment Configuration for Streamlit Cloud and AWS

## Streamlit Cloud Deployment

### 1. Create `streamlit_app.py` (for Streamlit Cloud)
```python
# streamlit_app.py - This is what Streamlit Cloud looks for
from app import *
```

### 2. Create `.streamlit/config.toml` Configuration
```toml
[theme]
primaryColor = "#FF006E"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[logger]
level = "info"

[client]
showErrorDetails = true
```

### 3. Deploy to Streamlit Cloud
```bash
# Step 1: Push to GitHub
git init
git add .
git commit -m "Initial commit: Salon Agent"
git push -u origin main

# Step 2: Go to https://share.streamlit.io/
# - Sign in with GitHub
# - Click "New app"
# - Select your repository
# - Select "main" branch
# - Select "app.py" as main file
# - Click "Deploy"
```

## AWS Deployment (ECS + Docker)

### 1. Create `Dockerfile`
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 2. Create `.dockerignore`
```
.git
.gitignore
__pycache__
*.pyc
*.pyo
.pytest_cache
.venv
venv/
.env
data/
*.db
```

### 3. Build and Push to ECR
```bash
# Create ECR repository
aws ecr create-repository --repository-name salon-agent --region us-east-1

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Build Docker image
docker build -t salon-agent:latest .

# Tag for ECR
docker tag salon-agent:latest ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/salon-agent:latest

# Push to ECR
docker push ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/salon-agent:latest
```

### 4. Create ECS Task Definition
```json
{
  "family": "salon-agent",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "salon-agent",
      "image": "ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/salon-agent:latest",
      "portMappings": [
        {
          "containerPort": 8501,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:ACCOUNT_ID:secret:openai-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/salon-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### 5. Create ECS Service
```bash
aws ecs create-service \
    --cluster salon-agent \
    --service-name salon-agent-service \
    --task-definition salon-agent \
    --desired-count 1 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

## Environment Variables Setup

### `.env` File Template
```bash
# OpenAI
OPENAI_API_KEY=sk-xxx

# ElevenLabs (Optional - for voice)
ELEVENLABS_API_KEY=xxx

# Database
DATABASE_PATH=./data/salon.db

# Salon Info
SALON_NAME="My Salon"
SALON_LOCATION="City, Country"
SALON_PHONE="+1-234-567-8900"
SALON_EMAIL="contact@mysalon.com"
```

### AWS Secrets Manager Setup
```bash
# Store secrets securely
aws secretsmanager create-secret \
    --name openai-api-key \
    --secret-string "sk-xxx"

aws secretsmanager create-secret \
    --name elevenlabs-api-key \
    --secret-string "xxx"
```

## Deployment Checklist

- [ ] All dependencies listed in `requirements.txt`
- [ ] `.env.example` created with template vars
- [ ] Database initialized and schema verified
- [ ] Voice features tested locally
- [ ] Admin login credentials changed from defaults
- [ ] All tests passing (`pytest test_salon_agent.py`)
- [ ] API keys properly managed (not in git)
- [ ] HTTPS enabled for PII protection
- [ ] Rate limiting configured
- [ ] Error monitoring setup (e.g., Sentry)

## Post-Deployment Testing

```bash
# 1. Check health
curl https://your-app-url.com/_stcore/health

# 2. Test booking flow
# - Navigate to home page
# - Try voice booking
# - Complete test appointment

# 3. Monitor logs
# Streamlit: https://share.streamlit.io/
# AWS CloudWatch: aws logs tail /ecs/salon-agent --follow

# 4. Verify database
# - Check appointments were created
# - Verify client records
```

## Performance Optimization

### Caching
```python
# Add to app.py
@st.cache_resource
def get_database():
    return SalonDatabase()

@st.cache_data(ttl=3600)
def get_services():
    db = get_database()
    return db.get_all_services()
```

### Rate Limiting
```bash
# Install
pip install slowapi

# Use in app
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
```

## Monitoring & Logging

```python
# Add to config.py or create logging.py
import logging

logger = logging.getLogger(__name__)

handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

logger.info("Application started")
```

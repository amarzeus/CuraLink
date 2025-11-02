# CuraLink v2.0 - Setup Guide

## 🚀 Overview

CuraLink v2.0 is a state-of-the-art AI-powered medical research platform that connects patients and researchers with clinical trials, publications, and health experts. This version features:

- **Multi-Model AI Integration**: GPT-4, Claude-3, Gemini Pro, and BioBERT
- **Advanced Medical NLP**: Medical entity extraction and analysis
- **Semantic Search**: Vector database integration with Pinecone and Weaviate
- **Real-Time Collaboration**: WebSocket-based live features
- **Advanced Caching**: Redis-powered performance optimization
- **Modern Frontend**: Next.js 15 + React 19 + Shadcn/ui

## 📋 Prerequisites

### System Requirements
- **Node.js**: 18.17.0 or higher
- **Python**: 3.9 or higher
- **PostgreSQL**: 13 or higher
- **Redis**: 6.0 or higher
- **Git**: Latest version

### External Services (Optional but Recommended)
- **OpenAI API**: For GPT-4 integration
- **Anthropic API**: For Claude-3 integration
- **Google AI API**: For Gemini Pro integration
- **Pinecone**: Vector database for semantic search
- **Weaviate**: Alternative vector database
- **PubMed API**: For clinical trial data
- **ClinicalTrials.gov API**: For trial matching

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/amarzeus/CuraLink.git
cd CuraLink
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd curalink-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit environment variables
nano .env  # or use your preferred editor
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd ../curalink-frontend

# Install dependencies
npm install

# or if you prefer yarn
yarn install

# Copy environment file
cp .env.example .env.local

# Edit environment variables
nano .env.local
```

### 4. Database Setup

#### PostgreSQL
```bash
# Create database
createdb curalink

# Run migrations
cd ../curalink-backend
alembic upgrade head
```

#### Redis
```bash
# Start Redis server
redis-server

# Or using Docker
docker run -d -p 6379:6379 redis:latest
```

## ⚙️ Configuration

### Backend Environment Variables (.env)

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/curalink

# JWT
JWT_SECRET=your-super-secret-jwt-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080

# AI Services - Multi-Model Integration
OPENAI_API_KEY=sk-your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
GOOGLE_AI_API_KEY=your-google-ai-api-key
GEMINI_API_KEY=your-gemini-api-key

# Vector Databases
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_ENVIRONMENT=your-pinecone-environment
WEAVIATE_URL=your-weaviate-url
WEAVIATE_API_KEY=your-weaviate-api-key

# External APIs
PUBMED_API_KEY=your-pubmed-api-key
CLINICAL_TRIALS_API_KEY=your-clinical-trials-api-key
ORCID_API_KEY=your-orcid-api-key
RESEARCHGATE_API_KEY=your-researchgate-api-key

# Redis & Caching
REDIS_URL=redis://localhost:6379
REDIS_CACHE_TTL=3600

# Message Queue
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# WebSocket & Real-time
WEBSOCKET_ENABLED=true
SOCKETIO_ASYNC_MODE=asgi

# Environment
ENVIRONMENT=development
DEBUG=true

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# Medical Data Compliance
HIPAA_MODE=true
DATA_ENCRYPTION_KEY=your-encryption-key-here
AUDIT_LOG_ENABLED=true
```

### Frontend Environment Variables (.env.local)

```bash
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Authentication
NEXT_PUBLIC_JWT_SECRET=your-jwt-secret

# Feature Flags
NEXT_PUBLIC_ENABLE_AI_FEATURES=true
NEXT_PUBLIC_ENABLE_REALTIME=true
NEXT_PUBLIC_ENABLE_SEMANTIC_SEARCH=true

# Analytics (Optional)
NEXT_PUBLIC_GA_ID=your-google-analytics-id
NEXT_PUBLIC_SENTRY_DSN=your-sentry-dsn
```

## 🚀 Running the Application

### Development Mode

#### Backend
```bash
cd curalink-backend
python main.py
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

#### Frontend
```bash
cd curalink-frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Production Mode

#### Backend with Docker
```bash
# Build Docker image
docker build -t curalink-backend .

# Run with Docker Compose
docker-compose up -d
```

#### Frontend
```bash
# Build for production
npm run build

# Start production server
npm start
```

## 🔧 Advanced Setup

### Vector Database Configuration

#### Pinecone Setup
1. Sign up at [Pinecone](https://app.pinecone.io)
2. Create a new project
3. Create an API key
4. Set up indexes:
   - `clinical-trials` (384 dimensions, cosine similarity)
   - `publications` (384 dimensions, cosine similarity)
   - `experts` (384 dimensions, cosine similarity)

#### Weaviate Setup
```bash
# Using Docker
docker-compose -f docker-compose.weaviate.yml up -d

# Or using Weaviate Cloud Service
# Get your cluster URL and API key from the console
```

### AI Model Setup

#### Download Medical Models
```bash
# Download spaCy models
python -m spacy download en_core_web_sm

# Download medical spaCy (optional)
pip install medspacy

# BioBERT and other models will be downloaded automatically on first use
```

#### Configure API Keys
Ensure all AI service API keys are properly configured in your `.env` file. The system will gracefully degrade if some services are not available.

## 📊 Monitoring and Analytics

### Health Monitoring
```bash
# Check service health
curl http://localhost:8000/health

# Get AI metrics
curl http://localhost:8000/api/v2/ai/metrics

# Check available models
curl http://localhost:8000/api/v2/ai/models
```

### Logging
Logs are configured to output in JSON format. You can integrate with:
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Datadog
- Grafana + Loki
- CloudWatch (AWS)

### Performance Monitoring
- **Cache Hit Rate**: Monitor Redis performance
- **AI Response Times**: Track model latency
- **Vector Search Performance**: Monitor query times
- **WebSocket Connections**: Track real-time users

## 🔒 Security Considerations

### HIPAA Compliance
- Enable `HIPAA_MODE=true` in production
- Configure `DATA_ENCRYPTION_KEY`
- Enable audit logging with `AUDIT_LOG_ENABLED=true`
- Use HTTPS in production
- Implement proper access controls

### API Security
- Rate limiting is enabled by default
- JWT tokens for authentication
- CORS configuration
- Input validation and sanitization

### Data Protection
- Encrypt sensitive data at rest
- Use secure Redis configuration
- Implement proper backup strategies
- Regular security updates

## 🧪 Testing

### Backend Tests
```bash
cd curalink-backend

# Run all tests
pytest

# Run specific test file
pytest tests/test_ai_pipeline.py

# Run with coverage
pytest --cov=app tests/
```

### Frontend Tests
```bash
cd curalink-frontend

# Run unit tests
npm test

# Run E2E tests
npm run test:e2e

# Run with coverage
npm run test:coverage
```

### Integration Tests
```bash
# Test AI services
curl -X POST http://localhost:8000/api/v2/ai/analyze-medical-content \
  -H "Content-Type: application/json" \
  -d '{"text": "Patient has diabetes and hypertension"}'

# Test semantic search
curl -X POST http://localhost:8000/api/v2/ai/semantic-search \
  -H "Content-Type: application/json" \
  -d '{"query": "clinical trials for diabetes", "document_type": "clinical_trial"}'
```

## 🚀 Deployment

### Docker Deployment
```bash
# Build and deploy with Docker Compose
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose -f docker-compose.prod.yml up -d --scale backend=3
```

### Cloud Deployment

#### AWS
- Use ECS or EKS for container orchestration
- RDS for PostgreSQL
- ElastiCache for Redis
- API Gateway for routing
- CloudFront for CDN

#### Google Cloud
- Cloud Run for backend
- Cloud SQL for database
- Memorystore for Redis
- Cloud Load Balancer

#### Azure
- Container Instances or Kubernetes
- Azure Database for PostgreSQL
- Azure Cache for Redis
- Application Gateway

### Environment-Specific Configurations

#### Development
```bash
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
```

#### Staging
```bash
ENVIRONMENT=staging
DEBUG=false
LOG_LEVEL=INFO
RATE_LIMIT_ENABLED=true
```

#### Production
```bash
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=WARNING
HIPAA_MODE=true
AUDIT_LOG_ENABLED=true
RATE_LIMIT_ENABLED=true
```

## 🐛 Troubleshooting

### Common Issues

#### Backend Won't Start
```bash
# Check Python version
python --version  # Should be 3.9+

# Check dependencies
pip list

# Check database connection
psql postgresql://postgres:password@localhost:5432/curalink

# Check Redis connection
redis-cli ping
```

#### AI Services Not Working
```bash
# Check API keys
grep -E "(OPENAI|ANTHROPIC|GEMINI)_API_KEY" .env

# Test AI endpoint
curl http://localhost:8000/api/v2/ai/health

# Check logs
tail -f logs/curalink.log
```

#### Frontend Build Errors
```bash
# Clear node modules
rm -rf node_modules package-lock.json
npm install

# Check Node.js version
node --version  # Should be 18.17.0+

# Check environment variables
cat .env.local
```

#### Performance Issues
```bash
# Check Redis performance
redis-cli info stats

# Monitor AI response times
curl http://localhost:8000/api/v2/ai/metrics

# Check database queries
psql curalink -c "SELECT * FROM pg_stat_activity;"
```

### Getting Help

1. **Check Logs**: Always check application logs first
2. **Health Endpoints**: Use `/health` and `/api/v2/ai/health` endpoints
3. **Documentation**: Refer to API docs at `/docs`
4. **Community**: Join our Discord community
5. **Issues**: Report bugs on GitHub Issues

## 📈 Scaling Considerations

### Horizontal Scaling
- Use load balancers for multiple backend instances
- Implement session affinity for WebSocket connections
- Use Redis cluster for distributed caching
- Configure read replicas for database

### Vertical Scaling
- Monitor CPU and memory usage
- Scale based on AI model usage patterns
- Optimize vector database indexing
- Implement connection pooling

### Performance Optimization
- Enable caching for frequently accessed data
- Use CDN for static assets
- Implement lazy loading for AI models
- Optimize database queries and indexes

## 🔄 Updates and Maintenance

### Updating Dependencies
```bash
# Backend
pip install --upgrade -r requirements.txt

# Frontend
npm update
npm audit fix
```

### Database Migrations
```bash
# Generate new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

### Model Updates
```bash
# Update AI models (will download automatically)
curl -X POST http://localhost:8000/api/v2/ai/models/refresh
```

## 📚 Additional Resources

- [API Documentation](http://localhost:8000/docs)
- [Frontend Component Library](https://ui.shadcn.com/)
- [BioBERT Paper](https://arxiv.org/abs/1901.08746)
- [Pinecone Documentation](https://docs.pinecone.io/)
- [Weaviate Documentation](https://weaviate.io/developers/weaviate)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🎯 Quick Start Checklist

- [ ] Clone repository
- [ ] Set up PostgreSQL database
- [ ] Start Redis server
- [ ] Configure backend environment variables
- [ ] Install Python dependencies
- [ ] Run database migrations
- [ ] Configure frontend environment variables
- [ ] Install Node.js dependencies
- [ ] Start backend server
- [ ] Start frontend development server
- [ ] Test basic functionality
- [ ] Configure AI service API keys (optional)
- [ ] Set up vector databases (optional)

Once you've completed these steps, you'll have a fully functional CuraLink v2.0 instance running locally! 🎉

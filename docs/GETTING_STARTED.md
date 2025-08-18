# Getting Started

This guide will help you set up the AI Workflow Builder for development and production deployment.

## Prerequisites

- **Node.js 18+**
- **Python 3.11+**
- **Docker & Docker Compose**
- **PostgreSQL** (or use Docker setup)
- **AWS CLI** (for deployment)

## Quick Start with Docker

The fastest way to get started is using Docker Compose:

```bash
# Clone the repository
git clone <repository-url>
cd ai-workflow-builder

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local

# Start all services
docker-compose up -d

# Create database tables and seed data
docker-compose exec backend python seed.py
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000
- PostgreSQL: localhost:5432

### Demo Account
- Email: `demo@aiworkflow.com`
- Password: `demo123456`

## Manual Development Setup

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your configuration

# Start PostgreSQL (if not using Docker)
# Make sure pgvector extension is installed

# Run database migrations
flask db upgrade

# Create demo data
python seed.py

# Start the API server
flask run --debug
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy and configure environment
cp .env.local.example .env.local
# Edit .env.local with your backend URL

# Start development server
npm run dev
```

### 3. Start Celery Worker

```bash
cd backend
celery -A app.celery worker --loglevel=info
```

## Environment Configuration

### Backend (.env)

```bash
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_workflow_builder
PGVECTOR_ENABLED=true

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Flask
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-change-in-production

# CORS
ALLOWED_ORIGINS=http://localhost:3000

# LLM Providers (optional)
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
MISTRAL_API_KEY=your-mistral-key

# Ollama (for local LLMs)
OLLAMA_BASE_URL=http://localhost:11434

# AWS (for production)
AWS_REGION=us-east-1
S3_BUCKET=your-s3-bucket
SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/account/queue
SECRETS_MANAGER_PREFIX=/aiwf/
```

### Frontend (.env.local)

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:5000
```

## Using Local LLMs with Ollama

1. **Install Ollama**: https://ollama.ai
2. **Pull a model**:
   ```bash
   ollama pull llama2
   ollama pull mistral
   ollama pull codellama
   ```
3. **Configure backend**: Set `OLLAMA_BASE_URL=http://localhost:11434` in `.env`
4. **Create Ollama connection** in the app UI or use the demo connection

## Creating Your First Workflow

1. **Login** with the demo account or create a new account
2. **Go to Dashboard** and click "Create Workflow"
3. **Add nodes** from the node palette:
   - Start with a **Trigger** node
   - Add an **LLM** node for AI processing
   - Connect them with edges
4. **Configure nodes** by clicking on them
5. **Save and publish** your workflow
6. **Run the workflow** from the dashboard

### Example: Simple Text Processing

1. **Trigger Node** (Manual)
2. **LLM Node** with prompt: "Summarize this text: {input_text}"
3. **Storage Node** to save the result

## Available Node Types

- **Trigger**: HTTP webhook, schedule/cron, manual
- **LLM**: OpenAI, Anthropic, Mistral, Ollama local models
- **Email**: IMAP/Gmail ingest, SMTP/Gmail send
- **HTTP**: GET/POST requests to external APIs
- **Text Parser**: Extract text from HTML, markdown, etc.
- **Storage**: Save/load files to/from S3
- **Branch**: Conditional logic (if/else)
- **Loop**: Iterate over arrays
- **Function**: Execute JavaScript expressions
- **Human Review**: Pause for manual approval
- **RAG**: Document search with vector embeddings

## Testing

### Backend Tests

```bash
cd backend
python -m pytest tests/ -v --cov=app
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Troubleshooting

### Common Issues

1. **Database connection errors**:
   - Make sure PostgreSQL is running
   - Check DATABASE_URL in .env
   - Ensure pgvector extension is installed

2. **Celery worker not starting**:
   - Make sure Redis is running
   - Check CELERY_BROKER_URL in .env

3. **Frontend not connecting to backend**:
   - Check NEXT_PUBLIC_API_BASE_URL in .env.local
   - Ensure backend is running on correct port

4. **LLM provider errors**:
   - Check API keys are correctly set
   - For Ollama, ensure it's running and models are pulled

### Logs

- **Backend logs**: Console output from `flask run`
- **Celery logs**: Console output from celery worker
- **Frontend logs**: Browser console and terminal
- **Database logs**: PostgreSQL logs (usually in `/var/log/postgresql/`)

## Next Steps

- [Architecture Overview](ARCHITECTURE.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Security Configuration](SECURITY.md)
- [API Documentation](API.md)
- [Contributing Guide](../CONTRIBUTING.md)
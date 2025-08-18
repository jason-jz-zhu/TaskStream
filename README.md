# AI Workflow Builder

A production-ready, open-source AI Workflow Builder that lets anyone create node-based AI workflows using local LLMs (via Ollama) or 3rd-party APIs (OpenAI, Anthropic, Mistral).

## Architecture

- **Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind CSS + React Flow
- **Backend**: Python Flask + SQLAlchemy + Alembic + PostgreSQL (Neon serverless)
- **Queue/Workers**: Celery with SQS broker
- **Storage**: S3 for files/artifacts; pgvector in Neon for embeddings
- **Secrets**: AWS Secrets Manager
- **Observability**: OpenTelemetry tracing + structured logs

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (or use provided Docker setup)
- AWS CLI configured (for deployment)

### Development Setup

1. **Clone and setup**:
```bash
git clone <repo-url>
cd ai-workflow-builder
```

2. **Backend setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
flask db upgrade
python seed.py  # Create demo data
```

3. **Frontend setup**:
```bash
cd ../frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your backend URL
npm run dev
```

4. **Start services**:
```bash
# Terminal 1: Backend API
cd backend && flask run --debug

# Terminal 2: Celery worker
cd backend && celery -A app.celery worker --loglevel=info

# Terminal 3: Frontend
cd frontend && npm run dev
```

### Using Ollama (Local LLMs)

1. Install Ollama: https://ollama.ai
2. Pull a model: `ollama pull llama2`
3. Configure backend `.env`: `OLLAMA_BASE_URL=http://localhost:11434`
4. Create workflows using local models

## Features

### General Purpose Node Types
- **Trigger**: HTTP webhook, schedule/cron
- **Email**: IMAP/Gmail ingest, SMTP/Gmail send
- **Text Parser**: regex, markdown/HTML to text
- **LLM**: OpenAI, Anthropic, Mistral, Ollama local
- **RAG**: document loader → chunker → embed → vector query
- **HTTP**: GET/POST requests
- **Function**: JavaScript expressions
- **Branch**: conditional logic (if/else)
- **Loop**: iterate over arrays
- **Human Review**: pause for manual approval
- **Storage**: S3 put/get operations

### Data Engineering Node Types
Specialized nodes for building ETL/ELT pipelines:
- **Extract**: Database, Data Lake, Stream, API, CDC connectors
- **Transform**: Cleanse, Join, Aggregate, Enrich, SQL/Python processors
- **Quality**: Profiler, Validator, Quality Gates, Anomaly Detection
- **Load**: Database, Warehouse, Lake Writers, Stream Publishers
- **Orchestration**: Router, Batch Controller, SLA Monitor, Cache Manager

See [Data Engineering Nodes Documentation](docs/DATA_ENGINEERING_NODES.md) for complete details.

### Templates
1. **Email Triage Assistant**: Auto-classify and respond to emails
2. **Blog Tuning Workflow**: Rewrite content using style guides

## Repository Structure

```
/ai-workflow-builder/
├── frontend/            # Next.js 14 + React Flow editor
├── backend/             # Flask API + Celery workers
├── infra/               # Terraform for AWS deployment
├── docs/                # Documentation
└── .github/workflows/   # CI/CD pipelines
```

## Deployment

### Frontend (Vercel)
```bash
cd frontend
vercel deploy --prod
```

### Backend (AWS ECS)
```bash
cd infra
terraform init
terraform plan
terraform apply
```

## License

MIT License - see [LICENSE](LICENSE) file.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Documentation

- [Getting Started](docs/GETTING_STARTED.md)
- [Architecture](docs/ARCHITECTURE.md) 
- [Security](docs/SECURITY.md)
- [Deployment](docs/DEPLOYMENT.md)
- [API Reference](docs/API.md)
- [Node Development](docs/NODE_DEVELOPMENT.md)
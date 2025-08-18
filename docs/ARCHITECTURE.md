# Architecture Overview

The AI Workflow Builder is designed as a modern, scalable, production-ready system for creating and executing AI workflows.

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   Workers       │
│   (Next.js)     │◄──►│   (Flask)       │◄──►│   (Celery)      │
│                 │    │                 │    │                 │
│ • React Flow    │    │ • REST API      │    │ • Workflow      │
│ • Tailwind CSS  │    │ • Authentication│    │   Execution     │
│ • TypeScript    │    │ • CRUD          │    │ • Node          │
│                 │    │                 │    │   Executors     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Vercel      │    │   AWS ECS       │    │   SQS Queue     │
│   (Hosting)     │    │  (Containers)   │    │  (Job Queue)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Components

### Frontend (Next.js 14)

**Location**: `/frontend`

The frontend is a React-based single-page application built with Next.js 14 using the App Router.

**Key Libraries**:
- **React Flow**: Visual workflow editor with drag-and-drop nodes
- **Tailwind CSS**: Utility-first CSS framework
- **React Hook Form + Zod**: Form handling and validation
- **TanStack Query**: Server state management
- **TypeScript**: Type safety

**Pages**:
- `/` - Landing page with authentication
- `/dashboard` - Workflow overview and templates
- `/workflows/[id]` - Workflow editor (React Flow canvas)
- `/workflows/[id]/runs` - Run history and logs
- `/settings` - User and organization settings

**State Management**:
- **Server State**: TanStack Query for API calls
- **Client State**: React hooks and context
- **Authentication**: JWT cookies with refresh tokens

### Backend (Flask + SQLAlchemy)

**Location**: `/backend`

The backend is a Flask application providing REST APIs and workflow orchestration.

**Architecture Patterns**:
- **App Factory**: Configurable Flask application creation
- **Blueprints**: Modular route organization
- **Repository Pattern**: Data access abstraction
- **Service Layer**: Business logic separation

**Key Components**:
```
app/
├── models/          # SQLAlchemy database models
├── routes/          # Flask blueprint routes
├── services/        # Business logic services
├── executors/       # Node execution engines
├── tasks/           # Celery tasks
└── utils/           # Utility functions
```

**Database Models**:
- **Users & Organizations**: Multi-tenant user management
- **Workflows**: Workflow definitions and versions
- **Runs & RunLogs**: Execution tracking
- **Connections**: External service configurations
- **Secrets**: Encrypted credential storage
- **Documents**: RAG document storage with pgvector

### Execution Engine (Celery)

**Location**: `/backend/app/tasks` and `/backend/app/executors`

The execution engine processes workflows asynchronously using Celery workers.

**Workflow Execution Flow**:
1. **Trigger** → Workflow run created
2. **Validation** → DAG validation and topological sort
3. **Execution** → Sequential node processing
4. **Monitoring** → Real-time progress tracking
5. **Completion** → Final status and cleanup

**Node Executors**:
```python
# Base executor pattern
class BaseExecutor(ABC):
    def execute(self, node_config, inputs, run_context) -> dict:
        # Implementation-specific logic
        return {'output': result}
```

**Available Executors**:
- **LLMExecutor**: OpenAI, Anthropic, Mistral, Ollama
- **HTTPExecutor**: REST API calls
- **EmailExecutor**: SMTP/IMAP operations
- **StorageExecutor**: S3 file operations
- **BranchExecutor**: Conditional logic
- **LoopExecutor**: Array iteration
- **FunctionExecutor**: JavaScript evaluation
- **HumanReviewExecutor**: Manual approval gates
- **RAGExecutor**: Vector search and document retrieval

## Data Flow

### Workflow Creation
```
User → Frontend → API → Database
  ↓
Node validation → DAG validation → Version creation
```

### Workflow Execution
```
Trigger → Run Creation → Celery Task → Node Execution
    ↓           ↓             ↓           ↓
Database ← Progress ← Worker ← Executor Chain
    ↓
Frontend ← SSE/WebSocket ← Real-time Updates
```

### Multi-tenancy
```
User ──belongs_to──► Organization
  ↓                      ↓
Workflows ────────────► Runs
  ↓                      ↓
Connections ────────► Secrets
  ↓
Documents (RAG)
```

## Security Architecture

### Authentication & Authorization
- **JWT Tokens**: httpOnly cookies with CSRF protection
- **RBAC**: Role-based access control (Owner, Editor, Runner, Viewer)
- **Organization Isolation**: All data scoped to organizations

### Secrets Management
- **AWS Secrets Manager**: Encrypted storage
- **Database Metadata**: Non-secret configuration only
- **Runtime Decryption**: Secrets loaded only during execution

### Network Security
- **CORS**: Configured for frontend domains
- **HTTPS**: TLS encryption in production
- **VPC**: Private networking for AWS resources
- **Security Groups**: Restrictive firewall rules

## Scalability

### Horizontal Scaling
- **Frontend**: CDN distribution via Vercel
- **Backend**: ECS Fargate auto-scaling
- **Workers**: Celery worker auto-scaling
- **Database**: Neon serverless PostgreSQL

### Performance Optimizations
- **Caching**: Redis for session and temporary data
- **Queuing**: SQS for reliable job processing
- **CDN**: Static asset distribution
- **Database Indexing**: Optimized queries

## Monitoring & Observability

### Tracing
- **OpenTelemetry**: Distributed tracing
- **Correlation IDs**: Request tracking
- **Structured Logging**: JSON log format

### Metrics
- **Application Metrics**: Custom business metrics
- **Infrastructure Metrics**: AWS CloudWatch
- **Performance Metrics**: Response times, throughput

### Health Checks
- **Liveness**: Basic service availability
- **Readiness**: Dependency health
- **Deep Health**: Component-level status

## Development Architecture

### Code Organization
```
ai-workflow-builder/
├── frontend/           # Next.js application
├── backend/            # Flask application
├── infra/              # Terraform infrastructure
├── docs/               # Documentation
├── .github/workflows/  # CI/CD pipelines
└── docker-compose.yml  # Local development
```

### Environment Management
- **Development**: Docker Compose
- **Testing**: GitHub Actions
- **Staging**: AWS ECS (optional)
- **Production**: AWS ECS + Vercel

### Database Migrations
- **Alembic**: SQLAlchemy migrations
- **Version Control**: Migration files in git
- **Rollback Support**: Down migrations

## Integration Points

### External Services
- **LLM Providers**: OpenAI, Anthropic, Mistral APIs
- **Local LLMs**: Ollama integration
- **Email**: SMTP/IMAP protocols
- **Storage**: AWS S3 compatible APIs
- **Observability**: OpenTelemetry collectors

### API Design
- **REST**: Standard HTTP methods and status codes
- **JSON**: Request/response format
- **Validation**: Pydantic schemas
- **Documentation**: OpenAPI 3.0 specifications
- **Versioning**: URL-based versioning strategy

## Deployment Architecture

### Production Stack
```
Internet → CloudFront → Vercel (Frontend)
Internet → ALB → ECS Fargate (Backend) → Neon (Database)
                 ↓
              SQS Queue → ECS Workers
                 ↓
              S3 Storage & Secrets Manager
```

### Infrastructure as Code
- **Terraform**: AWS resource provisioning
- **GitHub Actions**: CI/CD automation
- **Docker**: Container packaging
- **AWS**: Cloud infrastructure

This architecture provides a solid foundation for building, deploying, and scaling AI workflows while maintaining security, reliability, and developer productivity.
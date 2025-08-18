# Deployment Guide

This guide covers deploying the AI Workflow Builder to production on AWS and Vercel.

## Prerequisites

- AWS Account with appropriate permissions
- Vercel account
- Domain name (optional but recommended)
- Neon PostgreSQL database (recommended) or AWS RDS

## Quick Deployment

### 1. Prepare Environment Variables

Create the following secrets in your GitHub repository:

```bash
# AWS Credentials
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key

# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Application Secrets
JWT_SECRET_KEY=your-jwt-secret-key-min-32-chars
FLASK_SECRET_KEY=your-flask-secret-key-min-32-chars

# LLM Provider API Keys (optional)
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
MISTRAL_API_KEY=your-mistral-key

# Vercel Deployment
VERCEL_TOKEN=your-vercel-token
VERCEL_ORG_ID=your-org-id
VERCEL_PROJECT_ID=your-project-id

# URLs
API_BASE_URL=https://your-api-domain.com
ALLOWED_ORIGINS=https://your-frontend-domain.vercel.app
```

### 2. Deploy with GitHub Actions

1. **Fork/Clone** the repository
2. **Configure secrets** in GitHub repository settings
3. **Push to main branch** - deployment starts automatically
4. **Monitor deployment** in GitHub Actions tab

## Manual Deployment

### Backend Deployment (AWS ECS)

#### Step 1: Setup AWS Infrastructure

```bash
cd infra

# Initialize Terraform
terraform init

# Plan infrastructure
terraform plan \
  -var="backend_image_uri=your-ecr-uri" \
  -var="database_url=your-database-url" \
  -var="jwt_secret_key=your-jwt-secret" \
  -var="flask_secret_key=your-flask-secret"

# Apply infrastructure
terraform apply
```

#### Step 2: Build and Push Docker Image

```bash
# Configure AWS CLI
aws configure

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin your-account.dkr.ecr.us-east-1.amazonaws.com

# Build and push backend image
cd backend
docker build -t ai-workflow-builder-backend .
docker tag ai-workflow-builder-backend:latest your-account.dkr.ecr.us-east-1.amazonaws.com/ai-workflow-builder-production-backend:latest
docker push your-account.dkr.ecr.us-east-1.amazonaws.com/ai-workflow-builder-production-backend:latest
```

#### Step 3: Update ECS Service

```bash
# Update ECS service with new image
aws ecs update-service \
  --cluster ai-workflow-builder-production-cluster \
  --service ai-workflow-builder-production-backend \
  --force-new-deployment
```

### Frontend Deployment (Vercel)

#### Option 1: Vercel CLI

```bash
cd frontend

# Install Vercel CLI
npm install -g vercel

# Login to Vercel
vercel login

# Deploy
vercel --prod
```

#### Option 2: GitHub Integration

1. **Connect repository** to Vercel
2. **Configure environment variables**:
   ```
   NEXT_PUBLIC_API_BASE_URL=https://your-api-domain.com
   ```
3. **Deploy automatically** on git push

## Database Setup

### Using Neon (Recommended)

1. **Create Neon project**: https://neon.tech
2. **Enable pgvector extension**:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```
3. **Get connection string** and add to environment variables

### Using AWS RDS

1. **Create RDS PostgreSQL instance**
2. **Install pgvector extension**
3. **Configure security groups** for ECS access
4. **Update Terraform variables**

## Domain Configuration

### Custom Domain (Optional)

1. **Purchase domain** (Route 53, Cloudflare, etc.)
2. **Create ACM certificate**:
   ```bash
   aws acm request-certificate \
     --domain-name api.yourdomain.com \
     --validation-method DNS
   ```
3. **Update Terraform variables**:
   ```bash
   terraform apply \
     -var="domain_name=api.yourdomain.com" \
     -var="certificate_arn=arn:aws:acm:..."
   ```
4. **Configure DNS** to point to ALB

## Environment-Specific Configuration

### Production

```bash
# Backend
FLASK_ENV=production
FLASK_DEBUG=0
ALLOWED_ORIGINS=https://your-frontend-domain.vercel.app

# Security
JWT_COOKIE_SECURE=true
ENABLE_DELETION_PROTECTION=true

# Scaling
MIN_CAPACITY=2
MAX_CAPACITY=20
CPU=1024
MEMORY=2048
```

### Staging

```bash
# Backend
FLASK_ENV=staging
FLASK_DEBUG=0
ALLOWED_ORIGINS=https://staging-frontend.vercel.app

# Scaling
MIN_CAPACITY=1
MAX_CAPACITY=5
```

## Monitoring Setup

### AWS CloudWatch

1. **Log Groups** are created automatically by Terraform
2. **Custom Metrics** can be added to ECS tasks
3. **Alarms** for health checks and scaling

### Application Monitoring

```bash
# Backend environment variables
OTEL_EXPORTER_OTLP_ENDPOINT=https://your-observability-endpoint
OTEL_SERVICE_NAME=ai-workflow-builder
```

## Security Configuration

### AWS Security

1. **IAM Roles**: Least privilege access
2. **VPC**: Private subnets for ECS tasks
3. **Security Groups**: Restrictive rules
4. **Secrets Manager**: Encrypted secrets storage

### Application Security

```bash
# Enable security headers
SECURE_HEADERS=true

# CORS configuration
ALLOWED_ORIGINS=https://your-domain.com,https://your-staging.com

# JWT configuration
JWT_COOKIE_SECURE=true
JWT_COOKIE_HTTPONLY=true
JWT_COOKIE_SAMESITE=strict
```

## Backup and Recovery

### Database Backups

**Neon**: Automatic backups included
**RDS**: Configure automated backups

```bash
# RDS backup configuration
terraform apply -var="backup_retention_period=7"
```

### Application State

```bash
# S3 bucket versioning enabled by default
# Workflow exports can be used for backup
```

## Troubleshooting

### Common Deployment Issues

1. **ECS Task Failing to Start**:
   ```bash
   # Check ECS logs
   aws logs get-log-events \
     --log-group-name /ecs/ai-workflow-builder-production-backend \
     --log-stream-name ecs/backend/task-id
   ```

2. **Database Connection Issues**:
   ```bash
   # Verify security group rules
   aws ec2 describe-security-groups --group-ids sg-xxxxx
   
   # Test connection from ECS
   aws ecs execute-command \
     --cluster ai-workflow-builder-production-cluster \
     --task task-id \
     --container backend \
     --interactive \
     --command "/bin/bash"
   ```

3. **Load Balancer Health Checks Failing**:
   ```bash
   # Check target group health
   aws elbv2 describe-target-health \
     --target-group-arn arn:aws:elasticloadbalancing:...
   ```

### Performance Optimization

1. **ECS Auto Scaling**:
   ```bash
   # Configure auto scaling
   aws application-autoscaling register-scalable-target \
     --service-namespace ecs \
     --resource-id service/cluster/service \
     --scalable-dimension ecs:service:DesiredCount \
     --min-capacity 1 \
     --max-capacity 10
   ```

2. **Database Optimization**:
   - Monitor connection pool usage
   - Optimize queries with indexes
   - Use read replicas for heavy workloads

## Maintenance

### Updates and Rollbacks

```bash
# Rolling update
aws ecs update-service \
  --cluster cluster-name \
  --service service-name \
  --force-new-deployment

# Rollback to previous task definition
aws ecs update-service \
  --cluster cluster-name \
  --service service-name \
  --task-definition previous-task-definition
```

### Scaling

```bash
# Manual scaling
aws ecs update-service \
  --cluster cluster-name \
  --service service-name \
  --desired-count 5
```

### Cost Optimization

1. **Use Spot Instances** for non-production
2. **Right-size ECS tasks** based on metrics
3. **Schedule workers** to scale down during low usage
4. **Lifecycle policies** for S3 storage

## Support

For deployment issues:
1. Check [GitHub Issues](https://github.com/your-repo/issues)
2. Review [troubleshooting guide](TROUBLESHOOTING.md)
3. Contact support team
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "ai-workflow-builder"
}

variable "domain_name" {
  description = "Domain name for the application"
  type        = string
  default     = ""
}

variable "certificate_arn" {
  description = "ACM certificate ARN for HTTPS"
  type        = string
  default     = ""
}

variable "backend_image_uri" {
  description = "ECR URI for the backend Docker image"
  type        = string
}

variable "database_url" {
  description = "Neon PostgreSQL database URL"
  type        = string
  sensitive   = true
}

variable "openai_api_key" {
  description = "OpenAI API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "anthropic_api_key" {
  description = "Anthropic API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "mistral_api_key" {
  description = "Mistral API key"
  type        = string
  sensitive   = true
  default     = ""
}

variable "jwt_secret_key" {
  description = "JWT secret key"
  type        = string
  sensitive   = true
}

variable "flask_secret_key" {
  description = "Flask secret key"
  type        = string
  sensitive   = true
}

variable "allowed_origins" {
  description = "Allowed CORS origins"
  type        = string
  default     = "https://your-domain.com"
}

variable "min_capacity" {
  description = "Minimum ECS service capacity"
  type        = number
  default     = 1
}

variable "max_capacity" {
  description = "Maximum ECS service capacity"
  type        = number
  default     = 10
}

variable "cpu" {
  description = "CPU units for ECS tasks"
  type        = number
  default     = 512
}

variable "memory" {
  description = "Memory for ECS tasks"
  type        = number
  default     = 1024
}

variable "enable_deletion_protection" {
  description = "Enable deletion protection for resources"
  type        = bool
  default     = true
}
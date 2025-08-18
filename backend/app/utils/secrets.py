import boto3
import json
import os
import uuid
from botocore.exceptions import ClientError
from app import logger

def get_secrets_client():
    """Get AWS Secrets Manager client"""
    return boto3.client(
        'secretsmanager',
        region_name=os.getenv('AWS_REGION', 'us-east-1')
    )

def generate_secret_name(org_id, connection_id, key):
    """Generate secret name for AWS Secrets Manager"""
    prefix = os.getenv('SECRETS_MANAGER_PREFIX', '/aiwf/')
    return f"{prefix}org-{org_id}/conn-{connection_id}/{key}"

def store_secret(org_id, connection_id, key, value):
    """Store secret in AWS Secrets Manager"""
    try:
        secrets_client = get_secrets_client()
        secret_name = generate_secret_name(org_id, connection_id, key)
        
        # Try to update existing secret first
        try:
            secrets_client.update_secret(
                SecretId=secret_name,
                SecretString=value
            )
            logger.info("Secret updated successfully", secret_name=secret_name)
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'ResourceNotFoundException':
                # Create new secret
                secrets_client.create_secret(
                    Name=secret_name,
                    SecretString=value,
                    Description=f"Secret for organization {org_id}, connection {connection_id}, key {key}"
                )
                logger.info("Secret created successfully", secret_name=secret_name)
            else:
                raise
        
        return secret_name
        
    except Exception as e:
        logger.error("Failed to store secret", error=str(e), org_id=org_id, connection_id=connection_id, key=key)
        raise

def retrieve_secret(secret_ref):
    """Retrieve secret from AWS Secrets Manager"""
    try:
        secrets_client = get_secrets_client()
        
        response = secrets_client.get_secret_value(SecretId=secret_ref)
        return response['SecretString']
        
    except Exception as e:
        logger.error("Failed to retrieve secret", error=str(e), secret_ref=secret_ref)
        raise

def delete_secret(secret_ref):
    """Delete secret from AWS Secrets Manager"""
    try:
        secrets_client = get_secrets_client()
        
        # Schedule deletion (7 days by default)
        secrets_client.delete_secret(
            SecretId=secret_ref,
            ForceDeleteWithoutRecovery=False
        )
        
        logger.info("Secret scheduled for deletion", secret_ref=secret_ref)
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'ResourceNotFoundException':
            # Secret already deleted
            logger.warning("Secret not found for deletion", secret_ref=secret_ref)
            return True
        raise
        
    except Exception as e:
        logger.error("Failed to delete secret", error=str(e), secret_ref=secret_ref)
        raise

def list_secrets(org_id):
    """List all secrets for an organization"""
    try:
        secrets_client = get_secrets_client()
        prefix = os.getenv('SECRETS_MANAGER_PREFIX', '/aiwf/')
        org_prefix = f"{prefix}org-{org_id}/"
        
        paginator = secrets_client.get_paginator('list_secrets')
        secrets = []
        
        for page in paginator.paginate():
            for secret in page['SecretList']:
                if secret['Name'].startswith(org_prefix):
                    secrets.append({
                        'name': secret['Name'],
                        'description': secret.get('Description', ''),
                        'created_date': secret['CreatedDate'].isoformat(),
                        'last_accessed_date': secret.get('LastAccessedDate', {}).isoformat() if secret.get('LastAccessedDate') else None
                    })
        
        return secrets
        
    except Exception as e:
        logger.error("Failed to list secrets", error=str(e), org_id=org_id)
        raise

def test_secrets_access():
    """Test if Secrets Manager is accessible"""
    try:
        secrets_client = get_secrets_client()
        
        # Try to list secrets (will return empty if no secrets exist)
        secrets_client.list_secrets(MaxResults=1)
        return True
        
    except Exception as e:
        logger.error("Secrets Manager access test failed", error=str(e))
        return False
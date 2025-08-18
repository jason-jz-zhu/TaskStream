import boto3
import os
from botocore.exceptions import ClientError
from app import logger

def get_s3_client():
    """Get S3 client with AWS credentials from environment"""
    return boto3.client(
        's3',
        region_name=os.getenv('AWS_REGION', 'us-east-1')
    )

def get_presigned_upload_url(s3_key, content_type='application/octet-stream', expiration=3600):
    """Generate presigned URL for file upload"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        url = s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': bucket_name,
                'Key': s3_key,
                'ContentType': content_type
            },
            ExpiresIn=expiration
        )
        
        return url
        
    except Exception as e:
        logger.error("Failed to generate upload URL", error=str(e), s3_key=s3_key)
        raise

def get_presigned_download_url(s3_key, expiration=3600):
    """Generate presigned URL for file download"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        url = s3_client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': bucket_name,
                'Key': s3_key
            },
            ExpiresIn=expiration
        )
        
        return url
        
    except Exception as e:
        logger.error("Failed to generate download URL", error=str(e), s3_key=s3_key)
        raise

def upload_file_content(s3_key, content, content_type='application/octet-stream'):
    """Upload file content directly to S3"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        s3_client.put_object(
            Bucket=bucket_name,
            Key=s3_key,
            Body=content,
            ContentType=content_type
        )
        
        return True
        
    except Exception as e:
        logger.error("Failed to upload file content", error=str(e), s3_key=s3_key)
        raise

def download_file_content(s3_key):
    """Download file content from S3"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        response = s3_client.get_object(Bucket=bucket_name, Key=s3_key)
        return response['Body'].read()
        
    except Exception as e:
        logger.error("Failed to download file content", error=str(e), s3_key=s3_key)
        raise

def list_files(prefix='', limit=100):
    """List files in S3 bucket with given prefix"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        response = s3_client.list_objects_v2(
            Bucket=bucket_name,
            Prefix=prefix,
            MaxKeys=limit
        )
        
        files = []
        if 'Contents' in response:
            for obj in response['Contents']:
                files.append({
                    'key': obj['Key'],
                    'size': obj['Size'],
                    'last_modified': obj['LastModified'].isoformat(),
                    'etag': obj['ETag'].strip('"')
                })
        
        return files
        
    except Exception as e:
        logger.error("Failed to list files", error=str(e), prefix=prefix)
        raise

def delete_file(s3_key):
    """Delete file from S3"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        s3_client.delete_object(Bucket=bucket_name, Key=s3_key)
        return True
        
    except Exception as e:
        logger.error("Failed to delete file", error=str(e), s3_key=s3_key)
        raise

def file_exists(s3_key):
    """Check if file exists in S3"""
    try:
        s3_client = get_s3_client()
        bucket_name = os.getenv('S3_BUCKET')
        
        if not bucket_name:
            raise ValueError('S3_BUCKET environment variable not set')
        
        s3_client.head_object(Bucket=bucket_name, Key=s3_key)
        return True
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            return False
        raise
        
    except Exception as e:
        logger.error("Failed to check file existence", error=str(e), s3_key=s3_key)
        raise
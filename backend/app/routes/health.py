from flask import Blueprint, jsonify
from app import db, celery
import redis
import os

health_bp = Blueprint('health', __name__)

@health_bp.route('/', methods=['GET'])
def health_check():
    """Basic health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'ai-workflow-builder',
        'version': '1.0.0'
    })

@health_bp.route('/detailed', methods=['GET'])
def detailed_health_check():
    """Detailed health check including dependencies"""
    health_status = {
        'status': 'healthy',
        'service': 'ai-workflow-builder',
        'version': '1.0.0',
        'checks': {}
    }
    
    overall_healthy = True
    
    # Database check
    try:
        db.session.execute('SELECT 1')
        health_status['checks']['database'] = {'status': 'healthy'}
    except Exception as e:
        health_status['checks']['database'] = {
            'status': 'unhealthy',
            'error': str(e)
        }
        overall_healthy = False
    
    # Celery check
    try:
        # Check if Celery is configured
        if celery.conf.broker_url:
            # Try to inspect active workers
            inspect = celery.control.inspect()
            active_workers = inspect.active()
            
            if active_workers:
                health_status['checks']['celery'] = {
                    'status': 'healthy',
                    'workers': len(active_workers)
                }
            else:
                health_status['checks']['celery'] = {
                    'status': 'degraded',
                    'message': 'No active workers found'
                }
        else:
            health_status['checks']['celery'] = {
                'status': 'not_configured'
            }
    except Exception as e:
        health_status['checks']['celery'] = {
            'status': 'unhealthy',
            'error': str(e)
        }
        overall_healthy = False
    
    # Redis check (if using Redis as broker)
    try:
        redis_url = os.getenv('CELERY_BROKER_URL', '').lower()
        if redis_url.startswith('redis://'):
            r = redis.from_url(redis_url)
            r.ping()
            health_status['checks']['redis'] = {'status': 'healthy'}
    except Exception as e:
        health_status['checks']['redis'] = {
            'status': 'unhealthy',
            'error': str(e)
        }
        overall_healthy = False
    
    # S3 check (optional)
    try:
        s3_bucket = os.getenv('S3_BUCKET')
        if s3_bucket:
            import boto3
            s3 = boto3.client('s3')
            s3.head_bucket(Bucket=s3_bucket)
            health_status['checks']['s3'] = {'status': 'healthy'}
    except Exception as e:
        health_status['checks']['s3'] = {
            'status': 'unhealthy',
            'error': str(e)
        }
        # Don't mark overall as unhealthy for S3 issues
    
    if not overall_healthy:
        health_status['status'] = 'unhealthy'
    
    status_code = 200 if overall_healthy else 503
    return jsonify(health_status), status_code

@health_bp.route('/ready', methods=['GET'])
def readiness_check():
    """Readiness check for Kubernetes"""
    try:
        # Check if database is ready
        db.session.execute('SELECT 1')
        return jsonify({'status': 'ready'}), 200
    except Exception as e:
        return jsonify({
            'status': 'not_ready',
            'error': str(e)
        }), 503

@health_bp.route('/live', methods=['GET'])
def liveness_check():
    """Liveness check for Kubernetes"""
    return jsonify({'status': 'alive'}), 200
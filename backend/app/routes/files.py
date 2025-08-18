from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.exceptions import BadRequest, NotFound, Forbidden
from app import db, logger
from app.models import OrganizationMember
from app.utils.s3 import get_presigned_upload_url, get_presigned_download_url, list_files
import uuid

files_bp = Blueprint('files', __name__)

def get_user_organization(org_id, required_roles=None):
    """Helper to get user's organization membership with role check"""
    user_id = get_jwt_identity()
    
    membership = OrganizationMember.query.filter_by(
        user_id=user_id,
        organization_id=org_id,
        is_active=True
    ).first()
    
    if not membership:
        raise Forbidden('Access denied to this organization')
    
    if required_roles and membership.role not in required_roles:
        raise Forbidden(f'Insufficient permissions. Required: {", ".join(required_roles)}')
    
    return membership

@files_bp.route('/upload-url', methods=['POST'])
@jwt_required()
def get_upload_url():
    """Get presigned URL for file upload"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        org_id = data.get('organization_id')
        filename = data.get('filename')
        content_type = data.get('content_type', 'application/octet-stream')
        
        if not org_id or not filename:
            raise BadRequest('organization_id and filename are required')
        
        # Check user access
        membership = get_user_organization(org_id, required_roles=['owner', 'editor', 'runner'])
        
        # Generate unique S3 key
        file_extension = filename.split('.')[-1] if '.' in filename else ''
        s3_key = f"org-{org_id}/uploads/{uuid.uuid4()}"
        if file_extension:
            s3_key += f".{file_extension}"
        
        # Get presigned upload URL
        upload_url = get_presigned_upload_url(s3_key, content_type)
        
        return jsonify({
            'upload_url': upload_url,
            's3_key': s3_key,
            'filename': filename
        })
        
    except Exception as e:
        logger.error("Get upload URL failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@files_bp.route('/download-url', methods=['POST'])
@jwt_required()
def get_download_url():
    """Get presigned URL for file download"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        org_id = data.get('organization_id')
        s3_key = data.get('s3_key')
        
        if not org_id or not s3_key:
            raise BadRequest('organization_id and s3_key are required')
        
        # Check user access
        membership = get_user_organization(org_id)
        
        # Verify the file belongs to the organization
        if not s3_key.startswith(f"org-{org_id}/"):
            raise Forbidden('Access denied to this file')
        
        # Get presigned download URL
        download_url = get_presigned_download_url(s3_key)
        
        return jsonify({
            'download_url': download_url
        })
        
    except Exception as e:
        logger.error("Get download URL failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@files_bp.route('/', methods=['GET'])
@jwt_required()
def list_organization_files():
    """List files for an organization"""
    try:
        org_id = request.args.get('organization_id', type=int)
        prefix = request.args.get('prefix', '')
        limit = request.args.get('limit', 100, type=int)
        
        if not org_id:
            raise BadRequest('organization_id parameter is required')
        
        # Check user access
        membership = get_user_organization(org_id)
        
        # List files with organization prefix
        org_prefix = f"org-{org_id}/"
        if prefix:
            org_prefix += prefix
        
        files = list_files(org_prefix, limit)
        
        return jsonify({
            'files': files,
            'organization_id': org_id,
            'prefix': prefix
        })
        
    except Exception as e:
        logger.error("List files failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500
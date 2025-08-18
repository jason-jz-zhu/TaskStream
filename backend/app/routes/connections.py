from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.exceptions import BadRequest, NotFound, Forbidden
from app import db, logger
from app.models import Connection, Secret, OrganizationMember, AuditLog
from app.utils.secrets import store_secret, retrieve_secret, delete_secret

connections_bp = Blueprint('connections', __name__)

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

@connections_bp.route('/', methods=['GET'])
@jwt_required()
def list_connections():
    """List connections for an organization"""
    try:
        org_id = request.args.get('organization_id', type=int)
        if not org_id:
            raise BadRequest('organization_id parameter is required')
        
        # Check user access
        membership = get_user_organization(org_id)
        
        connections = Connection.query.filter_by(
            organization_id=org_id,
            is_active=True
        ).order_by(Connection.name).all()
        
        return jsonify({
            'connections': [conn.to_dict() for conn in connections]
        })
        
    except Exception as e:
        logger.error("List connections failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@connections_bp.route('/', methods=['POST'])
@jwt_required()
def create_connection():
    """Create a new connection"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        org_id = data.get('organization_id')
        conn_type = data.get('type')
        name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        metadata = data.get('metadata', {})
        secrets = data.get('secrets', {})
        
        if not all([org_id, conn_type, name]):
            raise BadRequest('organization_id, type, and name are required')
        
        # Check user access
        membership = get_user_organization(org_id, required_roles=['owner', 'editor'])
        
        # Check if connection name is unique within organization
        if Connection.query.filter_by(organization_id=org_id, name=name).first():
            raise BadRequest('Connection name must be unique within organization')
        
        # Create connection
        connection = Connection(
            organization_id=org_id,
            type=conn_type,
            name=name,
            description=description or None,
            metadata_json=metadata
        )
        db.session.add(connection)
        db.session.flush()  # Get the connection ID
        
        # Store secrets
        for secret_key, secret_value in secrets.items():
            if secret_value:  # Only store non-empty secrets
                secret_ref = store_secret(
                    org_id=org_id,
                    connection_id=connection.id,
                    key=secret_key,
                    value=secret_value
                )
                
                secret = Secret(
                    organization_id=org_id,
                    connection_id=connection.id,
                    key=secret_key,
                    secret_ref=secret_ref
                )
                db.session.add(secret)
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=org_id,
            actor_id=membership.user_id,
            action='create',
            target='connection',
            target_id=connection.id,
            details={'name': name, 'type': conn_type},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        logger.info("Connection created successfully", connection_id=connection.id, name=name)
        
        return jsonify({
            'message': 'Connection created successfully',
            'connection': connection.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error("Create connection failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@connections_bp.route('/<int:connection_id>', methods=['GET'])
@jwt_required()
def get_connection(connection_id):
    """Get a specific connection"""
    try:
        connection = Connection.query.get_or_404(connection_id)
        
        # Check user access
        membership = get_user_organization(connection.organization_id)
        
        return jsonify({
            'connection': connection.to_dict(include_secrets=True)
        })
        
    except Exception as e:
        logger.error("Get connection failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@connections_bp.route('/<int:connection_id>', methods=['PUT'])
@jwt_required()
def update_connection(connection_id):
    """Update a connection"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        connection = Connection.query.get_or_404(connection_id)
        
        # Check user access
        membership = get_user_organization(connection.organization_id, required_roles=['owner', 'editor'])
        
        # Update fields
        if 'name' in data:
            name = data['name'].strip()
            if not name:
                raise BadRequest('Name cannot be empty')
            
            # Check uniqueness
            existing = Connection.query.filter_by(
                organization_id=connection.organization_id,
                name=name
            ).filter(Connection.id != connection_id).first()
            
            if existing:
                raise BadRequest('Connection name must be unique within organization')
            
            connection.name = name
        
        if 'description' in data:
            connection.description = data['description'].strip() or None
        
        if 'metadata' in data:
            connection.metadata_json = data['metadata']
        
        # Update secrets if provided
        if 'secrets' in data:
            secrets_data = data['secrets']
            for secret_key, secret_value in secrets_data.items():
                existing_secret = Secret.query.filter_by(
                    connection_id=connection_id,
                    key=secret_key
                ).first()
                
                if secret_value:  # Update or create secret
                    secret_ref = store_secret(
                        org_id=connection.organization_id,
                        connection_id=connection_id,
                        key=secret_key,
                        value=secret_value
                    )
                    
                    if existing_secret:
                        # Delete old secret and update reference
                        delete_secret(existing_secret.secret_ref)
                        existing_secret.secret_ref = secret_ref
                    else:
                        # Create new secret
                        secret = Secret(
                            organization_id=connection.organization_id,
                            connection_id=connection_id,
                            key=secret_key,
                            secret_ref=secret_ref
                        )
                        db.session.add(secret)
                
                elif existing_secret:  # Delete secret if value is empty
                    delete_secret(existing_secret.secret_ref)
                    db.session.delete(existing_secret)
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=connection.organization_id,
            actor_id=membership.user_id,
            action='update',
            target='connection',
            target_id=connection_id,
            details={'changes': list(data.keys())},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        logger.info("Connection updated successfully", connection_id=connection_id)
        
        return jsonify({
            'message': 'Connection updated successfully',
            'connection': connection.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error("Update connection failed", error=str(e))
        if isinstance(e, (BadRequest, NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@connections_bp.route('/<int:connection_id>', methods=['DELETE'])
@jwt_required()
def delete_connection(connection_id):
    """Delete a connection"""
    try:
        connection = Connection.query.get_or_404(connection_id)
        
        # Check user access
        membership = get_user_organization(connection.organization_id, required_roles=['owner', 'editor'])
        
        # Delete all associated secrets
        for secret in connection.secrets:
            delete_secret(secret.secret_ref)
        
        # Log the action before deletion
        audit_log = AuditLog.log_action(
            organization_id=connection.organization_id,
            actor_id=membership.user_id,
            action='delete',
            target='connection',
            target_id=connection_id,
            details={'name': connection.name, 'type': connection.type},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.delete(connection)
        db.session.commit()
        
        logger.info("Connection deleted successfully", connection_id=connection_id)
        
        return jsonify({'message': 'Connection deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        logger.error("Delete connection failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@connections_bp.route('/<int:connection_id>/test', methods=['POST'])
@jwt_required()
def test_connection(connection_id):
    """Test a connection"""
    try:
        connection = Connection.query.get_or_404(connection_id)
        
        # Check user access
        membership = get_user_organization(connection.organization_id)
        
        # Test the connection based on its type
        from app.services.connection_tester import test_connection_service
        result = test_connection_service(connection)
        
        return jsonify({
            'success': result['success'],
            'message': result['message'],
            'details': result.get('details', {})
        })
        
    except Exception as e:
        logger.error("Test connection failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500
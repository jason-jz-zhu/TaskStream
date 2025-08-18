from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from werkzeug.exceptions import BadRequest, NotFound, Forbidden
from app import db, logger
from app.models import Workflow, WorkflowVersion, Organization, OrganizationMember, AuditLog
from app.utils.validators import validate_workflow_name, validate_slug, validate_json_schema
from datetime import datetime
import uuid

workflows_bp = Blueprint('workflows', __name__)

def get_user_organization(org_id, required_roles=None):
    """Helper to get user's organization membership with role check"""
    user_id = get_jwt_identity()
    
    membership = OrganizationMember.query.filter_by(
        user_id=user_id,
        organization_id=org_id,
        is_active=True
    ).join(Organization).filter(Organization.is_active == True).first()
    
    if not membership:
        raise Forbidden('Access denied to this organization')
    
    if required_roles and membership.role not in required_roles:
        raise Forbidden(f'Insufficient permissions. Required: {", ".join(required_roles)}')
    
    return membership

@workflows_bp.route('/', methods=['GET'])
@jwt_required()
def list_workflows():
    """List workflows for an organization"""
    try:
        org_id = request.args.get('organization_id', type=int)
        if not org_id:
            raise BadRequest('organization_id parameter is required')
        
        # Check user access
        membership = get_user_organization(org_id)
        
        # Get workflows
        workflows = Workflow.query.filter_by(
            organization_id=org_id
        ).order_by(Workflow.updated_at.desc()).all()
        
        return jsonify({
            'workflows': [workflow.to_dict() for workflow in workflows]
        })
        
    except Exception as e:
        logger.error("List workflows failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/', methods=['POST'])
@jwt_required()
def create_workflow():
    """Create a new workflow"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        # Validate required fields
        org_id = data.get('organization_id')
        name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        state = data.get('state', {})
        
        if not org_id or not name:
            raise BadRequest('organization_id and name are required')
        
        if not validate_workflow_name(name):
            raise BadRequest('Invalid workflow name')
        
        # Check user access
        membership = get_user_organization(org_id, required_roles=['owner', 'editor'])
        
        # Generate slug from name
        base_slug = name.lower().replace(' ', '-').replace('_', '-')
        base_slug = ''.join(c for c in base_slug if c.isalnum() or c == '-')
        
        # Ensure unique slug within organization
        slug = base_slug
        counter = 1
        while Workflow.query.filter_by(organization_id=org_id, slug=slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        # Validate workflow state if provided
        if state:
            is_valid, error_msg = validate_json_schema(state, ['nodes', 'edges'])
            if not is_valid:
                raise BadRequest(f'Invalid workflow state: {error_msg}')
        
        # Create workflow
        workflow = Workflow(
            organization_id=org_id,
            name=name,
            slug=slug,
            description=description or None,
            state_json=state,
            created_by=membership.user_id
        )
        
        # Validate DAG if nodes/edges are provided
        if state.get('nodes') or state.get('edges'):
            is_valid, error_msg = workflow.validate_dag()
            if not is_valid:
                raise BadRequest(f'Invalid workflow graph: {error_msg}')
        
        db.session.add(workflow)
        db.session.flush()  # Get the workflow ID
        
        # Create initial version
        version = WorkflowVersion(
            workflow_id=workflow.id,
            version=1,
            state_json=state,
            changelog='Initial version'
        )
        db.session.add(version)
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=org_id,
            actor_id=membership.user_id,
            action='create',
            target='workflow',
            target_id=workflow.id,
            details={'name': name, 'slug': slug},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        logger.info("Workflow created successfully", workflow_id=workflow.id, name=name)
        
        return jsonify({
            'message': 'Workflow created successfully',
            'workflow': workflow.to_dict(include_state=True)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error("Create workflow failed", error=str(e))
        if isinstance(e, (BadRequest, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/<int:workflow_id>', methods=['GET'])
@jwt_required()
def get_workflow(workflow_id):
    """Get a specific workflow"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id)
        
        return jsonify({
            'workflow': workflow.to_dict(include_state=True)
        })
        
    except Exception as e:
        logger.error("Get workflow failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/<int:workflow_id>', methods=['PUT'])
@jwt_required()
def update_workflow(workflow_id):
    """Update a workflow"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id, required_roles=['owner', 'editor'])
        
        # Update fields
        if 'name' in data:
            name = data['name'].strip()
            if not validate_workflow_name(name):
                raise BadRequest('Invalid workflow name')
            workflow.name = name
        
        if 'description' in data:
            workflow.description = data['description'].strip() or None
        
        if 'published' in data:
            workflow.published = bool(data['published'])
        
        if 'state' in data:
            state = data['state']
            is_valid, error_msg = validate_json_schema(state, ['nodes', 'edges'])
            if not is_valid:
                raise BadRequest(f'Invalid workflow state: {error_msg}')
            
            # Set the new state and validate DAG
            old_state = workflow.state_json
            workflow.state_json = state
            
            if state.get('nodes') or state.get('edges'):
                is_valid, error_msg = workflow.validate_dag()
                if not is_valid:
                    raise BadRequest(f'Invalid workflow graph: {error_msg}')
            
            # Increment version and create version record
            workflow.version += 1
            version = WorkflowVersion(
                workflow_id=workflow.id,
                version=workflow.version,
                state_json=state,
                changelog=data.get('changelog', f'Updated to version {workflow.version}')
            )
            db.session.add(version)
        
        workflow.updated_at = datetime.utcnow()
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=workflow.organization_id,
            actor_id=membership.user_id,
            action='update',
            target='workflow',
            target_id=workflow.id,
            details={'version': workflow.version, 'changes': list(data.keys())},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        logger.info("Workflow updated successfully", workflow_id=workflow.id)
        
        return jsonify({
            'message': 'Workflow updated successfully',
            'workflow': workflow.to_dict(include_state=True)
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error("Update workflow failed", error=str(e))
        if isinstance(e, (BadRequest, NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/<int:workflow_id>', methods=['DELETE'])
@jwt_required()
def delete_workflow(workflow_id):
    """Delete a workflow"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id, required_roles=['owner', 'editor'])
        
        # Log the action before deletion
        audit_log = AuditLog.log_action(
            organization_id=workflow.organization_id,
            actor_id=membership.user_id,
            action='delete',
            target='workflow',
            target_id=workflow.id,
            details={'name': workflow.name, 'slug': workflow.slug},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.delete(workflow)
        db.session.commit()
        
        logger.info("Workflow deleted successfully", workflow_id=workflow_id)
        
        return jsonify({'message': 'Workflow deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        logger.error("Delete workflow failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/<int:workflow_id>/versions', methods=['GET'])
@jwt_required()
def get_workflow_versions(workflow_id):
    """Get workflow versions"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id)
        
        versions = WorkflowVersion.query.filter_by(
            workflow_id=workflow_id
        ).order_by(WorkflowVersion.version.desc()).all()
        
        return jsonify({
            'versions': [version.to_dict() for version in versions]
        })
        
    except Exception as e:
        logger.error("Get workflow versions failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/<int:workflow_id>/versions/<int:version_number>', methods=['GET'])
@jwt_required()
def get_workflow_version(workflow_id, version_number):
    """Get a specific workflow version"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id)
        
        version = WorkflowVersion.query.filter_by(
            workflow_id=workflow_id,
            version=version_number
        ).first_or_404()
        
        return jsonify({
            'version': version.to_dict(include_state=True)
        })
        
    except Exception as e:
        logger.error("Get workflow version failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@workflows_bp.route('/<int:workflow_id>/export', methods=['GET'])
@jwt_required()
def export_workflow(workflow_id):
    """Export workflow as JSON"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id)
        
        export_data = {
            'workflow': {
                'name': workflow.name,
                'description': workflow.description,
                'version': workflow.version,
                'state': workflow.state_json,
                'exported_at': datetime.utcnow().isoformat()
            }
        }
        
        return jsonify(export_data)
        
    except Exception as e:
        logger.error("Export workflow failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500
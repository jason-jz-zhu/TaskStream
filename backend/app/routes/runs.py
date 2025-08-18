from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.exceptions import BadRequest, NotFound, Forbidden
from app import db, logger
from app.models import Run, RunLog, Workflow, OrganizationMember, AuditLog
from app.tasks.executor import execute_workflow_task
import json
import uuid

runs_bp = Blueprint('runs', __name__)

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

@runs_bp.route('/', methods=['GET'])
@jwt_required()
def list_runs():
    """List runs for a workflow or organization"""
    try:
        workflow_id = request.args.get('workflow_id', type=int)
        org_id = request.args.get('organization_id', type=int)
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        status = request.args.get('status')
        
        if not workflow_id and not org_id:
            raise BadRequest('Either workflow_id or organization_id is required')
        
        query = Run.query
        
        if workflow_id:
            workflow = Workflow.query.get_or_404(workflow_id)
            membership = get_user_organization(workflow.organization_id)
            query = query.filter_by(workflow_id=workflow_id)
        elif org_id:
            membership = get_user_organization(org_id)
            query = query.join(Workflow).filter(Workflow.organization_id == org_id)
        
        if status:
            query = query.filter(Run.status == status)
        
        runs = query.order_by(Run.started_at.desc()).offset(offset).limit(limit).all()
        
        return jsonify({
            'runs': [run.to_dict() for run in runs],
            'total': query.count(),
            'limit': limit,
            'offset': offset
        })
        
    except Exception as e:
        logger.error("List runs failed", error=str(e))
        if isinstance(e, (BadRequest, NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@runs_bp.route('/', methods=['POST'])
@jwt_required()
def create_run():
    """Create and start a new workflow run"""
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        workflow_id = data.get('workflow_id')
        trigger_payload = data.get('trigger_payload', {})
        
        if not workflow_id:
            raise BadRequest('workflow_id is required')
        
        workflow = Workflow.query.get_or_404(workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id, required_roles=['owner', 'editor', 'runner'])
        
        # Check if workflow is published (unless user is owner/editor)
        if not workflow.published and membership.role not in ['owner', 'editor']:
            raise Forbidden('Workflow must be published to run')
        
        # Create run record
        run = Run(
            workflow_id=workflow_id,
            version=workflow.version,
            triggered_by='manual',
            trigger_payload_json=trigger_payload
        )
        db.session.add(run)
        db.session.flush()  # Get the run ID
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=workflow.organization_id,
            actor_id=membership.user_id,
            action='execute',
            target='workflow',
            target_id=workflow_id,
            details={'run_id': run.id, 'version': workflow.version},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        # Execute workflow asynchronously
        execute_workflow_task.delay(run.id)
        
        logger.info("Workflow run started", run_id=run.id, workflow_id=workflow_id)
        
        return jsonify({
            'message': 'Workflow run started',
            'run': run.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error("Create run failed", error=str(e))
        if isinstance(e, (BadRequest, NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@runs_bp.route('/<run_id>', methods=['GET'])
@jwt_required()
def get_run(run_id):
    """Get a specific run with logs"""
    try:
        run = Run.query.get_or_404(run_id)
        workflow = Workflow.query.get(run.workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id)
        
        return jsonify({
            'run': run.to_dict(include_logs=True)
        })
        
    except Exception as e:
        logger.error("Get run failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@runs_bp.route('/<run_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_run(run_id):
    """Cancel a running workflow"""
    try:
        run = Run.query.get_or_404(run_id)
        workflow = Workflow.query.get(run.workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id, required_roles=['owner', 'editor', 'runner'])
        
        if run.is_terminal_status():
            raise BadRequest('Cannot cancel a completed run')
        
        # Update run status
        run.status = 'cancelled'
        run.finished_at = db.func.now()
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=workflow.organization_id,
            actor_id=membership.user_id,
            action='cancel',
            target='run',
            target_id=run_id,
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        logger.info("Workflow run cancelled", run_id=run_id)
        
        return jsonify({
            'message': 'Run cancelled successfully',
            'run': run.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error("Cancel run failed", error=str(e))
        if isinstance(e, (BadRequest, NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@runs_bp.route('/<run_id>/logs/stream', methods=['GET'])
@jwt_required()
def stream_run_logs(run_id):
    """Stream run logs via Server-Sent Events"""
    try:
        run = Run.query.get_or_404(run_id)
        workflow = Workflow.query.get(run.workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id)
        
        def generate_logs():
            """Generator function for streaming logs"""
            last_log_id = None
            
            while True:
                # Get new logs since last check
                query = RunLog.query.filter_by(run_id=run_id)
                if last_log_id:
                    query = query.filter(RunLog.id > last_log_id)
                
                new_logs = query.order_by(RunLog.started_at).all()
                
                for log in new_logs:
                    yield f"data: {json.dumps(log.to_dict())}\n\n"
                    last_log_id = log.id
                
                # Check if run is finished
                current_run = Run.query.get(run_id)
                if current_run.is_terminal_status():
                    yield f"data: {json.dumps({'type': 'run_finished', 'status': current_run.status})}\n\n"
                    break
                
                # Wait before checking for new logs
                import time
                time.sleep(1)
        
        return Response(
            generate_logs(),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive'
            }
        )
        
    except Exception as e:
        logger.error("Stream run logs failed", error=str(e))
        if isinstance(e, (NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@runs_bp.route('/<run_id>/retry', methods=['POST'])
@jwt_required()
def retry_run(run_id):
    """Retry a failed run"""
    try:
        run = Run.query.get_or_404(run_id)
        workflow = Workflow.query.get(run.workflow_id)
        
        # Check user access
        membership = get_user_organization(workflow.organization_id, required_roles=['owner', 'editor', 'runner'])
        
        if run.status != 'failed':
            raise BadRequest('Can only retry failed runs')
        
        # Create new run with same parameters
        new_run = Run(
            workflow_id=run.workflow_id,
            version=run.version,
            triggered_by='retry',
            trigger_payload_json=run.trigger_payload_json
        )
        db.session.add(new_run)
        db.session.flush()
        
        # Log the action
        audit_log = AuditLog.log_action(
            organization_id=workflow.organization_id,
            actor_id=membership.user_id,
            action='retry',
            target='run',
            target_id=run_id,
            details={'new_run_id': new_run.id},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        # Execute workflow asynchronously
        execute_workflow_task.delay(new_run.id)
        
        logger.info("Workflow run retried", original_run_id=run_id, new_run_id=new_run.id)
        
        return jsonify({
            'message': 'Run retried successfully',
            'run': new_run.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error("Retry run failed", error=str(e))
        if isinstance(e, (BadRequest, NotFound, Forbidden)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500
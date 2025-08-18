from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token, get_jwt_identity, jwt_required,
    set_access_cookies, unset_jwt_cookies
)
from werkzeug.exceptions import BadRequest, Unauthorized, Conflict
from app import db, logger
from app.models import User, Organization, OrganizationMember, AuditLog
from app.utils.validators import validate_email, validate_password
from datetime import datetime
import uuid

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        # Validate required fields
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        name = data.get('name', '').strip()
        organization_name = data.get('organization_name', '').strip()
        
        if not all([email, password, name, organization_name]):
            raise BadRequest('Email, password, name, and organization_name are required')
        
        # Validate email and password
        if not validate_email(email):
            raise BadRequest('Invalid email format')
        
        if not validate_password(password):
            raise BadRequest('Password must be at least 8 characters long')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            raise Conflict('User with this email already exists')
        
        # Create organization
        org_slug = organization_name.lower().replace(' ', '-').replace('_', '-')
        # Ensure unique slug
        base_slug = org_slug
        counter = 1
        while Organization.query.filter_by(slug=org_slug).first():
            org_slug = f"{base_slug}-{counter}"
            counter += 1
        
        organization = Organization(
            name=organization_name,
            slug=org_slug
        )
        db.session.add(organization)
        db.session.flush()  # Get the org ID
        
        # Create user
        user = User(
            email=email,
            name=name
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # Get the user ID
        
        # Add user as organization owner
        membership = OrganizationMember(
            user_id=user.id,
            organization_id=organization.id,
            role='owner'
        )
        db.session.add(membership)
        
        # Log the registration
        audit_log = AuditLog.log_action(
            organization_id=organization.id,
            actor_id=user.id,
            action='register',
            target='user',
            target_id=user.id,
            details={'email': email, 'name': name},
            ip_address=request.environ.get('REMOTE_ADDR'),
            user_agent=request.environ.get('HTTP_USER_AGENT')
        )
        db.session.add(audit_log)
        
        db.session.commit()
        
        logger.info("User registered successfully", email=email, organization=organization_name)
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict(),
            'organization': organization.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error("Registration failed", error=str(e))
        if isinstance(e, (BadRequest, Unauthorized, Conflict)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data:
            raise BadRequest('Request body must be JSON')
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            raise BadRequest('Email and password are required')
        
        # Find user
        user = User.query.filter_by(email=email, is_active=True).first()
        if not user or not user.check_password(password):
            raise Unauthorized('Invalid email or password')
        
        # Update last login
        user.last_login_at = datetime.utcnow()
        
        # Get user's organizations
        memberships = OrganizationMember.query.filter_by(
            user_id=user.id, is_active=True
        ).join(Organization).filter(Organization.is_active == True).all()
        
        organizations = [
            {
                'id': membership.organization.id,
                'name': membership.organization.name,
                'slug': membership.organization.slug,
                'role': membership.role
            }
            for membership in memberships
        ]
        
        # Log the login
        if organizations:
            audit_log = AuditLog.log_action(
                organization_id=organizations[0]['id'],  # Use first org for audit
                actor_id=user.id,
                action='login',
                target='user',
                target_id=user.id,
                ip_address=request.environ.get('REMOTE_ADDR'),
                user_agent=request.environ.get('HTTP_USER_AGENT')
            )
            db.session.add(audit_log)
        
        db.session.commit()
        
        # Create JWT token
        access_token = create_access_token(
            identity=user.id,
            additional_claims={
                'email': user.email,
                'name': user.name,
                'organizations': organizations
            }
        )
        
        response = jsonify({
            'message': 'Login successful',
            'user': user.to_dict(),
            'organizations': organizations
        })
        set_access_cookies(response, access_token)
        
        logger.info("User logged in successfully", email=email)
        
        return response
        
    except Exception as e:
        db.session.rollback()
        logger.error("Login failed", error=str(e))
        if isinstance(e, (BadRequest, Unauthorized)):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        response = jsonify({'message': 'Logout successful'})
        unset_jwt_cookies(response)
        
        logger.info("User logged out successfully", user_id=user_id)
        
        return response
        
    except Exception as e:
        logger.error("Logout failed", error=str(e))
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_active:
            raise Unauthorized('User not found or inactive')
        
        # Get user's organizations
        memberships = OrganizationMember.query.filter_by(
            user_id=user.id, is_active=True
        ).join(Organization).filter(Organization.is_active == True).all()
        
        organizations = [
            {
                'id': membership.organization.id,
                'name': membership.organization.name,
                'slug': membership.organization.slug,
                'role': membership.role,
                'joined_at': membership.joined_at.isoformat()
            }
            for membership in memberships
        ]
        
        return jsonify({
            'user': user.to_dict(),
            'organizations': organizations
        })
        
    except Exception as e:
        logger.error("Get current user failed", error=str(e))
        if isinstance(e, Unauthorized):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_active:
            raise Unauthorized('User not found or inactive')
        
        # Get user's organizations
        memberships = OrganizationMember.query.filter_by(
            user_id=user.id, is_active=True
        ).join(Organization).filter(Organization.is_active == True).all()
        
        organizations = [
            {
                'id': membership.organization.id,
                'name': membership.organization.name,
                'slug': membership.organization.slug,
                'role': membership.role
            }
            for membership in memberships
        ]
        
        # Create new access token
        access_token = create_access_token(
            identity=user.id,
            additional_claims={
                'email': user.email,
                'name': user.name,
                'organizations': organizations
            }
        )
        
        response = jsonify({'message': 'Token refreshed successfully'})
        set_access_cookies(response, access_token)
        
        return response
        
    except Exception as e:
        logger.error("Token refresh failed", error=str(e))
        if isinstance(e, Unauthorized):
            return jsonify({'error': str(e)}), e.code
        return jsonify({'error': 'Internal server error'}), 500
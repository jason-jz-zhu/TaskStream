from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login_at = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    organization_memberships = db.relationship('OrganizationMember', back_populates='user', cascade='all, delete-orphan')
    created_workflows = db.relationship('Workflow', foreign_keys='Workflow.created_by', back_populates='creator')
    audit_logs = db.relationship('AuditLog', foreign_keys='AuditLog.actor_id', back_populates='actor')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'created_at': self.created_at.isoformat(),
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None,
            'is_active': self.is_active
        }
    
    def __repr__(self):
        return f'<User {self.email}>'

class Organization(db.Model):
    __tablename__ = 'organizations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    members = db.relationship('OrganizationMember', back_populates='organization', cascade='all, delete-orphan')
    workflows = db.relationship('Workflow', back_populates='organization', cascade='all, delete-orphan')
    connections = db.relationship('Connection', back_populates='organization', cascade='all, delete-orphan')
    secrets = db.relationship('Secret', back_populates='organization', cascade='all, delete-orphan')
    documents = db.relationship('Document', back_populates='organization', cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', back_populates='organization', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }
    
    def __repr__(self):
        return f'<Organization {self.name}>'

class OrganizationMember(db.Model):
    __tablename__ = 'organization_members'
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), primary_key=True)
    role = db.Column(db.Enum('owner', 'editor', 'runner', 'viewer', name='member_role'), nullable=False, default='viewer')
    joined_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    user = db.relationship('User', back_populates='organization_memberships')
    organization = db.relationship('Organization', back_populates='members')
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'organization_id': self.organization_id,
            'role': self.role,
            'joined_at': self.joined_at.isoformat(),
            'is_active': self.is_active
        }
    
    def __repr__(self):
        return f'<OrganizationMember {self.user_id}:{self.organization_id}:{self.role}>'
from datetime import datetime
from app import db

class Connection(db.Model):
    __tablename__ = 'connections'
    
    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False)  # 'openai', 'anthropic', 'gmail', 'smtp', etc.
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    metadata_json = db.Column(db.JSON)  # Non-secret configuration (endpoints, usernames, etc.)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    organization = db.relationship('Organization', back_populates='connections')
    secrets = db.relationship('Secret', back_populates='connection', cascade='all, delete-orphan')
    
    # Unique constraint on org + name
    __table_args__ = (db.UniqueConstraint('organization_id', 'name', name='uq_connection_org_name'),)
    
    def to_dict(self, include_secrets=False):
        result = {
            'id': self.id,
            'organization_id': self.organization_id,
            'type': self.type,
            'name': self.name,
            'description': self.description,
            'metadata': self.metadata_json,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'is_active': self.is_active
        }
        if include_secrets:
            result['secrets'] = [secret.to_dict() for secret in self.secrets]
        return result
    
    def __repr__(self):
        return f'<Connection {self.name}:{self.type}>'

class Secret(db.Model):
    __tablename__ = 'secrets'
    
    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)
    connection_id = db.Column(db.Integer, db.ForeignKey('connections.id'), nullable=False, index=True)
    key = db.Column(db.String(255), nullable=False)  # Secret key name (e.g., 'api_key', 'oauth_token')
    secret_ref = db.Column(db.String(500), nullable=False)  # Reference to AWS Secrets Manager
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = db.relationship('Organization', back_populates='secrets')
    connection = db.relationship('Connection', back_populates='secrets')
    
    # Unique constraint on connection + key
    __table_args__ = (db.UniqueConstraint('connection_id', 'key', name='uq_secret_connection_key'),)
    
    def to_dict(self, include_value=False):
        result = {
            'id': self.id,
            'organization_id': self.organization_id,
            'connection_id': self.connection_id,
            'key': self.key,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        # Never include actual secret value by default
        if include_value:
            result['secret_ref'] = self.secret_ref
        else:
            result['masked_value'] = '*' * 8
        return result
    
    def __repr__(self):
        return f'<Secret {self.connection_id}:{self.key}>'
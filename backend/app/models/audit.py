from datetime import datetime
from app import db

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)
    actor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    action = db.Column(db.String(100), nullable=False)  # 'create', 'update', 'delete', 'execute', etc.
    target = db.Column(db.String(100), nullable=False)  # 'workflow', 'run', 'connection', etc.
    target_id = db.Column(db.String(255))  # ID of the target object
    details_json = db.Column(db.JSON)  # Additional details about the action
    ip_address = db.Column(db.String(45))  # IPv4 or IPv6
    user_agent = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    organization = db.relationship('Organization', back_populates='audit_logs')
    actor = db.relationship('User', foreign_keys=[actor_id], back_populates='audit_logs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'organization_id': self.organization_id,
            'actor_id': self.actor_id,
            'action': self.action,
            'target': self.target,
            'target_id': self.target_id,
            'details': self.details_json,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def log_action(cls, organization_id, actor_id, action, target, target_id=None, 
                   details=None, ip_address=None, user_agent=None):
        """Convenience method to create audit log entries"""
        audit_log = cls(
            organization_id=organization_id,
            actor_id=actor_id,
            action=action,
            target=target,
            target_id=str(target_id) if target_id else None,
            details_json=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(audit_log)
        return audit_log
    
    def __repr__(self):
        return f'<AuditLog {self.actor_id}:{self.action}:{self.target}>'
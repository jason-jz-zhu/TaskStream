from datetime import datetime
from app import db
import uuid

class Run(db.Model):
    __tablename__ = 'runs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workflow_id = db.Column(db.Integer, db.ForeignKey('workflows.id'), nullable=False, index=True)
    version = db.Column(db.Integer, nullable=False)
    status = db.Column(db.Enum('pending', 'running', 'completed', 'failed', 'cancelled', name='run_status'), 
                      default='pending', nullable=False, index=True)
    started_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    finished_at = db.Column(db.DateTime)
    triggered_by = db.Column(db.String(50), nullable=False)  # 'webhook', 'schedule', 'manual', 'api'
    trigger_payload_json = db.Column(db.JSON)
    error_message = db.Column(db.Text)
    correlation_id = db.Column(db.String(36), default=lambda: str(uuid.uuid4()), nullable=False, index=True)
    
    # Relationships
    workflow = db.relationship('Workflow', back_populates='runs')
    logs = db.relationship('RunLog', back_populates='run', cascade='all, delete-orphan', 
                          order_by='RunLog.started_at')
    
    def to_dict(self, include_logs=False):
        result = {
            'id': self.id,
            'workflow_id': self.workflow_id,
            'version': self.version,
            'status': self.status,
            'started_at': self.started_at.isoformat(),
            'finished_at': self.finished_at.isoformat() if self.finished_at else None,
            'triggered_by': self.triggered_by,
            'trigger_payload': self.trigger_payload_json,
            'error_message': self.error_message,
            'correlation_id': self.correlation_id
        }
        if include_logs:
            result['logs'] = [log.to_dict() for log in self.logs]
        return result
    
    def get_duration(self):
        """Get run duration in seconds"""
        if self.finished_at and self.started_at:
            return (self.finished_at - self.started_at).total_seconds()
        return None
    
    def is_terminal_status(self):
        """Check if run is in a terminal state"""
        return self.status in ['completed', 'failed', 'cancelled']
    
    def __repr__(self):
        return f'<Run {self.id}:{self.status}>'

class RunLog(db.Model):
    __tablename__ = 'run_logs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id = db.Column(db.String(36), db.ForeignKey('runs.id'), nullable=False, index=True)
    node_id = db.Column(db.String(255), nullable=False)
    node_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.Enum('pending', 'running', 'completed', 'failed', 'skipped', name='node_status'), 
                      default='pending', nullable=False)
    input_json = db.Column(db.JSON)
    output_json = db.Column(db.JSON)
    started_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    finished_at = db.Column(db.DateTime)
    error_message = db.Column(db.Text)
    retries = db.Column(db.Integer, default=0, nullable=False)
    execution_metadata = db.Column(db.JSON)  # For storing provider info, timing details, etc.
    
    # Relationships
    run = db.relationship('Run', back_populates='logs')
    
    def to_dict(self):
        return {
            'id': self.id,
            'run_id': self.run_id,
            'node_id': self.node_id,
            'node_type': self.node_type,
            'status': self.status,
            'input': self.input_json,
            'output': self.output_json,
            'started_at': self.started_at.isoformat(),
            'finished_at': self.finished_at.isoformat() if self.finished_at else None,
            'error_message': self.error_message,
            'retries': self.retries,
            'execution_metadata': self.execution_metadata
        }
    
    def get_duration(self):
        """Get node execution duration in seconds"""
        if self.finished_at and self.started_at:
            return (self.finished_at - self.started_at).total_seconds()
        return None
    
    def __repr__(self):
        return f'<RunLog {self.run_id}:{self.node_id}:{self.status}>'
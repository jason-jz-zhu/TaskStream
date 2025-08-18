from datetime import datetime
from app import db
import json

class Workflow(db.Model):
    __tablename__ = 'workflows'
    
    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text)
    version = db.Column(db.Integer, default=1, nullable=False)
    state_json = db.Column(db.JSON, nullable=False)  # Workflow definition (nodes, edges, etc.)
    published = db.Column(db.Boolean, default=False, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = db.relationship('Organization', back_populates='workflows')
    creator = db.relationship('User', foreign_keys=[created_by], back_populates='created_workflows')
    versions = db.relationship('WorkflowVersion', back_populates='workflow', cascade='all, delete-orphan')
    runs = db.relationship('Run', back_populates='workflow', cascade='all, delete-orphan')
    
    # Unique constraint on org + slug
    __table_args__ = (db.UniqueConstraint('organization_id', 'slug', name='uq_workflow_org_slug'),)
    
    def to_dict(self, include_state=False):
        result = {
            'id': self.id,
            'organization_id': self.organization_id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'version': self.version,
            'published': self.published,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        if include_state:
            result['state'] = self.state_json
        return result
    
    def get_nodes(self):
        """Extract nodes from workflow state"""
        return self.state_json.get('nodes', [])
    
    def get_edges(self):
        """Extract edges from workflow state"""
        return self.state_json.get('edges', [])
    
    def validate_dag(self):
        """Validate that the workflow forms a valid DAG"""
        nodes = {node['id']: node for node in self.get_nodes()}
        edges = self.get_edges()
        
        # Build adjacency list
        graph = {node_id: [] for node_id in nodes.keys()}
        for edge in edges:
            if edge['source'] in graph and edge['target'] in graph:
                graph[edge['source']].append(edge['target'])
        
        # Check for cycles using DFS
        visited = set()
        rec_stack = set()
        
        def has_cycle(node):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph[node]:
                if neighbor not in visited:
                    if has_cycle(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for node_id in nodes.keys():
            if node_id not in visited:
                if has_cycle(node_id):
                    return False, "Workflow contains cycles"
        
        return True, "Valid DAG"
    
    def __repr__(self):
        return f'<Workflow {self.name}:{self.version}>'

class WorkflowVersion(db.Model):
    __tablename__ = 'workflow_versions'
    
    id = db.Column(db.Integer, primary_key=True)
    workflow_id = db.Column(db.Integer, db.ForeignKey('workflows.id'), nullable=False, index=True)
    version = db.Column(db.Integer, nullable=False)
    state_json = db.Column(db.JSON, nullable=False)
    changelog = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    workflow = db.relationship('Workflow', back_populates='versions')
    
    # Unique constraint on workflow + version
    __table_args__ = (db.UniqueConstraint('workflow_id', 'version', name='uq_workflow_version'),)
    
    def to_dict(self, include_state=False):
        result = {
            'id': self.id,
            'workflow_id': self.workflow_id,
            'version': self.version,
            'changelog': self.changelog,
            'created_at': self.created_at.isoformat()
        }
        if include_state:
            result['state'] = self.state_json
        return result
    
    def __repr__(self):
        return f'<WorkflowVersion {self.workflow_id}:{self.version}>'
from datetime import datetime
from app import db
from pgvector.sqlalchemy import Vector

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)
    source = db.Column(db.String(255), nullable=False)  # 'upload', 'url', 'email', etc.
    source_url = db.Column(db.Text)  # Original URL or file path
    title = db.Column(db.String(500))
    s3_key = db.Column(db.String(500))  # S3 object key for original file
    text = db.Column(db.Text, nullable=False)  # Extracted/processed text content
    embedding = db.Column(Vector(1536))  # Vector embedding (default OpenAI ada-002 dimensions)
    metadata_json = db.Column(db.JSON)  # Additional metadata (file type, size, etc.)
    chunk_index = db.Column(db.Integer, default=0)  # For chunked documents
    parent_document_id = db.Column(db.Integer, db.ForeignKey('documents.id'))  # For chunks
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = db.relationship('Organization', back_populates='documents')
    parent_document = db.relationship('Document', remote_side=[id], backref='chunks')
    
    def to_dict(self, include_embedding=False):
        result = {
            'id': self.id,
            'organization_id': self.organization_id,
            'source': self.source,
            'source_url': self.source_url,
            'title': self.title,
            's3_key': self.s3_key,
            'text': self.text,
            'metadata': self.metadata_json,
            'chunk_index': self.chunk_index,
            'parent_document_id': self.parent_document_id,
            'created_at': self.created_at.isoformat()
        }
        if include_embedding and self.embedding:
            result['embedding'] = self.embedding
        return result
    
    def get_text_preview(self, max_length=200):
        """Get a preview of the document text"""
        if len(self.text) <= max_length:
            return self.text
        return self.text[:max_length] + '...'
    
    @classmethod
    def similarity_search(cls, organization_id, query_embedding, limit=10, similarity_threshold=0.7):
        """Perform similarity search using pgvector"""
        from sqlalchemy import text
        
        # Using cosine similarity (1 - cosine distance)
        query = text("""
            SELECT id, organization_id, source, title, text, metadata_json, 
                   chunk_index, parent_document_id, created_at,
                   1 - (embedding <=> :query_embedding) as similarity
            FROM documents 
            WHERE organization_id = :org_id 
              AND embedding IS NOT NULL
              AND 1 - (embedding <=> :query_embedding) >= :threshold
            ORDER BY embedding <=> :query_embedding
            LIMIT :limit
        """)
        
        result = db.session.execute(query, {
            'query_embedding': str(query_embedding),
            'org_id': organization_id,
            'threshold': similarity_threshold,
            'limit': limit
        })
        
        return [dict(row._mapping) for row in result]
    
    def __repr__(self):
        return f'<Document {self.id}:{self.title or self.source}>'
import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-for-demo')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-jwt-secret-for-demo')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///ai_workflow_builder.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_TOKEN_LOCATION'] = ['cookies']
    app.config['JWT_COOKIE_SECURE'] = False  # For local development
    app.config['JWT_COOKIE_CSRF_PROTECT'] = False  # Disabled for simplicity
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    
    # CORS setup
    CORS(app, origins=['http://localhost:3000'], supports_credentials=True)
    
    # Simple routes for demo
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy', 'service': 'ai-workflow-builder'})
    
    @app.route('/api/auth/me')
    def me():
        return jsonify({
            'user': {
                'id': 1,
                'email': 'demo@aiworkflow.com',
                'name': 'Demo User'
            },
            'organizations': [{
                'id': 1,
                'name': 'Demo Organization',
                'slug': 'demo-org',
                'role': 'owner'
            }]
        })
    
    @app.route('/api/workflows')
    def workflows():
        return jsonify({
            'workflows': [
                {
                    'id': 1,
                    'name': 'Email Triage Assistant',
                    'description': 'Automatically classify and respond to emails',
                    'version': 1,
                    'published': True,
                    'created_at': '2024-01-01T00:00:00Z',
                    'updated_at': '2024-01-01T00:00:00Z'
                },
                {
                    'id': 2,
                    'name': 'Blog Content Optimizer',
                    'description': 'Optimize blog content for SEO and readability',
                    'version': 1,
                    'published': True,
                    'created_at': '2024-01-01T00:00:00Z',
                    'updated_at': '2024-01-01T00:00:00Z'
                }
            ]
        })
    
    @app.route('/api/workflows/generate', methods=['POST'])
    def generate_workflow():
        data = request.get_json()
        user_input = data.get('description', '')
        
        # Simple AI-like workflow generation logic
        workflow = {
            'name': f'Generated Workflow from: {user_input[:50]}...',
            'description': f'Auto-generated workflow: {user_input}',
            'nodes': [
                {
                    'id': '1',
                    'type': 'input',
                    'position': {'x': 100, 'y': 100},
                    'data': {'label': 'Start Trigger', 'type': 'trigger'}
                },
                {
                    'id': '2', 
                    'position': {'x': 300, 'y': 100},
                    'data': {'label': 'AI Processor', 'type': 'llm'}
                },
                {
                    'id': '3',
                    'type': 'output',
                    'position': {'x': 500, 'y': 100},
                    'data': {'label': 'Output Result', 'type': 'email_send'}
                }
            ],
            'edges': [
                {'id': 'e1-2', 'source': '1', 'target': '2'},
                {'id': 'e2-3', 'source': '2', 'target': '3'}
            ]
        }
        
        return jsonify({
            'success': True,
            'workflow': workflow
        })
    
    @app.route('/')
    def index():
        return jsonify({
            'message': 'AI Workflow Builder API',
            'status': 'running',
            'endpoints': [
                '/api/health',
                '/api/auth/me',
                '/api/workflows'
            ]
        })
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5001)
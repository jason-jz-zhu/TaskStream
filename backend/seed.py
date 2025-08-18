"""Seed script for development data"""

import os
import sys
from datetime import datetime
from flask import Flask

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Organization, OrganizationMember, Workflow, Connection
import json

def create_demo_data():
    """Create demo data for development"""
    app = create_app()
    
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Check if demo user already exists
        demo_user = User.query.filter_by(email='demo@aiworkflow.com').first()
        if demo_user:
            print("Demo data already exists")
            return
        
        print("Creating demo data...")
        
        # Create demo organization
        demo_org = Organization(
            name='Demo Organization',
            slug='demo-org'
        )
        db.session.add(demo_org)
        db.session.flush()
        
        # Create demo user
        demo_user = User(
            email='demo@aiworkflow.com',
            name='Demo User'
        )
        demo_user.set_password('demo123456')
        db.session.add(demo_user)
        db.session.flush()
        
        # Add user to organization as owner
        membership = OrganizationMember(
            user_id=demo_user.id,
            organization_id=demo_org.id,
            role='owner'
        )
        db.session.add(membership)
        
        # Create demo OpenAI connection
        openai_connection = Connection(
            organization_id=demo_org.id,
            type='openai',
            name='OpenAI GPT',
            description='OpenAI GPT models for text generation',
            metadata_json={
                'models': ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo-preview'],
                'endpoint': 'https://api.openai.com/v1'
            }
        )
        db.session.add(openai_connection)
        
        # Create demo Ollama connection
        ollama_connection = Connection(
            organization_id=demo_org.id,
            type='ollama',
            name='Local Ollama',
            description='Local Ollama for running open-source models',
            metadata_json={
                'base_url': 'http://localhost:11434',
                'models': ['llama2', 'mistral', 'codellama']
            }
        )
        db.session.add(ollama_connection)
        
        # Create demo workflow - Email Triage Assistant
        email_triage_workflow = Workflow(
            organization_id=demo_org.id,
            name='Email Triage Assistant',
            slug='email-triage',
            description='Automatically classify and respond to emails',
            state_json={
                'nodes': [
                    {
                        'id': 'trigger-1',
                        'type': 'trigger',
                        'position': {'x': 100, 'y': 100},
                        'data': {
                            'type': 'webhook',
                            'label': 'Email Trigger'
                        }
                    },
                    {
                        'id': 'llm-1',
                        'type': 'llm',
                        'position': {'x': 400, 'y': 100},
                        'data': {
                            'provider': 'openai',
                            'model': 'gpt-3.5-turbo',
                            'prompt': 'Classify this email as urgent, action_needed, or informational: {email_content}',
                            'label': 'Email Classifier'
                        }
                    },
                    {
                        'id': 'branch-1',
                        'type': 'branch',
                        'position': {'x': 700, 'y': 100},
                        'data': {
                            'condition': 'classification == "urgent"',
                            'label': 'Is Urgent?'
                        }
                    },
                    {
                        'id': 'llm-2',
                        'type': 'llm',
                        'position': {'x': 1000, 'y': 50},
                        'data': {
                            'provider': 'openai',
                            'model': 'gpt-3.5-turbo',
                            'prompt': 'Draft a professional response to this urgent email: {email_content}',
                            'label': 'Draft Response'
                        }
                    },
                    {
                        'id': 'human-review-1',
                        'type': 'human_review',
                        'position': {'x': 1300, 'y': 50},
                        'data': {
                            'message': 'Please review the drafted response before sending',
                            'label': 'Review Response'
                        }
                    }
                ],
                'edges': [
                    {
                        'id': 'e1-2',
                        'source': 'trigger-1',
                        'target': 'llm-1'
                    },
                    {
                        'id': 'e2-3',
                        'source': 'llm-1',
                        'target': 'branch-1'
                    },
                    {
                        'id': 'e3-4',
                        'source': 'branch-1',
                        'target': 'llm-2',
                        'sourceHandle': 'true'
                    },
                    {
                        'id': 'e4-5',
                        'source': 'llm-2',
                        'target': 'human-review-1'
                    }
                ]
            },
            created_by=demo_user.id,
            published=True
        )
        db.session.add(email_triage_workflow)
        
        # Create demo workflow - Blog Tuning
        blog_tuning_workflow = Workflow(
            organization_id=demo_org.id,
            name='Blog Content Optimizer',
            slug='blog-optimizer',
            description='Optimize blog content for SEO and readability',
            state_json={
                'nodes': [
                    {
                        'id': 'trigger-1',
                        'type': 'trigger',
                        'position': {'x': 100, 'y': 100},
                        'data': {
                            'type': 'manual',
                            'label': 'Start Optimization'
                        }
                    },
                    {
                        'id': 'http-1',
                        'type': 'http',
                        'position': {'x': 400, 'y': 100},
                        'data': {
                            'method': 'GET',
                            'url': '{blog_url}',
                            'label': 'Fetch Blog Content'
                        }
                    },
                    {
                        'id': 'text-parser-1',
                        'type': 'text_parser',
                        'position': {'x': 700, 'y': 100},
                        'data': {
                            'type': 'html_to_text',
                            'label': 'Extract Text'
                        }
                    },
                    {
                        'id': 'llm-1',
                        'type': 'llm',
                        'position': {'x': 1000, 'y': 100},
                        'data': {
                            'provider': 'openai',
                            'model': 'gpt-4',
                            'prompt': 'Rewrite this blog post for better SEO and readability. Make it engaging and well-structured: {content}',
                            'label': 'Optimize Content'
                        }
                    },
                    {
                        'id': 'storage-1',
                        'type': 'storage',
                        'position': {'x': 1300, 'y': 100},
                        'data': {
                            'operation': 'save',
                            'filename': 'optimized_blog_{timestamp}.md',
                            'label': 'Save Optimized Content'
                        }
                    }
                ],
                'edges': [
                    {
                        'id': 'e1-2',
                        'source': 'trigger-1',
                        'target': 'http-1'
                    },
                    {
                        'id': 'e2-3',
                        'source': 'http-1',
                        'target': 'text-parser-1'
                    },
                    {
                        'id': 'e3-4',
                        'source': 'text-parser-1',
                        'target': 'llm-1'
                    },
                    {
                        'id': 'e4-5',
                        'source': 'llm-1',
                        'target': 'storage-1'
                    }
                ]
            },
            created_by=demo_user.id,
            published=True
        )
        db.session.add(blog_tuning_workflow)
        
        db.session.commit()
        print("Demo data created successfully!")
        print("Demo user: demo@aiworkflow.com / demo123456")
        print("Organization: Demo Organization")

if __name__ == '__main__':
    create_demo_data()
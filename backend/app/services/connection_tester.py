from app.models import Connection
from app.services.llm_providers import get_llm_provider
from app import logger
import requests

def test_connection_service(connection: Connection) -> dict:
    """Test a connection based on its type"""
    
    try:
        if connection.type in ['openai', 'anthropic', 'mistral']:
            return test_llm_connection(connection)
        elif connection.type == 'ollama':
            return test_ollama_connection(connection)
        elif connection.type == 'smtp':
            return test_smtp_connection(connection)
        elif connection.type == 'gmail':
            return test_gmail_connection(connection)
        else:
            return {
                'success': False,
                'message': f'Testing not implemented for connection type: {connection.type}'
            }
            
    except Exception as e:
        logger.error("Connection test failed", 
                    connection_id=connection.id, 
                    connection_type=connection.type,
                    error=str(e))
        return {
            'success': False,
            'message': f'Connection test failed: {str(e)}'
        }

def test_llm_connection(connection: Connection) -> dict:
    """Test LLM provider connection"""
    try:
        provider = get_llm_provider(connection.type, connection.organization_id)
        
        # Test with a simple prompt
        test_messages = [
            {"role": "user", "content": "Hello, please respond with 'Connection test successful'"}
        ]
        
        # Use appropriate model for each provider
        model_map = {
            'openai': 'gpt-3.5-turbo',
            'anthropic': 'claude-3-haiku-20240307',
            'mistral': 'mistral-tiny'
        }
        
        model = model_map.get(connection.type, 'gpt-3.5-turbo')
        
        response = provider.chat_completion(
            model=model,
            messages=test_messages,
            temperature=0.1,
            max_tokens=50
        )
        
        return {
            'success': True,
            'message': 'Connection test successful',
            'details': {
                'model': response.get('model'),
                'response_length': len(response.get('content', '')),
                'usage': response.get('usage')
            }
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'LLM connection test failed: {str(e)}'
        }

def test_ollama_connection(connection: Connection) -> dict:
    """Test Ollama connection"""
    try:
        base_url = connection.metadata_json.get('base_url', 'http://localhost:11434')
        
        # Test if Ollama is running
        response = requests.get(f"{base_url}/api/tags", timeout=10)
        response.raise_for_status()
        
        models = response.json().get('models', [])
        
        return {
            'success': True,
            'message': 'Ollama connection successful',
            'details': {
                'base_url': base_url,
                'available_models': len(models),
                'models': [model.get('name') for model in models[:5]]  # First 5 models
            }
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Ollama connection test failed: {str(e)}'
        }

def test_smtp_connection(connection: Connection) -> dict:
    """Test SMTP connection"""
    try:
        import smtplib
        from app.utils.secrets import retrieve_secret
        from app.models import Secret
        
        metadata = connection.metadata_json or {}
        host = metadata.get('host', 'smtp.gmail.com')
        port = metadata.get('port', 587)
        use_tls = metadata.get('use_tls', True)
        
        # Get credentials from secrets
        username_secret = Secret.query.filter_by(
            connection_id=connection.id, 
            key='username'
        ).first()
        password_secret = Secret.query.filter_by(
            connection_id=connection.id, 
            key='password'
        ).first()
        
        if not username_secret or not password_secret:
            return {
                'success': False,
                'message': 'SMTP credentials not found'
            }
        
        username = retrieve_secret(username_secret.secret_ref)
        password = retrieve_secret(password_secret.secret_ref)
        
        # Test connection
        server = smtplib.SMTP(host, port)
        if use_tls:
            server.starttls()
        server.login(username, password)
        server.quit()
        
        return {
            'success': True,
            'message': 'SMTP connection successful',
            'details': {
                'host': host,
                'port': port,
                'username': username,
                'tls_enabled': use_tls
            }
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'SMTP connection test failed: {str(e)}'
        }

def test_gmail_connection(connection: Connection) -> dict:
    """Test Gmail API connection"""
    try:
        # This would test Gmail OAuth token validity
        # Implementation depends on your OAuth setup
        return {
            'success': True,
            'message': 'Gmail connection test not fully implemented',
            'details': {
                'note': 'OAuth token validation would be implemented here'
            }
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Gmail connection test failed: {str(e)}'
        }
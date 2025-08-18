import os
import openai
import anthropic
from mistralai.client import MistralClient
import requests
from typing import Dict, Any, List
from app.models import Connection, Secret
from app.utils.secrets import retrieve_secret
from app import logger

class BaseLLMProvider:
    """Base class for LLM providers"""
    
    def __init__(self, connection: Connection = None):
        self.connection = connection
    
    def chat_completion(self, model: str, messages: List[Dict[str, str]], 
                       temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
        raise NotImplementedError

class OpenAIProvider(BaseLLMProvider):
    """OpenAI provider"""
    
    def __init__(self, connection: Connection = None):
        super().__init__(connection)
        
        if connection:
            # Get API key from connection secrets
            api_key_secret = Secret.query.filter_by(
                connection_id=connection.id, 
                key='api_key'
            ).first()
            
            if api_key_secret:
                self.api_key = retrieve_secret(api_key_secret.secret_ref)
            else:
                raise ValueError("OpenAI API key not found in connection")
        else:
            # Fallback to environment variable
            self.api_key = os.getenv('OPENAI_API_KEY')
            
        if not self.api_key:
            raise ValueError("OpenAI API key not configured")
            
        self.client = openai.OpenAI(api_key=self.api_key)
    
    def chat_completion(self, model: str, messages: List[Dict[str, str]], 
                       temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return {
                'content': response.choices[0].message.content,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'model': response.model,
                'finish_reason': response.choices[0].finish_reason
            }
            
        except Exception as e:
            logger.error("OpenAI API call failed", error=str(e), model=model)
            raise

class AnthropicProvider(BaseLLMProvider):
    """Anthropic provider"""
    
    def __init__(self, connection: Connection = None):
        super().__init__(connection)
        
        if connection:
            api_key_secret = Secret.query.filter_by(
                connection_id=connection.id, 
                key='api_key'
            ).first()
            
            if api_key_secret:
                self.api_key = retrieve_secret(api_key_secret.secret_ref)
            else:
                raise ValueError("Anthropic API key not found in connection")
        else:
            self.api_key = os.getenv('ANTHROPIC_API_KEY')
            
        if not self.api_key:
            raise ValueError("Anthropic API key not configured")
            
        self.client = anthropic.Anthropic(api_key=self.api_key)
    
    def chat_completion(self, model: str, messages: List[Dict[str, str]], 
                       temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
        try:
            # Convert messages format for Anthropic
            system_message = ""
            user_messages = []
            
            for msg in messages:
                if msg['role'] == 'system':
                    system_message = msg['content']
                else:
                    user_messages.append(msg)
            
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_message if system_message else None,
                messages=user_messages
            )
            
            return {
                'content': response.content[0].text,
                'usage': {
                    'prompt_tokens': response.usage.input_tokens,
                    'completion_tokens': response.usage.output_tokens,
                    'total_tokens': response.usage.input_tokens + response.usage.output_tokens
                },
                'model': response.model,
                'finish_reason': response.stop_reason
            }
            
        except Exception as e:
            logger.error("Anthropic API call failed", error=str(e), model=model)
            raise

class OllamaProvider(BaseLLMProvider):
    """Ollama local provider"""
    
    def __init__(self, connection: Connection = None):
        super().__init__(connection)
        
        if connection and connection.metadata_json:
            self.base_url = connection.metadata_json.get('base_url', 'http://localhost:11434')
        else:
            self.base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    
    def chat_completion(self, model: str, messages: List[Dict[str, str]], 
                       temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
        try:
            # Format messages for Ollama
            prompt = ""
            for msg in messages:
                if msg['role'] == 'system':
                    prompt += f"System: {msg['content']}\n"
                elif msg['role'] == 'user':
                    prompt += f"Human: {msg['content']}\n"
                elif msg['role'] == 'assistant':
                    prompt += f"Assistant: {msg['content']}\n"
            
            prompt += "Assistant: "
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    'model': model,
                    'prompt': prompt,
                    'stream': False,
                    'options': {
                        'temperature': temperature,
                        'num_predict': max_tokens
                    }
                },
                timeout=120
            )
            
            response.raise_for_status()
            data = response.json()
            
            return {
                'content': data.get('response', ''),
                'usage': {
                    'prompt_tokens': data.get('prompt_eval_count', 0),
                    'completion_tokens': data.get('eval_count', 0),
                    'total_tokens': data.get('prompt_eval_count', 0) + data.get('eval_count', 0)
                },
                'model': model,
                'finish_reason': 'stop' if data.get('done') else 'length'
            }
            
        except Exception as e:
            logger.error("Ollama API call failed", error=str(e), model=model, base_url=self.base_url)
            raise

class MistralProvider(BaseLLMProvider):
    """Mistral provider"""
    
    def __init__(self, connection: Connection = None):
        super().__init__(connection)
        
        if connection:
            api_key_secret = Secret.query.filter_by(
                connection_id=connection.id, 
                key='api_key'
            ).first()
            
            if api_key_secret:
                self.api_key = retrieve_secret(api_key_secret.secret_ref)
            else:
                raise ValueError("Mistral API key not found in connection")
        else:
            self.api_key = os.getenv('MISTRAL_API_KEY')
            
        if not self.api_key:
            raise ValueError("Mistral API key not configured")
            
        self.client = MistralClient(api_key=self.api_key)
    
    def chat_completion(self, model: str, messages: List[Dict[str, str]], 
                       temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
        try:
            response = self.client.chat(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return {
                'content': response.choices[0].message.content,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'model': model,
                'finish_reason': response.choices[0].finish_reason
            }
            
        except Exception as e:
            logger.error("Mistral API call failed", error=str(e), model=model)
            raise

def get_llm_provider(provider_name: str, organization_id: int) -> BaseLLMProvider:
    """Get LLM provider instance"""
    
    # First try to find a connection for this provider
    connection = Connection.query.filter_by(
        organization_id=organization_id,
        type=provider_name,
        is_active=True
    ).first()
    
    # Provider mapping
    providers = {
        'openai': OpenAIProvider,
        'anthropic': AnthropicProvider,
        'mistral': MistralProvider,
        'ollama': OllamaProvider
    }
    
    provider_class = providers.get(provider_name)
    if not provider_class:
        raise ValueError(f"Unsupported LLM provider: {provider_name}")
    
    return provider_class(connection)
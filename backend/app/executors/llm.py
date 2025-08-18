from .base import BaseExecutor
from app.services.llm_providers import get_llm_provider
from typing import Dict, Any
import json

class LLMExecutor(BaseExecutor):
    """Executor for LLM nodes"""
    
    def execute(self, node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]) -> Dict[str, Any]:
        provider = node_config.get('provider', 'openai')
        model = node_config.get('model', 'gpt-3.5-turbo')
        prompt_template = node_config.get('prompt', '')
        system_prompt = node_config.get('system_prompt', '')
        temperature = node_config.get('temperature', 0.7)
        max_tokens = node_config.get('max_tokens', 1000)
        
        # Build prompt from template and inputs
        prompt = self._build_prompt(prompt_template, inputs)
        
        # Get LLM provider
        llm_provider = get_llm_provider(provider, run_context['organization_id'])
        
        # Prepare messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Call LLM
        response = llm_provider.chat_completion(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return {
            'output': {
                'text': response['content'],
                'usage': response.get('usage', {}),
                'model': model,
                'provider': provider
            },
            'metadata': {
                'provider': provider,
                'model': model,
                'prompt_tokens': response.get('usage', {}).get('prompt_tokens', 0),
                'completion_tokens': response.get('usage', {}).get('completion_tokens', 0),
                'total_tokens': response.get('usage', {}).get('total_tokens', 0)
            }
        }
    
    def _build_prompt(self, template: str, inputs: Dict[str, Any]) -> str:
        """Build prompt from template and inputs"""
        try:
            # Simple template substitution
            prompt = template
            for key, value in inputs.items():
                placeholder = f"{{{key}}}"
                if isinstance(value, (dict, list)):
                    value = json.dumps(value, indent=2)
                prompt = prompt.replace(placeholder, str(value))
            
            return prompt
            
        except Exception as e:
            raise ValueError(f"Failed to build prompt: {str(e)}")
    
    def validate_config(self, node_config: Dict[str, Any]) -> bool:
        required_fields = ['provider', 'model', 'prompt']
        return all(field in node_config for field in required_fields)
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "provider": {
                    "type": "string",
                    "enum": ["openai", "anthropic", "mistral", "ollama"],
                    "description": "LLM provider to use"
                },
                "model": {
                    "type": "string",
                    "description": "Model name (e.g., gpt-3.5-turbo, claude-3-sonnet)"
                },
                "prompt": {
                    "type": "string",
                    "description": "Prompt template with {variable} placeholders"
                },
                "system_prompt": {
                    "type": "string",
                    "description": "System prompt (optional)"
                },
                "temperature": {
                    "type": "number",
                    "minimum": 0.0,
                    "maximum": 2.0,
                    "default": 0.7,
                    "description": "Sampling temperature"
                },
                "max_tokens": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 8192,
                    "default": 1000,
                    "description": "Maximum tokens to generate"
                }
            },
            "required": ["provider", "model", "prompt"]
        }
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "description": "Input variables referenced in the prompt template"
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "output": {
                    "type": "object",
                    "properties": {
                        "text": {
                            "type": "string",
                            "description": "Generated text response"
                        },
                        "usage": {
                            "type": "object",
                            "description": "Token usage statistics"
                        },
                        "model": {
                            "type": "string",
                            "description": "Model used for generation"
                        },
                        "provider": {
                            "type": "string",
                            "description": "Provider used"
                        }
                    }
                }
            }
        }
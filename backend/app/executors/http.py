from .base import BaseExecutor
from typing import Dict, Any
import requests
import json

class HTTPExecutor(BaseExecutor):
    """Executor for HTTP request nodes"""
    
    def execute(self, node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]) -> Dict[str, Any]:
        method = node_config.get('method', 'GET').upper()
        url = node_config.get('url', '')
        headers = node_config.get('headers', {})
        body = node_config.get('body', '')
        timeout = node_config.get('timeout', 30)
        
        # Build URL with input substitution
        url = self._substitute_variables(url, inputs)
        
        # Build headers with input substitution
        processed_headers = {}
        for key, value in headers.items():
            processed_headers[key] = self._substitute_variables(str(value), inputs)
        
        # Build body with input substitution
        if body:
            body = self._substitute_variables(body, inputs)
            
            # Try to parse as JSON if it looks like JSON
            if body.strip().startswith('{') or body.strip().startswith('['):
                try:
                    body = json.loads(body)
                except json.JSONDecodeError:
                    pass
        
        # Make the request
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=processed_headers,
                data=body if isinstance(body, str) else None,
                json=body if isinstance(body, (dict, list)) else None,
                timeout=timeout
            )
            
            # Try to parse response as JSON
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                response_data = response.text
            
            return {
                'output': {
                    'status_code': response.status_code,
                    'headers': dict(response.headers),
                    'data': response_data,
                    'success': response.ok
                },
                'metadata': {
                    'method': method,
                    'url': url,
                    'response_time_ms': response.elapsed.total_seconds() * 1000
                }
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'output': {
                    'success': False,
                    'error': str(e),
                    'status_code': None,
                    'data': None
                },
                'metadata': {
                    'method': method,
                    'url': url,
                    'error_type': type(e).__name__
                }
            }
    
    def _substitute_variables(self, text: str, inputs: Dict[str, Any]) -> str:
        """Substitute {variable} placeholders in text"""
        result = text
        for key, value in inputs.items():
            placeholder = f"{{{key}}}"
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            result = result.replace(placeholder, str(value))
        return result
    
    def validate_config(self, node_config: Dict[str, Any]) -> bool:
        return 'url' in node_config and node_config['url'].strip()
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "method": {
                    "type": "string",
                    "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"],
                    "default": "GET",
                    "description": "HTTP method"
                },
                "url": {
                    "type": "string",
                    "description": "Request URL (supports {variable} placeholders)"
                },
                "headers": {
                    "type": "object",
                    "description": "HTTP headers (supports {variable} placeholders in values)"
                },
                "body": {
                    "type": "string",
                    "description": "Request body (supports {variable} placeholders)"
                },
                "timeout": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 300,
                    "default": 30,
                    "description": "Request timeout in seconds"
                }
            },
            "required": ["url"]
        }
from .base import BaseExecutor
from typing import Dict, Any

class TriggerExecutor(BaseExecutor):
    """Executor for trigger nodes - workflow entry points"""
    
    def execute(self, node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]) -> Dict[str, Any]:
        trigger_type = node_config.get('type', 'manual')
        
        # For webhook triggers, pass through the payload
        if trigger_type == 'webhook':
            webhook_data = run_context.get('trigger_payload', {})
            return {
                'output': {
                    'data': webhook_data,
                    'trigger_type': trigger_type
                }
            }
        
        # For scheduled triggers
        elif trigger_type == 'schedule':
            return {
                'output': {
                    'trigger_time': run_context.get('started_at'),
                    'trigger_type': trigger_type
                }
            }
        
        # For manual triggers
        else:
            return {
                'output': {
                    'trigger_type': 'manual',
                    'data': run_context.get('trigger_payload', {})
                }
            }
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "type": {
                    "type": "string",
                    "enum": ["manual", "webhook", "schedule"],
                    "default": "manual",
                    "description": "Type of trigger"
                },
                "webhook_path": {
                    "type": "string",
                    "description": "Webhook path (for webhook triggers)"
                },
                "schedule": {
                    "type": "string",
                    "description": "Cron expression (for scheduled triggers)"
                }
            },
            "required": ["type"]
        }
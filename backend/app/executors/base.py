from abc import ABC, abstractmethod
from typing import Dict, Any
import time

class BaseExecutor(ABC):
    """Base class for all node executors"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
    
    @abstractmethod
    def execute(self, node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the node with given configuration and inputs
        
        Args:
            node_config: Node configuration from the workflow
            inputs: Input data from connected nodes
            run_context: Context about the current run
            
        Returns:
            Dict with 'output' and optional 'metadata' keys
        """
        pass
    
    def pre_execute(self, node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]):
        """Hook called before execution"""
        self.start_time = time.time()
    
    def post_execute(self, result: Dict[str, Any], node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]):
        """Hook called after execution"""
        self.end_time = time.time()
        
        # Add timing metadata
        if 'metadata' not in result:
            result['metadata'] = {}
        
        result['metadata']['execution_time_seconds'] = self.end_time - self.start_time
        result['metadata']['executor_type'] = self.__class__.__name__
    
    def validate_config(self, node_config: Dict[str, Any]) -> bool:
        """Validate node configuration"""
        return True
    
    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        """Validate input data"""
        return True
    
    def get_schema(self) -> Dict[str, Any]:
        """Get JSON schema for node configuration"""
        return {
            "type": "object",
            "properties": {},
            "required": []
        }
    
    def get_input_schema(self) -> Dict[str, Any]:
        """Get JSON schema for expected inputs"""
        return {
            "type": "object",
            "properties": {},
            "required": []
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Get JSON schema for outputs"""
        return {
            "type": "object",
            "properties": {
                "output": {
                    "type": "object",
                    "description": "Output data from this node"
                }
            },
            "required": ["output"]
        }
    
    def __call__(self, node_config: Dict[str, Any], inputs: Dict[str, Any], run_context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the node with pre/post hooks"""
        # Validate inputs
        if not self.validate_config(node_config):
            raise ValueError("Invalid node configuration")
        
        if not self.validate_inputs(inputs):
            raise ValueError("Invalid input data")
        
        # Pre-execution hook
        self.pre_execute(node_config, inputs, run_context)
        
        try:
            # Execute the node
            result = self.execute(node_config, inputs, run_context)
            
            # Ensure result has required structure
            if not isinstance(result, dict) or 'output' not in result:
                result = {'output': result}
            
            # Post-execution hook
            self.post_execute(result, node_config, inputs, run_context)
            
            return result
            
        except Exception as e:
            self.end_time = time.time()
            raise
from .base import BaseExecutor
from .llm import LLMExecutor
from .http import HTTPExecutor
from .email import EmailIngestExecutor, EmailSendExecutor
from .text_parser import TextParserExecutor
from .branch import BranchExecutor
from .loop import LoopExecutor
from .function import FunctionExecutor
from .storage import StorageExecutor
from .human_review import HumanReviewExecutor
from .rag import RAGExecutor
from .trigger import TriggerExecutor

# Registry of executors by node type
EXECUTORS = {
    'trigger': TriggerExecutor,
    'email_ingest': EmailIngestExecutor,
    'email_send': EmailSendExecutor,
    'text_parser': TextParserExecutor,
    'llm': LLMExecutor,
    'rag': RAGExecutor,
    'http': HTTPExecutor,
    'function': FunctionExecutor,
    'branch': BranchExecutor,
    'loop': LoopExecutor,
    'human_review': HumanReviewExecutor,
    'storage': StorageExecutor
}

def get_executor(node_type):
    """Get executor instance for a node type"""
    executor_class = EXECUTORS.get(node_type)
    if executor_class:
        return executor_class()
    return None

def list_node_types():
    """List all available node types"""
    return list(EXECUTORS.keys())

__all__ = [
    'BaseExecutor',
    'get_executor',
    'list_node_types',
    'EXECUTORS'
]
"""
Agents module for Angelo_AI

This module provides the core agent functionality including:
- Agent: Main agent class for handling conversations
- FunctionTool: Base class for function tools
- RunContextWrapper: Context wrapper for running agents
- function_tool: Decorator for creating function tools
"""

from .agent import Agent
from .function_tool import FunctionTool, function_tool
from .runner import RunContextWrapper, Runner, trace
from .ai_service import AIService

__all__ = [
    "Agent",
    "FunctionTool", 
    "RunContextWrapper",
    "Runner",
    "AIService",
    "function_tool",
    "trace"
]

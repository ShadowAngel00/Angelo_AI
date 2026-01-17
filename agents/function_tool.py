"""
Function tool classes and decorators for the agents module.
"""

from typing import Callable, Any, Dict
import functools
import inspect


class FunctionTool:
    """Base class for function tools."""
    
    def __init__(self, func: Callable):
        self.func = func
        self.name = func.__name__
        self.description = func.__doc__ or ""
        self.signature = inspect.signature(func)
        
    def __call__(self, *args, **kwargs):
        """Call the underlying function."""
        return self.func(*args, **kwargs)
        
    def get_parameters(self) -> Dict[str, Any]:
        """Get function parameters information."""
        params = {}
        for name, param in self.signature.parameters.items():
            params[name] = {
                'name': name,
                'annotation': param.annotation,
                'default': param.default if param.default != inspect.Parameter.empty else None,
                'kind': param.kind
            }
        return params


def function_tool(func: Callable) -> FunctionTool:
    """
    Decorator to convert a function into a FunctionTool.
    
    Args:
        func: The function to convert
        
    Returns:
        FunctionTool instance
    """
    return FunctionTool(func)

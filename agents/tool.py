"""
Simple tool decorator for FinAgent agents.

This is a simplified version of the tool decorator that would normally come from the agents library.
It's used to mark methods as tools that can be called by agents.
"""

import functools
import inspect
from typing import Callable, Any, TypeVar

T = TypeVar('T')

class Tool:
    """Simple tool class to mimic the agents library tool behavior."""
    def __init__(self):
        self.name = None
        self.description = None


def tool(func: Callable[..., T]) -> Callable[..., T]:
    """
    Decorator to mark a method as a tool that can be called by agents.

    Args:
        func: The function to decorate

    Returns:
        The decorated function
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    # Store some metadata for debugging
    wrapper._is_tool = True
    wrapper._original_func = func

    return wrapper
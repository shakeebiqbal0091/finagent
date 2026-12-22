"""
Base Agent class for FinAgent agents.

This is a simplified version of the Agent class that would normally come from the agents library.
It's used to provide a base class for our custom agents.
"""

from agents.tool import tool
from typing import Any, Dict, Optional

class Agent:
    """Base class for FinAgent agents."""

    def __init__(self):
        self.tools = {}
        self._register_tools()

    def _register_tools(self):
        """Register tool methods as tools."""
        # Find all methods decorated with @tool
        for name, value in vars(type(self)).items():
            if callable(value) and getattr(value, '_is_tool', False):
                self.tools[name] = value

    async def __call__(self, message: str) -> str:
        """Call the agent with a message."""
        # This would be implemented by subclasses
        raise NotImplementedError("Agent must implement __call__ method")

    def __getattr__(self, name: str) -> Any:
        """Get a tool by name."""
        if name in self.tools:
            return self.tools[name]
        raise AttributeError(f"Tool '{name}' not found")
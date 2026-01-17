"""
Agent class for handling AI conversations and tool execution.
"""

from typing import List, Dict, Any, Callable, Optional
from dataclasses import dataclass


@dataclass
class AgentMessage:
    """Represents a message in the conversation."""
    role: str  # "user", "assistant", "system"
    content: str


class Agent:
    """Main agent class for handling conversations and tool execution."""
    
    def __init__(
        self, 
        name: str, 
        instructions: str, 
        tools: Optional[List[Callable]] = None
    ):
        """
        Initialize the agent.
        
        Args:
            name: Name of the agent
            instructions: System instructions for the agent
            tools: List of available tools/functions
        """
        self.name = name
        self.instructions = instructions
        self.tools = tools or []
        self.conversation_history: List[AgentMessage] = []
        
    def add_message(self, role: str, content: str):
        """Add a message to the conversation history."""
        self.conversation_history.append(AgentMessage(role=role, content=content))
        
    def get_conversation_context(self) -> str:
        """Get the full conversation context as a string."""
        context = f"System: {self.instructions}\n\n"
        for msg in self.conversation_history:
            context += f"{msg.role.title()}: {msg.content}\n"
        return context
        
    def get_available_tools(self) -> List[str]:
        """Get list of available tool names."""
        return [tool.name for tool in self.tools]

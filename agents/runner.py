"""
Runner classes for executing agents and managing conversation flow.
"""

import asyncio
from typing import List, Dict, Any, Optional, Union
from contextlib import contextmanager
from .agent import Agent, AgentMessage
from .ai_service import AIService
from .loading_indicator import show_loading


class RunResult:
    """Result of running an agent."""
    
    def __init__(self, final_output: str, messages: List[Dict[str, str]] = None):
        self.final_output = final_output
        self.messages = messages or []
        
    def to_input_list(self) -> List[List[Dict[str, str]]]:
        """Convert result to input list format for next iteration."""
        return [self.messages] if self.messages else []


class RunContextWrapper:
    """Context wrapper for running agents."""
    
    def __init__(self, agent: Agent):
        self.agent = agent
        self.context = {}
        
    def __enter__(self):
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


class Runner:
    """Main runner class for executing agents."""
    
    def __init__(self, api_key: str = None):
        """Initialize the runner with AI service."""
        try:
            self.ai_service = AIService(api_key)
        except ValueError as e:
            self.ai_service = None
    
    def update_api_key(self, api_key: str):
        """Update the API key and reinitialize the AI service."""
        try:
            self.ai_service = AIService(api_key)
        except Exception as e:
            self.ai_service = None
    
    async def run(self, agent: Agent, user_input: Union[str, List[List[Dict[str, str]]]]) -> RunResult:
        """
        Run the agent with the given input.
        
        Args:
            agent: The agent to run
            user_input: User input as string or conversation history
            
        Returns:
            RunResult with the agent's response
        """
        # Handle different input formats
        if isinstance(user_input, str):
            # Simple string input
            agent.add_message("user", user_input)
        elif isinstance(user_input, list):
            # Conversation history format
            for message_group in user_input:
                if isinstance(message_group, list):
                    for msg in message_group:
                        if isinstance(msg, dict) and "role" in msg and "content" in msg:
                            agent.add_message(msg["role"], msg["content"])
        
        # Generate response using AI service
        if not self.ai_service or not self.ai_service.client:
            return RunResult(
                final_output="OpenAI API not available. Please check your API key configuration.",
                messages=[{"role": "assistant", "content": "OpenAI API not available. Please check your API key configuration."}]
            )
        
        try:
            # Show loading indicator during AI response generation
            with show_loading("Generazione contenuto"):
                response = await self._generate_ai_response(agent)
        except Exception as e:
            return RunResult(
                final_output=f"Error: {str(e)}",
                messages=[{"role": "assistant", "content": f"Error: {str(e)}"}]
            )
        
        # Add assistant response to history
        agent.add_message("assistant", response)
        
        return RunResult(
            final_output=response,
            messages=[{"role": "assistant", "content": response}]
        )
    
    async def _generate_ai_response(self, agent: Agent) -> str:
        """
        Generate response using OpenAI API.
        
        Args:
            agent: The agent to generate response for
            
        Returns:
            AI generated response
        """
        try:
            # Convert conversation history to OpenAI format
            messages = []
            for msg in agent.conversation_history:
                messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
            
            # Add system instructions
            messages.insert(0, {
                "role": "system",
                "content": agent.instructions
            })
            
            # Generate response using AI service
            response = self.ai_service.generate_response(messages, agent.tools)
            
            return response
            
        except Exception as e:
            return f"Error generating response: {str(e)}"


@contextmanager
def trace(workflow_name: str = "Workflow"):
    """
    Context manager for tracing workflow execution.
    
    Args:
        workflow_name: Name of the workflow being traced
    """
    try:
        yield
    finally:
        pass

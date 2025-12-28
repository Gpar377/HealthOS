"""Base Agent class for HealthOS multi-agent system."""
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class BaseAgent:
    """Base class for all HealthOS agents with reasoning capabilities."""
    
    def __init__(self, name: str, role: str, llm=None):
        self.name = name
        self.role = role
        self.llm = llm
        self.memory = []
        self.tools = {}
        
    def observe(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Observe current state and extract relevant information."""
        observation = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "context": context
        }
        self.memory.append(observation)
        return observation
    
    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """Reason about the observation and generate insights."""
        # To be implemented by subclasses
        raise NotImplementedError
    
    def act(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """Execute decision and return result."""
        action = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "decision": decision,
            "status": "executed"
        }
        return action
    
    def reflect(self, action: Dict[str, Any]) -> str:
        """Generate explanation for the action taken."""
        return f"{self.name}: {action.get('reasoning', 'Action completed')}"
    
    def register_tool(self, name: str, func: callable, description: str):
        """Register a tool that this agent can use."""
        self.tools[name] = {"func": func, "description": description}
    
    def use_tool(self, tool_name: str, **kwargs) -> Any:
        """Execute a registered tool."""
        if tool_name not in self.tools:
            raise ValueError(f"Tool {tool_name} not found")
        return self.tools[tool_name]["func"](**kwargs)
    
    def get_memory(self, last_n: int = 5) -> List[Dict]:
        """Retrieve recent memory."""
        return self.memory[-last_n:] if self.memory else []


class AgentMessage:
    """Message format for inter-agent communication."""
    
    def __init__(self, sender: str, recipient: str, msg_type: str, 
                 content: Dict, priority: int = 5):
        self.sender = sender
        self.recipient = recipient
        self.msg_type = msg_type  # 'recommendation', 'query', 'alert'
        self.content = content
        self.priority = priority
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        return {
            "sender": self.sender,
            "recipient": self.recipient,
            "type": self.msg_type,
            "content": self.content,
            "priority": self.priority,
            "timestamp": self.timestamp
        }


class MessageBus:
    """Simple message bus for agent communication."""
    
    def __init__(self):
        self.messages = []
        self.subscribers = {}
    
    def publish(self, message: AgentMessage):
        """Publish message to the bus."""
        self.messages.append(message)
        
    def subscribe(self, agent_name: str):
        """Subscribe agent to receive messages."""
        if agent_name not in self.subscribers:
            self.subscribers[agent_name] = []
    
    def get_messages(self, agent_name: str, msg_type: Optional[str] = None) -> List[Dict]:
        """Get messages for a specific agent."""
        msgs = [m.to_dict() for m in self.messages 
                if m.recipient == agent_name or m.recipient == "broadcast"]
        if msg_type:
            msgs = [m for m in msgs if m["type"] == msg_type]
        return msgs
    
    def clear(self):
        """Clear all messages."""
        self.messages = []

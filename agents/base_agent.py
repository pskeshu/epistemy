import uuid
import asyncio
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Message:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str = ""
    recipient_id: str = ""
    content: Any = None
    message_type: str = "info"
    timestamp: float = field(default_factory=lambda: asyncio.get_event_loop().time())


class Agent(ABC):
    def __init__(self, name: str, capabilities: List[str] = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.capabilities = capabilities or []
        self.children: List['Agent'] = []
        self.parent: Optional['Agent'] = None
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.running = False
        
    def spawn_agent(self, agent_class, *args, **kwargs) -> 'Agent':
        child = agent_class(*args, **kwargs)
        child.parent = self
        self.children.append(child)
        return child
    
    async def communicate(self, recipient_id: str, content: Any, message_type: str = "info"):
        message = Message(
            sender_id=self.id,
            recipient_id=recipient_id,
            content=content,
            message_type=message_type
        )
        return message
    
    async def receive_message(self, message: Message):
        await self.message_queue.put(message)
    
    async def process_messages(self):
        while self.running:
            try:
                message = await asyncio.wait_for(self.message_queue.get(), timeout=1.0)
                await self.handle_message(message)
            except asyncio.TimeoutError:
                continue
    
    @abstractmethod
    async def handle_message(self, message: Message):
        pass
    
    @abstractmethod
    async def execute_task(self, task):
        pass
    
    async def start(self):
        self.running = True
        await self.process_messages()
    
    async def stop(self):
        self.running = False
        for child in self.children:
            await child.stop()
    
    def has_capability(self, capability: str) -> bool:
        return capability in self.capabilities
    
    def __repr__(self):
        return f"Agent(name={self.name}, id={self.id[:8]}, capabilities={self.capabilities})"
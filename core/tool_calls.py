"""
Scientific Tool Call System - Structured execution model

This module provides a lightweight, flexible execution model for scientific operations.
It defines structured tool calls that encapsulate scientific operations with their
parameters, context, and execution tracking in a clean, manageable way.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio
from enum import Enum

from .tool_registry import EpistemyToolRegistry
from .hooks import ScientificProtocolHooks


class ToolCallStatus(Enum):
    """Status of a tool call execution"""
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class ScientificToolCall:
    """
    Structured representation of a scientific operation
    
    Encapsulates all information needed to execute a scientific tool call,
    including parameters, context, validation requirements, and execution tracking.
    Designed to be lightweight and focused on execution rather than complex state management.
    """
    tool_name: str                              # "analyze_image"
    parameters: Dict[str, Any]                  # {"image_path": "/path/to/image.jpg"}
    context: Dict[str, Any] = field(default_factory=dict)  # Previous observations, hypotheses
    validation_rules: List[str] = field(default_factory=list)  # ["safe_microscope_operation"]
    rationale: str = ""                         # Why this tool call is needed
    
    # Execution tracking (optional)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: ToolCallStatus = ToolCallStatus.PENDING
    result: Any = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Metadata
    generator: str = ""                         # What generated this tool call
    priority: float = 1.0                      # For ordering when needed


@dataclass  
class ToolCallResult:
    """Result of executing a tool call"""
    tool_call_id: str
    tool_name: str
    success: bool
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class ScientificToolCallExecutor:
    """
    Stateless execution engine for scientific tool calls
    
    Manages the execution of scientific tool calls with comprehensive validation,
    error handling, and performance tracking. Ensures all operations meet safety
    and quality standards before and after execution.
    """
    
    def __init__(self, tool_registry: EpistemyToolRegistry, hook_system: ScientificProtocolHooks):
        self.tools = tool_registry
        self.hooks = hook_system
        
        # Execution statistics
        self.execution_stats = {
            "total_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "tools_used": {}
        }
    
    async def execute(self, tool_call: ScientificToolCall) -> ToolCallResult:
        """
        Execute a scientific tool call with comprehensive validation
        
        Performs pre-execution validation, executes the tool, and conducts
        post-execution validation to ensure scientific rigor and safety.
        
        Args:
            tool_call: The scientific operation to execute
            
        Returns:
            ToolCallResult containing execution outcome and metadata
        """
        start_time = datetime.now()
        tool_call.status = ToolCallStatus.RUNNING
        tool_call.started_at = start_time
        
        try:
            # Pre-execution validation using hooks
            tool_call_dict = {
                "tool_name": tool_call.tool_name,
                "parameters": tool_call.parameters,
                "context": tool_call.context
            }
            
            self.hooks.pre_tool_execution(tool_call_dict)
            
            # Execute the tool
            result = await self.tools.execute(tool_call.tool_name, tool_call.parameters)
            
            # Post-execution validation using hooks
            self.hooks.post_tool_execution(result, tool_call_dict)
            
            # Update tool call status
            tool_call.status = ToolCallStatus.COMPLETE
            tool_call.result = result
            tool_call.completed_at = datetime.now()
            
            # Update stats
            self._update_execution_stats(tool_call.tool_name, success=True)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return ToolCallResult(
                tool_call_id=tool_call.id,
                tool_name=tool_call.tool_name,
                success=True,
                result=result,
                execution_time=execution_time,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            # Handle failure
            tool_call.status = ToolCallStatus.FAILED
            tool_call.error = str(e)
            tool_call.completed_at = datetime.now()
            
            self._update_execution_stats(tool_call.tool_name, success=False)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return ToolCallResult(
                tool_call_id=tool_call.id,
                tool_name=tool_call.tool_name,
                success=False,
                error=str(e),
                execution_time=execution_time,
                timestamp=datetime.now()
            )
    
    async def execute_batch(self, tool_calls: List[ScientificToolCall]) -> List[ToolCallResult]:
        """Execute multiple tool calls, potentially in parallel"""
        # For now, execute sequentially - could be made parallel later
        results = []
        for tool_call in tool_calls:
            result = await self.execute(tool_call)
            results.append(result)
        return results
    
    async def execute_with_retry(self, tool_call: ScientificToolCall, max_retries: int = 3) -> ToolCallResult:
        """Execute tool call with automatic retry on failure"""
        for attempt in range(max_retries + 1):
            result = await self.execute(tool_call)
            
            if result.success:
                return result
            
            if attempt < max_retries:
                # Wait before retry (exponential backoff)
                wait_time = 2 ** attempt
                await asyncio.sleep(wait_time)
                
                # Reset tool call status for retry
                tool_call.status = ToolCallStatus.PENDING
                tool_call.error = None
                
                print(f"Retrying tool call {tool_call.tool_name} (attempt {attempt + 2}/{max_retries + 1})")
        
        return result
    
    def _update_execution_stats(self, tool_name: str, success: bool):
        """Update execution statistics"""
        self.execution_stats["total_executions"] += 1
        
        if success:
            self.execution_stats["successful_executions"] += 1
        else:
            self.execution_stats["failed_executions"] += 1
        
        if tool_name not in self.execution_stats["tools_used"]:
            self.execution_stats["tools_used"][tool_name] = {"success": 0, "failure": 0}
        
        if success:
            self.execution_stats["tools_used"][tool_name]["success"] += 1
        else:
            self.execution_stats["tools_used"][tool_name]["failure"] += 1
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        return self.execution_stats.copy()


class ToolCallQueue:
    """
    Simple queue for managing tool calls
    Much simpler than the old TaskQueue - focuses on ordering rather than complex dependencies
    """
    
    def __init__(self):
        self.pending_calls: List[ScientificToolCall] = []
        self.running_calls: List[ScientificToolCall] = []
        self.completed_calls: List[ScientificToolCall] = []
        self.failed_calls: List[ScientificToolCall] = []
        
        self._lock = asyncio.Lock()
    
    async def add_tool_call(self, tool_call: ScientificToolCall):
        """Add a tool call to the queue"""
        async with self._lock:
            self.pending_calls.append(tool_call)
            # Sort by priority (higher priority first)
            self.pending_calls.sort(key=lambda tc: tc.priority, reverse=True)
    
    async def add_tool_calls(self, tool_calls: List[ScientificToolCall]):
        """Add multiple tool calls to the queue"""
        async with self._lock:
            self.pending_calls.extend(tool_calls)
            self.pending_calls.sort(key=lambda tc: tc.priority, reverse=True)
    
    async def get_next_tool_call(self) -> Optional[ScientificToolCall]:
        """Get the next tool call to execute"""
        async with self._lock:
            if self.pending_calls:
                tool_call = self.pending_calls.pop(0)
                self.running_calls.append(tool_call)
                return tool_call
            return None
    
    async def mark_completed(self, tool_call: ScientificToolCall):
        """Mark a tool call as completed"""
        async with self._lock:
            if tool_call in self.running_calls:
                self.running_calls.remove(tool_call)
            
            if tool_call.status == ToolCallStatus.COMPLETE:
                self.completed_calls.append(tool_call)
            elif tool_call.status == ToolCallStatus.FAILED:
                self.failed_calls.append(tool_call)
    
    async def get_queue_stats(self) -> Dict[str, int]:
        """Get queue statistics"""
        async with self._lock:
            return {
                "pending": len(self.pending_calls),
                "running": len(self.running_calls),
                "completed": len(self.completed_calls),
                "failed": len(self.failed_calls),
                "total": len(self.pending_calls) + len(self.running_calls) + len(self.completed_calls) + len(self.failed_calls)
            }
    
    async def is_empty(self) -> bool:
        """Check if queue is empty (no pending or running calls)"""
        async with self._lock:
            return len(self.pending_calls) == 0 and len(self.running_calls) == 0


def create_tool_call(tool_name: str, parameters: Dict[str, Any], 
                    rationale: str = "", context: Dict[str, Any] = None,
                    priority: float = 1.0) -> ScientificToolCall:
    """
    Convenience function for creating tool calls
    """
    return ScientificToolCall(
        tool_name=tool_name,
        parameters=parameters,
        rationale=rationale,
        context=context or {},
        priority=priority,
        timestamp=datetime.now()
    )
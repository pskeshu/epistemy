import uuid
import asyncio
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import heapq
from datetime import datetime


class TaskType(Enum):
    ACQUIRE_IMAGE = "acquire_image"
    ANALYZE_IMAGE = "analyze_image"
    MOVE_STAGE = "move_stage"
    FOCUS_ADJUST = "focus_adjust"
    GENERATE_HYPOTHESIS = "generate_hypothesis"
    PLAN_EXPERIMENT = "plan_experiment"
    UPDATE_REFERENCE_MAP = "update_reference_map"
    TRACK_OBJECTS = "track_objects"
    DETECT_ANOMALIES = "detect_anomalies"


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETE = "complete"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: TaskType = TaskType.ACQUIRE_IMAGE
    description: str = ""
    requirements: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    priority: float = 1.0
    generator: str = ""
    rationale: str = ""
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    assigned_agent: Optional[str] = None
    
    def __lt__(self, other):
        return self.priority > other.priority


class TaskQueue:
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.priority_queue: List[Task] = []
        self.dependency_graph: Dict[str, Set[str]] = {}
        self.reverse_dependencies: Dict[str, Set[str]] = {}
        self.completed_tasks: Set[str] = set()
        self.failed_tasks: Set[str] = set()
        self._lock = asyncio.Lock()
    
    async def add_task(self, task: Task):
        async with self._lock:
            self.tasks[task.id] = task
            heapq.heappush(self.priority_queue, task)
            
            self.dependency_graph[task.id] = set(task.dependencies)
            
            for dep_id in task.dependencies:
                if dep_id not in self.reverse_dependencies:
                    self.reverse_dependencies[dep_id] = set()
                self.reverse_dependencies[dep_id].add(task.id)
    
    async def get_next_task(self, agent_capabilities: List[str] = None) -> Optional[Task]:
        async with self._lock:
            available_tasks = []
            
            for task in self.priority_queue:
                if (task.status == TaskStatus.PENDING and 
                    self._are_dependencies_satisfied(task.id) and
                    self._agent_can_execute(task, agent_capabilities)):
                    available_tasks.append(task)
            
            if available_tasks:
                next_task = max(available_tasks, key=lambda t: t.priority)
                next_task.status = TaskStatus.RUNNING
                next_task.started_at = datetime.now()
                return next_task
            
            return None
    
    async def update_task_status(self, task_id: str, status: TaskStatus, result: Any = None):
        async with self._lock:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                task.status = status
                task.result = result
                
                if status == TaskStatus.COMPLETE:
                    task.completed_at = datetime.now()
                    self.completed_tasks.add(task_id)
                elif status == TaskStatus.FAILED:
                    self.failed_tasks.add(task_id)
    
    async def spawn_child_tasks(self, parent_task_id: str, child_tasks: List[Task]):
        async with self._lock:
            for child_task in child_tasks:
                child_task.dependencies.append(parent_task_id)
                child_task.generator = parent_task_id
                await self.add_task(child_task)
    
    def _are_dependencies_satisfied(self, task_id: str) -> bool:
        dependencies = self.dependency_graph.get(task_id, set())
        return all(dep_id in self.completed_tasks for dep_id in dependencies)
    
    def _agent_can_execute(self, task: Task, agent_capabilities: List[str] = None) -> bool:
        if not agent_capabilities:
            return True
        return any(req in agent_capabilities for req in task.requirements)
    
    async def get_pending_tasks(self) -> List[Task]:
        async with self._lock:
            return [task for task in self.tasks.values() if task.status == TaskStatus.PENDING]
    
    async def get_running_tasks(self) -> List[Task]:
        async with self._lock:
            return [task for task in self.tasks.values() if task.status == TaskStatus.RUNNING]
    
    async def get_completed_tasks(self) -> List[Task]:
        async with self._lock:
            return [task for task in self.tasks.values() if task.status == TaskStatus.COMPLETE]
    
    async def get_task_stats(self) -> Dict[str, int]:
        async with self._lock:
            stats = {
                "total": len(self.tasks),
                "pending": len([t for t in self.tasks.values() if t.status == TaskStatus.PENDING]),
                "running": len([t for t in self.tasks.values() if t.status == TaskStatus.RUNNING]),
                "complete": len([t for t in self.tasks.values() if t.status == TaskStatus.COMPLETE]),
                "failed": len([t for t in self.tasks.values() if t.status == TaskStatus.FAILED]),
                "blocked": len([t for t in self.tasks.values() if t.status == TaskStatus.BLOCKED])
            }
            return stats
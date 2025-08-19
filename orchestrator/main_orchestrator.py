import asyncio
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime

from agents.base_agent import Agent
from agents.simple_agents import VisionAgent, ReasoningAgent, HardwareControlAgent
from tasks.task_system import Task, TaskType, TaskStatus, TaskQueue


class EpistemicSeedProcessor:
    @staticmethod
    def parse_research_goal(goal: str) -> Dict[str, Any]:
        goal_lower = goal.lower()
        
        structured_goal = {
            "primary_objective": goal,
            "target_objects": [],
            "processes_of_interest": [],
            "detection_targets": [],
            "analysis_depth": "standard"
        }
        
        if "cell" in goal_lower:
            structured_goal["target_objects"].append("cells")
        if "division" in goal_lower or "mitosis" in goal_lower:
            structured_goal["processes_of_interest"].append("cell_division")
        if "track" in goal_lower:
            structured_goal["processes_of_interest"].append("tracking")
        if "abnormal" in goal_lower or "anomal" in goal_lower:
            structured_goal["detection_targets"].append("abnormalities")
        if "nematode" in goal_lower or "embryo" in goal_lower:
            structured_goal["target_objects"].append("embryo")
            structured_goal["analysis_depth"] = "detailed"
        
        return structured_goal
    
    @staticmethod
    def generate_initial_strategy(structured_goal: Dict[str, Any]) -> List[Task]:
        tasks = []
        
        initial_survey = Task(
            id=str(uuid.uuid4()),
            type=TaskType.ACQUIRE_IMAGE,
            description="Acquire initial survey image of sample",
            requirements=["microscope_control"],
            priority=10.0,
            rationale="Need baseline image to understand sample state",
            parameters={"survey": True, "high_quality": True}
        )
        tasks.append(initial_survey)
        
        if "cells" in structured_goal["target_objects"]:
            cell_analysis = Task(
                id=str(uuid.uuid4()),
                type=TaskType.ANALYZE_IMAGE,
                description="Analyze image for cell detection and characterization",
                requirements=["image_analysis"],
                dependencies=[initial_survey.id],
                priority=9.0,
                rationale="Identify and characterize cellular objects in the field",
                parameters={"focus": "cells", "detailed": structured_goal["analysis_depth"] == "detailed"}
            )
            tasks.append(cell_analysis)
        
        if "abnormalities" in structured_goal["detection_targets"]:
            anomaly_detection = Task(
                id=str(uuid.uuid4()),
                type=TaskType.DETECT_ANOMALIES,
                description="Screen for abnormal patterns or structures",
                requirements=["image_analysis"],
                dependencies=[initial_survey.id],
                priority=8.0,
                rationale="Identify potential abnormalities for further investigation"
            )
            tasks.append(anomaly_detection)
        
        hypothesis_generation = Task(
            id=str(uuid.uuid4()),
            type=TaskType.GENERATE_HYPOTHESIS,
            description="Generate initial hypotheses based on observations",
            requirements=["hypothesis_generation"],
            priority=7.0,
            rationale="Form testable hypotheses about observed phenomena"
        )
        tasks.append(hypothesis_generation)
        
        return tasks
    
    @staticmethod
    def define_success_criteria(structured_goal: Dict[str, Any]) -> Dict[str, Any]:
        criteria = {
            "minimum_images": 5,
            "required_detections": [],
            "analysis_completeness": 0.8,
            "hypothesis_confidence": 0.7
        }
        
        if "cell_division" in structured_goal["processes_of_interest"]:
            criteria["required_detections"].append("division_events")
        if "abnormalities" in structured_goal["detection_targets"]:
            criteria["required_detections"].append("anomalies")
        
        return criteria


class Orchestrator:
    def __init__(self, microscope):
        self.microscope = microscope
        self.task_queue = TaskQueue()
        self.agents: Dict[str, Agent] = {}
        self.investigation_history: List[Dict[str, Any]] = []
        self.running = False
        self.max_iterations = 20
        
        self._initialize_agents()
    
    def _initialize_agents(self):
        self.agents = {
            "vision": VisionAgent(),
            "reasoning": ReasoningAgent(), 
            "hardware": HardwareControlAgent(self.microscope)
        }
        
        print(f"Initialized {len(self.agents)} agents:")
        for name, agent in self.agents.items():
            print(f"  - {name}: {agent.capabilities}")
    
    async def investigate(self, research_goal: str):
        print(f"\n=== Starting Investigation ===")
        print(f"Goal: {research_goal}")
        
        self.running = True
        
        seed_processor = EpistemicSeedProcessor()
        structured_goal = seed_processor.parse_research_goal(research_goal)
        initial_tasks = seed_processor.generate_initial_strategy(structured_goal)
        success_criteria = seed_processor.define_success_criteria(structured_goal)
        
        print(f"Parsed goal: {structured_goal}")
        print(f"Initial strategy: {len(initial_tasks)} tasks")
        
        for task in initial_tasks:
            await self.task_queue.add_task(task)
        
        iteration = 0
        while self.running and iteration < self.max_iterations:
            iteration += 1
            print(f"\n--- Iteration {iteration} ---")
            
            executed_tasks = await self._execute_task_cycle()
            
            if not executed_tasks:
                print("No more tasks to execute, investigation complete.")
                break
            
            await self._generate_follow_up_tasks(executed_tasks)
            
            stats = await self.task_queue.get_task_stats()
            print(f"Task status: {stats}")
            
            if stats["pending"] == 0 and stats["running"] == 0:
                print("All tasks completed, investigation finished.")
                break
        
        self.running = False
        await self._finalize_investigation(success_criteria)
    
    async def _execute_task_cycle(self) -> List[Task]:
        executed_tasks = []
        
        for agent_name, agent in self.agents.items():
            task = await self.task_queue.get_next_task(agent.capabilities)
            
            if task:
                print(f"Assigning task to {agent_name}: {task.description}")
                task.assigned_agent = agent_name
                
                try:
                    result = await agent.execute_task(task)
                    await self.task_queue.update_task_status(task.id, TaskStatus.COMPLETE, result)
                    executed_tasks.append(task)
                    
                    print(f"  Result: {self._summarize_result(result)}")
                    
                except Exception as e:
                    print(f"  Error: {e}")
                    await self.task_queue.update_task_status(task.id, TaskStatus.FAILED, {"error": str(e)})
        
        return executed_tasks
    
    async def _generate_follow_up_tasks(self, completed_tasks: List[Task]):
        new_tasks = []
        
        for task in completed_tasks:
            follow_ups = await self._analyze_task_result(task)
            new_tasks.extend(follow_ups)
        
        for new_task in new_tasks:
            await self.task_queue.add_task(new_task)
            print(f"Generated follow-up task: {new_task.description}")
    
    async def _analyze_task_result(self, task: Task) -> List[Task]:
        follow_up_tasks = []
        result = task.result
        
        if not result or isinstance(result, dict) and result.get("status") == "failed":
            return follow_up_tasks
        
        if task.type == TaskType.ACQUIRE_IMAGE:
            analysis_task = Task(
                id=str(uuid.uuid4()),
                type=TaskType.ANALYZE_IMAGE,
                description=f"Analyze image from {task.description}",
                requirements=["image_analysis"],
                dependencies=[task.id],
                priority=8.0,
                rationale="Analyze newly acquired image for features",
                parameters={"image_data": result}
            )
            follow_up_tasks.append(analysis_task)
        
        elif task.type == TaskType.ANALYZE_IMAGE and isinstance(result, dict):
            cells_detected = result.get("cells_detected", 0) or len(result.get("objects_detected", []))
            anomalies = result.get("anomalies", 0)
            
            if cells_detected > 3:
                if any(obj.get("dividing", False) for obj in result.get("objects_detected", [])):
                    tracking_task = Task(
                        id=str(uuid.uuid4()),
                        type=TaskType.TRACK_OBJECTS,
                        description="Track dividing cells over time",
                        requirements=["image_analysis"],
                        priority=9.0,
                        rationale="Monitor cell division events",
                        parameters={"track_type": "division"}
                    )
                    follow_up_tasks.append(tracking_task)
            
            if anomalies > 0:
                hypothesis_task = Task(
                    id=str(uuid.uuid4()),
                    type=TaskType.GENERATE_HYPOTHESIS,
                    description="Generate hypothesis about detected anomalies",
                    requirements=["hypothesis_generation"],
                    priority=8.0,
                    rationale="Explain observed abnormalities",
                    parameters={"observations": result}
                )
                follow_up_tasks.append(hypothesis_task)
        
        elif task.type == TaskType.GENERATE_HYPOTHESIS:
            if isinstance(result, dict) and "hypotheses" in result:
                for hypothesis in result["hypotheses"]:
                    if hypothesis.get("confidence", 0) > 0.7:
                        experiment_task = Task(
                            id=str(uuid.uuid4()),
                            type=TaskType.PLAN_EXPERIMENT,
                            description=f"Plan experiment to test: {hypothesis.get('hypothesis', 'Unknown')}",
                            requirements=["experiment_planning"],
                            priority=7.0,
                            rationale="Design test for high-confidence hypothesis",
                            parameters={"hypothesis": hypothesis}
                        )
                        follow_up_tasks.append(experiment_task)
        
        return follow_up_tasks
    
    def _summarize_result(self, result: Any) -> str:
        if isinstance(result, dict):
            if "cells_detected" in result:
                return f"Detected {result['cells_detected']} cells"
            elif "objects_detected" in result:
                return f"Found {len(result['objects_detected'])} objects"
            elif "hypothesis" in result:
                return f"Hypothesis: {result['hypothesis'][:50]}..."
            elif "experiment" in result:
                return f"Planned: {result['experiment'].get('type', 'experiment')}"
            elif "success" in result:
                return f"Success: {result['success']}"
            elif "status" in result:
                return f"Status: {result['status']}"
        
        return str(result)[:50] + "..." if len(str(result)) > 50 else str(result)
    
    async def _finalize_investigation(self, success_criteria: Dict[str, Any]):
        completed_tasks = await self.task_queue.get_completed_tasks()
        failed_tasks = [t for t in await self.task_queue.get_pending_tasks() if t.status == TaskStatus.FAILED]
        
        self.investigation_history.append({
            "timestamp": datetime.now(),
            "total_tasks": len(completed_tasks) + len(failed_tasks),
            "completed_tasks": len(completed_tasks),
            "failed_tasks": len(failed_tasks),
            "success_criteria": success_criteria
        })
    
    def generate_report(self):
        print("\n" + "="*50)
        print("INVESTIGATION REPORT")
        print("="*50)
        
        if not self.investigation_history:
            print("No investigation data available.")
            return
        
        latest = self.investigation_history[-1]
        print(f"Investigation completed at: {latest['timestamp']}")
        print(f"Total tasks executed: {latest['total_tasks']}")
        print(f"Successfully completed: {latest['completed_tasks']}")
        print(f"Failed tasks: {latest['failed_tasks']}")
        
        print(f"\nTask completion rate: {latest['completed_tasks']/latest['total_tasks']*100:.1f}%")
        
        print("\nAgent performance:")
        for name, agent in self.agents.items():
            completed = len(getattr(agent, 'completed_tasks', []))
            print(f"  {name}: {completed} tasks completed")
        
        print(f"\nSuccess criteria: {latest['success_criteria']}")
        print("\n" + "="*50)
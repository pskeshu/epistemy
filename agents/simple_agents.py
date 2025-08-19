import uuid
import asyncio
import numpy as np
import cv2
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from .base_agent import Agent, Message
from tasks.task_system import Task, TaskType, TaskStatus, TaskQueue


class SimpleAgent(Agent):
    def __init__(self, name: str, capabilities: List[str] = None):
        super().__init__(name, capabilities)
        self.task_queue: List[Task] = []
        self.completed_tasks: List[Task] = []
        
    def add_task(self, task: Task):
        self.task_queue.append(task)
        print(f"[{self.name}] Added task: {task.description}")
        
    async def execute_next_task(self) -> Optional[Task]:
        if not self.task_queue:
            return None
            
        task = self.task_queue.pop(0)
        task.status = TaskStatus.RUNNING
        print(f"[{self.name}] Executing: {task.description}")
        
        result = await self.execute_task(task)
        task.result = result
        task.status = TaskStatus.COMPLETE
        self.completed_tasks.append(task)
        
        return task
    
    async def handle_message(self, message: Message):
        print(f"[{self.name}] Received message from {message.sender_id}: {message.content}")
    
    async def execute_task(self, task: Task) -> Any:
        await asyncio.sleep(0.1)
        
        if task.type == TaskType.ANALYZE_IMAGE:
            return await self._mock_analyze_image(task)
        elif task.type == TaskType.ACQUIRE_IMAGE:
            return await self._mock_acquire_image(task)
        elif task.type == TaskType.MOVE_STAGE:
            return await self._mock_move_stage(task)
        elif task.type == TaskType.GENERATE_HYPOTHESIS:
            return await self._mock_generate_hypothesis(task)
        elif task.type == TaskType.PLAN_EXPERIMENT:
            return await self._mock_plan_experiment(task)
        else:
            return {"status": "completed", "message": f"Executed {task.type.value}"}
    
    async def _mock_analyze_image(self, task: Task) -> Dict[str, Any]:
        return {
            "cells_detected": np.random.randint(3, 10),
            "anomalies": np.random.randint(0, 3),
            "bright_spots": np.random.randint(1, 5),
            "average_intensity": np.random.uniform(50, 200),
            "regions_of_interest": [
                {"x": np.random.randint(100, 900), "y": np.random.randint(100, 900), "type": "cell"}
                for _ in range(np.random.randint(2, 6))
            ]
        }
    
    async def _mock_acquire_image(self, task: Task) -> Dict[str, Any]:
        return {
            "image": "mock_image_data",
            "timestamp": asyncio.get_event_loop().time(),
            "position": {"x": 0, "y": 0, "z": 0},
            "imaging_params": {"exposure": 100, "magnification": 40}
        }
    
    async def _mock_move_stage(self, task: Task) -> Dict[str, Any]:
        return {
            "success": True,
            "new_position": task.parameters.get("target_position", {"x": 0, "y": 0, "z": 0}),
            "move_time": 0.5
        }
    
    async def _mock_generate_hypothesis(self, task: Task) -> Dict[str, Any]:
        hypotheses = [
            "Cell division event detected in region of interest",
            "Abnormal cell morphology suggests stress response",
            "Bright spots may indicate fluorescent markers",
            "Cell migration pattern suggests chemotaxis",
            "Debris accumulation indicates cell death"
        ]
        return {
            "hypothesis": np.random.choice(hypotheses),
            "confidence": np.random.uniform(0.6, 0.95),
            "supporting_evidence": ["Image analysis results", "Temporal changes", "Spatial patterns"]
        }
    
    async def _mock_plan_experiment(self, task: Task) -> Dict[str, Any]:
        experiments = [
            "Increase imaging frequency in region of interest",
            "Adjust focus to capture cellular details",
            "Move to adjacent field for comparison",
            "Change filter wavelength for better contrast",
            "Track specific cells over time"
        ]
        return {
            "experiment_plan": np.random.choice(experiments),
            "expected_duration": np.random.uniform(10, 60),
            "required_resources": ["microscope", "imaging_software"],
            "success_criteria": "Clear visualization of cellular processes"
        }


class VisionAgent(SimpleAgent):
    def __init__(self):
        super().__init__("VisionAgent", ["image_analysis", "object_detection", "feature_extraction"])
    
    async def execute_task(self, task: Task) -> Any:
        if task.type == TaskType.ANALYZE_IMAGE:
            return await self._analyze_image_detailed(task)
        return await super().execute_task(task)
    
    async def _analyze_image_detailed(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.2)
        
        analysis = {
            "objects_detected": [],
            "image_quality": np.random.uniform(0.7, 1.0),
            "focus_score": np.random.uniform(0.6, 1.0),
            "contrast": np.random.uniform(0.5, 0.9),
            "noise_level": np.random.uniform(0.1, 0.4)
        }
        
        num_objects = np.random.randint(2, 8)
        for i in range(num_objects):
            obj = {
                "id": i,
                "type": np.random.choice(["cell", "debris", "artifact"]),
                "position": {"x": np.random.randint(50, 950), "y": np.random.randint(50, 950)},
                "size": np.random.uniform(10, 50),
                "intensity": np.random.uniform(50, 255),
                "circularity": np.random.uniform(0.6, 1.0),
                "confidence": np.random.uniform(0.7, 0.99)
            }
            
            if obj["type"] == "cell":
                obj["dividing"] = np.random.random() < 0.2
                obj["healthy"] = np.random.random() < 0.8
            
            analysis["objects_detected"].append(obj)
        
        return analysis


class ReasoningAgent(SimpleAgent):
    def __init__(self):
        super().__init__("ReasoningAgent", ["hypothesis_generation", "experiment_planning", "interpretation"])
    
    async def execute_task(self, task: Task) -> Any:
        if task.type == TaskType.GENERATE_HYPOTHESIS:
            return await self._generate_detailed_hypothesis(task)
        elif task.type == TaskType.PLAN_EXPERIMENT:
            return await self._plan_detailed_experiment(task)
        return await super().execute_task(task)
    
    async def _generate_detailed_hypothesis(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.3)
        
        observations = task.parameters.get("observations", {})
        
        hypotheses = []
        if observations.get("cells_detected", 0) > 5:
            hypotheses.append({
                "hypothesis": "High cell density suggests active proliferation",
                "confidence": 0.8,
                "testable_predictions": ["Cell division events should be frequent", "Growth rate should be high"]
            })
        
        if observations.get("anomalies", 0) > 1:
            hypotheses.append({
                "hypothesis": "Environmental stress causing cellular abnormalities",
                "confidence": 0.7,
                "testable_predictions": ["Stress markers should be present", "Cell viability may be reduced"]
            })
        
        if not hypotheses:
            hypotheses.append({
                "hypothesis": "Normal cellular development in progress",
                "confidence": 0.6,
                "testable_predictions": ["Regular division patterns", "Consistent cell morphology"]
            })
        
        return {
            "hypotheses": hypotheses,
            "reasoning": "Based on image analysis and cellular behavior patterns",
            "next_steps": ["Design targeted experiments", "Collect additional data"]
        }
    
    async def _plan_detailed_experiment(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.25)
        
        hypothesis = task.parameters.get("hypothesis", {})
        
        experiment_types = [
            {
                "type": "time_lapse_imaging",
                "description": "Capture images over time to observe dynamics",
                "duration": 30,
                "interval": 2
            },
            {
                "type": "multi_position_survey", 
                "description": "Survey multiple fields for comparison",
                "positions": 9,
                "spacing": 100
            },
            {
                "type": "high_resolution_imaging",
                "description": "Detailed imaging of specific regions",
                "magnification": 100,
                "exposure": 200
            }
        ]
        
        selected_experiment = np.random.choice(experiment_types)
        
        return {
            "experiment": selected_experiment,
            "rationale": f"Testing hypothesis: {hypothesis.get('hypothesis', 'Unknown')}",
            "success_metrics": ["Data quality", "Hypothesis validation", "Statistical significance"],
            "estimated_completion": selected_experiment.get("duration", 20)
        }


class HardwareControlAgent(SimpleAgent):
    def __init__(self, microscope):
        super().__init__("HardwareControlAgent", ["microscope_control", "image_acquisition", "stage_movement"])
        self.microscope = microscope
    
    async def execute_task(self, task: Task) -> Any:
        if task.type == TaskType.ACQUIRE_IMAGE:
            return await self._acquire_real_image(task)
        elif task.type == TaskType.MOVE_STAGE:
            return await self._move_stage_real(task)
        elif task.type == TaskType.FOCUS_ADJUST:
            return await self._adjust_focus(task)
        return await super().execute_task(task)
    
    async def _acquire_real_image(self, task: Task) -> Dict[str, Any]:
        try:
            image = self.microscope.acquire_image()
            position = self.microscope.get_position()
            
            return {
                "image": image,
                "image_shape": image.shape,
                "position": {"x": position.x, "y": position.y, "z": position.z},
                "timestamp": asyncio.get_event_loop().time(),
                "status": "success"
            }
        except Exception as e:
            return {"status": "failed", "error": str(e)}
    
    async def _move_stage_real(self, task: Task) -> Dict[str, Any]:
        target = task.parameters.get("target_position", {})
        
        success = self.microscope.move_stage(
            x=target.get("x"),
            y=target.get("y"), 
            z=target.get("z")
        )
        
        new_position = self.microscope.get_position()
        
        return {
            "success": success,
            "new_position": {"x": new_position.x, "y": new_position.y, "z": new_position.z},
            "target_position": target
        }
    
    async def _adjust_focus(self, task: Task) -> Dict[str, Any]:
        success = self.microscope.auto_focus()
        position = self.microscope.get_position()
        
        return {
            "success": success,
            "focus_position": position.z,
            "focus_method": "auto_focus"
        }
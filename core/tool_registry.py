"""
Tool Registry - Core abstraction for epistemy scientific tools

This module provides stateless, composable tools for scientific microscopy operations.
Each tool encapsulates a specific scientific capability while maintaining independence
and reusability across different investigation contexts.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import asyncio
from datetime import datetime


class EpistemyTool(ABC):
    """Base class for all epistemy tools - stateless and composable"""
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    async def execute(self, parameters: Dict[str, Any]) -> Any:
        """Execute the tool with given parameters"""
        pass
    
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate parameters before execution"""
        return True


class MicroscopeImageTool(EpistemyTool):
    """Tool for acquiring images from microscope"""
    
    def __init__(self, microscope):
        super().__init__("acquire_image")
        self.microscope = microscope
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Acquire image from microscope"""
        try:
            image = self.microscope.acquire_image()
            position = self.microscope.get_position()
            
            return {
                "image": image,
                "image_shape": getattr(image, 'shape', None),
                "position": {"x": position.x, "y": position.y, "z": position.z},
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            }
        except Exception as e:
            return {"status": "failed", "error": str(e)}


class ComputerVisionTool(EpistemyTool):
    """Tool for image analysis and computer vision"""
    
    def __init__(self):
        super().__init__("analyze_image")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze image for cellular features"""
        await asyncio.sleep(0.2)  # Mock processing time
        
        import numpy as np
        
        analysis = {
            "objects_detected": [],
            "image_quality": np.random.uniform(0.7, 1.0),
            "focus_score": np.random.uniform(0.6, 1.0),
            "contrast": np.random.uniform(0.5, 0.9),
            "noise_level": np.random.uniform(0.1, 0.4),
            "timestamp": datetime.now().isoformat()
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


class ScientificReasoningTool(EpistemyTool):
    """Tool for generating scientific hypotheses and reasoning"""
    
    def __init__(self, llm_reasoner=None):
        super().__init__("reason_about_observation")
        self.llm_reasoner = llm_reasoner
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate scientific reasoning about observations"""
        await asyncio.sleep(0.3)
        
        observations = parameters.get("observations", {})
        
        import numpy as np
        
        # Handle both string indicators and actual observation dictionaries
        if isinstance(observations, str):
            # String indicator - generate generic hypotheses
            hypotheses = [{
                "hypothesis": "Initial cellular assessment reveals normal development patterns",
                "confidence": 0.7,
                "testable_predictions": ["Cell division timing should be regular", "Cell morphology should be consistent"],
                "falsifiable": True
            }]
        else:
            # Actual observation dictionary
            hypotheses = []
            cells_detected = observations.get("cells_detected", 0)
            if isinstance(observations.get("objects_detected"), list):
                cells_detected = len([obj for obj in observations["objects_detected"] if obj.get("type") == "cell"])
            
            if cells_detected > 5:
                hypotheses.append({
                    "hypothesis": "High cell density suggests active proliferation",
                    "confidence": 0.8,
                    "testable_predictions": ["Cell division events should be frequent", "Growth rate should be high"],
                    "falsifiable": True
                })
            
            anomalies = observations.get("anomalies", 0)
            if anomalies > 1:
                hypotheses.append({
                    "hypothesis": "Environmental stress causing cellular abnormalities", 
                    "confidence": 0.7,
                    "testable_predictions": ["Stress markers should be present", "Cell viability may be reduced"],
                    "falsifiable": True
                })
            
            if not hypotheses:
                hypotheses.append({
                    "hypothesis": "Normal cellular development in progress",
                    "confidence": 0.6,
                    "testable_predictions": ["Regular division patterns", "Consistent cell morphology"],
                    "falsifiable": True
                })
        
        return {
            "hypotheses": hypotheses,
            "reasoning": "Based on image analysis and cellular behavior patterns",
            "next_steps": ["Design targeted experiments", "Collect additional data"],
            "timestamp": datetime.now().isoformat()
        }


class ExperimentPlannerTool(EpistemyTool):
    """Tool for planning follow-up experiments"""
    
    def __init__(self):
        super().__init__("plan_experiment")
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Plan experiment based on hypothesis"""
        await asyncio.sleep(0.25)
        
        hypothesis = parameters.get("hypothesis", {})
        
        import numpy as np
        
        experiment_types = [
            {
                "type": "time_lapse_imaging",
                "description": "Capture images over time to observe dynamics",
                "duration": 30,
                "interval": 2,
                "testable": True
            },
            {
                "type": "multi_position_survey",
                "description": "Survey multiple fields for comparison", 
                "positions": 9,
                "spacing": 100,
                "testable": True
            },
            {
                "type": "high_resolution_imaging",
                "description": "Detailed imaging of specific regions",
                "magnification": 100,
                "exposure": 200,
                "testable": True
            }
        ]
        
        selected_experiment = np.random.choice(experiment_types)
        
        return {
            "experiment": selected_experiment,
            "rationale": f"Testing hypothesis: {hypothesis.get('hypothesis', 'Unknown')}",
            "success_metrics": ["Data quality", "Hypothesis validation", "Statistical significance"],
            "estimated_completion": selected_experiment.get("duration", 20),
            "timestamp": datetime.now().isoformat()
        }


class HardwareControlTool(EpistemyTool):
    """Tool for controlling microscope hardware"""
    
    def __init__(self, microscope):
        super().__init__("control_hardware")
        self.microscope = microscope
    
    async def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Control microscope hardware (stage movement, focus, etc.)"""
        operation = parameters.get("operation", "move_stage")
        
        if operation == "move_stage":
            target = parameters.get("target_position", {})
            success = self.microscope.move_stage(
                x=target.get("x"),
                y=target.get("y"),
                z=target.get("z")
            )
            new_position = self.microscope.get_position()
            
            return {
                "success": success,
                "operation": "move_stage",
                "new_position": {"x": new_position.x, "y": new_position.y, "z": new_position.z},
                "target_position": target,
                "timestamp": datetime.now().isoformat()
            }
        
        elif operation == "auto_focus":
            success = self.microscope.auto_focus()
            position = self.microscope.get_position()
            
            return {
                "success": success,
                "operation": "auto_focus",
                "focus_position": position.z,
                "timestamp": datetime.now().isoformat()
            }
        
        else:
            return {"status": "failed", "error": f"Unknown operation: {operation}"}


class EpistemyToolRegistry:
    """
    Registry for all epistemy scientific tools
    
    Provides centralized access to stateless, composable scientific tools for
    microscopy operations. Each tool is independent and can be combined with
    others to create complex investigation workflows.
    """
    
    def __init__(self, microscope, llm_reasoner=None):
        self.tools = {
            "acquire_image": MicroscopeImageTool(microscope),
            "analyze_image": ComputerVisionTool(),
            "reason_about_observation": ScientificReasoningTool(llm_reasoner),
            "plan_experiment": ExperimentPlannerTool(),
            "control_hardware": HardwareControlTool(microscope)
        }
        
        # Tool metadata for dynamic discovery
        self.tool_metadata = {
            "acquire_image": {
                "description": "Acquire image from microscope",
                "parameters": ["position", "exposure", "magnification"],
                "returns": ["image", "position", "timestamp"]
            },
            "analyze_image": {
                "description": "Analyze image for cellular features",
                "parameters": ["image_data", "focus", "detailed"],
                "returns": ["objects_detected", "image_quality", "focus_score"]
            },
            "reason_about_observation": {
                "description": "Generate scientific hypotheses from observations",
                "parameters": ["observations", "context"],
                "returns": ["hypotheses", "reasoning", "next_steps"]
            },
            "plan_experiment": {
                "description": "Plan follow-up experiments",
                "parameters": ["hypothesis", "constraints"],
                "returns": ["experiment", "rationale", "success_metrics"]
            },
            "control_hardware": {
                "description": "Control microscope hardware",
                "parameters": ["operation", "target_position"],
                "returns": ["success", "new_position", "operation"]
            }
        }
    
    async def execute(self, tool_name: str, parameters: Dict[str, Any]) -> Any:
        """
        Execute a tool with the given parameters
        
        Each execution is stateless and independent, allowing for composable
        scientific operations that can be combined in flexible ways.
        
        Args:
            tool_name: Name of the tool to execute
            parameters: Tool-specific parameters
            
        Returns:
            Tool execution result
            
        Raises:
            ValueError: If tool_name is not recognized or parameters are invalid
        """
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}")
        
        tool = self.tools[tool_name]
        
        # Validate parameters
        if not tool.validate_parameters(parameters):
            raise ValueError(f"Invalid parameters for tool {tool_name}")
        
        # Execute tool
        return await tool.execute(parameters)
    
    def get_available_tools(self) -> Dict[str, Dict[str, Any]]:
        """Get metadata for all available tools"""
        return self.tool_metadata
    
    def get_tool(self, tool_name: str) -> Optional[EpistemyTool]:
        """Get specific tool instance"""
        return self.tools.get(tool_name)
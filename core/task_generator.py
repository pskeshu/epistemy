"""
Contextual Task Generator - Intelligent task generation system

This module provides dynamic, context-aware task generation for scientific investigations.
It converts natural language research goals into structured tool calls and adapts
investigation strategies based on observed results and changing contexts.
"""

from typing import List, Dict, Any, Optional
import json
from datetime import datetime


class MockLLMReasoner:
    """
    Mock LLM reasoner for demonstration purposes
    In production, this would integrate with a real LLM API
    """
    
    async def reason(self, prompt: str) -> str:
        """Mock reasoning - returns structured tool calls based on prompt analysis"""
        
        # Simple keyword-based mock reasoning
        prompt_lower = prompt.lower()
        
        if "research goal" in prompt_lower and "generate" in prompt_lower:
            return self._generate_initial_investigation_plan(prompt)
        elif "observation" in prompt_lower and "follow-up" in prompt_lower:
            return self._generate_follow_up_tasks(prompt)
        else:
            return self._generate_default_response(prompt)
    
    def _generate_initial_investigation_plan(self, prompt: str) -> str:
        """Generate initial investigation plan"""
        return """
        Based on the research goal, here is a structured investigation plan:
        
        [
          {
            "tool_name": "acquire_image",
            "parameters": {
              "survey": true,
              "high_quality": true,
              "exposure": 100
            },
            "rationale": "Need baseline image to understand sample state"
          },
          {
            "tool_name": "analyze_image", 
            "parameters": {
              "focus": "cells",
              "detailed": true
            },
            "rationale": "Identify and characterize cellular objects in the field"
          },
          {
            "tool_name": "reason_about_observation",
            "parameters": {
              "observations": "image_analysis_completed",
              "context": "initial_survey"
            },
            "rationale": "Generate initial hypotheses from baseline observations"
          }
        ]
        """
    
    def _generate_follow_up_tasks(self, prompt: str) -> str:
        """Generate follow-up tasks based on observations"""
        if "objects_detected" in prompt.lower():
            return """
            [
              {
                "tool_name": "reason_about_observation",
                "parameters": {
                  "observations": "image_analysis_completed"
                },
                "rationale": "Generate hypotheses based on image analysis results"
              }
            ]
            """
        elif "hypothesis" in prompt.lower():
            return """
            [
              {
                "tool_name": "plan_experiment",
                "parameters": {
                  "hypothesis": {
                    "hypothesis": "Cells show normal development patterns",
                    "testable_predictions": ["Cell division timing should be regular", "Cell morphology should be consistent"]
                  }
                },
                "rationale": "Design follow-up experiment based on hypothesis"
              }
            ]
            """
        else:
            return """
            [
              {
                "tool_name": "acquire_image",
                "parameters": {
                  "exposure": 150
                },
                "rationale": "Acquire additional image for comparison"
              }
            ]
            """
    
    def _generate_default_response(self, prompt: str) -> str:
        """Default response for unrecognized prompts"""
        return """
        [
          {
            "tool_name": "acquire_image",
            "parameters": {},
            "rationale": "Continue data collection"
          }
        ]
        """


class ContextualTaskGenerator:
    """
    Intelligent task generator for scientific investigations
    
    Converts natural language research goals into structured, executable tool calls
    and dynamically adapts investigation strategies based on experimental results
    and changing scientific contexts.
    """
    
    def __init__(self, llm_reasoner=None):
        self.reasoner = llm_reasoner or MockLLMReasoner()
        self.available_tools = [
            "acquire_image",
            "analyze_image", 
            "reason_about_observation",
            "plan_experiment",
            "control_hardware"
        ]
    
    async def generate_tasks_from_goal(self, goal: str) -> List[Dict[str, Any]]:
        """
        Convert research goal into actionable tool calls
        
        Takes a natural language research goal and generates a structured
        investigation plan as a sequence of executable tool calls.
        
        Args:
            goal: Natural language research objective
            
        Returns:
            List of structured tool calls to execute the investigation
        """
        
        prompt = f"""
        Research Goal: {goal}
        
        Generate a structured investigation plan as a sequence of tool calls.
        Available tools: {', '.join(self.available_tools)}
        
        For each step, specify:
        - tool_name: which tool to use
        - parameters: tool-specific parameters
        - rationale: why this step is needed
        
        Return as JSON array of tool calls.
        """
        
        reasoning_result = await self.reasoner.reason(prompt)
        return self.parse_tool_calls_from_reasoning(reasoning_result)
    
    async def generate_tasks_from_observation(self, 
                                            observation: Dict[str, Any], 
                                            context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Dynamic follow-up task generation based on observations
        This is where the system becomes truly adaptive
        """
        
        # Extract key information from observation
        observation_summary = self._summarize_observation(observation)
        context_summary = self._summarize_context(context)
        
        prompt = f"""
        Observation: {observation_summary}
        Investigation Context: {context_summary}
        
        Based on this observation, what should we do next?
        Available tools: {', '.join(self.available_tools)}
        
        Generate follow-up tool calls to continue the investigation.
        Consider:
        - Interesting findings that need deeper investigation
        - Hypotheses that need testing
        - Additional data that should be collected
        - Experimental validation needed
        
        Return as JSON array of tool calls.
        """
        
        reasoning_result = await self.reasoner.reason(prompt)
        parsed_calls = self.parse_tool_calls_from_reasoning(reasoning_result)
        
        # Enrich tool calls with actual observation data
        for call in parsed_calls:
            if call["tool_name"] == "reason_about_observation":
                # Pass the actual observation data
                call["parameters"]["observations"] = observation
        
        return parsed_calls
    
    async def generate_tasks_from_failure(self,
                                        failed_task: Dict[str, Any],
                                        error: str,
                                        context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate recovery tasks when something fails
        """
        
        prompt = f"""
        Failed Task: {failed_task}
        Error: {error}
        Context: {self._summarize_context(context)}
        
        The above task failed. What should we do to recover or work around this failure?
        Available tools: {', '.join(self.available_tools)}
        
        Generate recovery tool calls.
        Consider:
        - Alternative approaches to achieve the same goal
        - Diagnostic steps to understand the failure
        - Simplified versions of the failed task
        
        Return as JSON array of tool calls.
        """
        
        reasoning_result = await self.reasoner.reason(prompt)
        return self.parse_tool_calls_from_reasoning(reasoning_result)
    
    def parse_tool_calls_from_reasoning(self, reasoning_result: str) -> List[Dict[str, Any]]:
        """
        Parse LLM reasoning result into structured tool calls
        This handles the natural language → structured data conversion
        """
        try:
            # Try to extract JSON from the reasoning result
            start_idx = reasoning_result.find('[')
            end_idx = reasoning_result.rfind(']') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = reasoning_result[start_idx:end_idx]
                tool_calls = json.loads(json_str)
                
                # Validate and enrich tool calls
                validated_calls = []
                for call in tool_calls:
                    if self._validate_tool_call(call):
                        # Add metadata
                        call['generated_at'] = datetime.now().isoformat()
                        call['generator'] = 'contextual_task_generator'
                        validated_calls.append(call)
                
                return validated_calls
            
        except (json.JSONDecodeError, KeyError, IndexError) as e:
            print(f"Failed to parse tool calls from reasoning: {e}")
            print(f"Raw reasoning result: {reasoning_result}")
        
        # Fallback: generate default task
        return [{
            "tool_name": "acquire_image",
            "parameters": {},
            "rationale": "Default task generation due to parsing failure",
            "generated_at": datetime.now().isoformat(),
            "generator": "fallback"
        }]
    
    def _validate_tool_call(self, tool_call: Dict[str, Any]) -> bool:
        """Validate that a tool call has the required structure"""
        required_fields = ['tool_name', 'parameters', 'rationale']
        
        for field in required_fields:
            if field not in tool_call:
                print(f"Missing required field '{field}' in tool call")
                return False
        
        if tool_call['tool_name'] not in self.available_tools:
            print(f"Unknown tool: {tool_call['tool_name']}")
            return False
        
        return True
    
    def _summarize_observation(self, observation: Dict[str, Any]) -> str:
        """Create a concise summary of an observation for LLM reasoning"""
        summary_parts = []
        
        if isinstance(observation, dict):
            # Image analysis results
            if "objects_detected" in observation:
                objects = observation["objects_detected"]
                cell_count = len([obj for obj in objects if obj.get("type") == "cell"])
                if cell_count > 0:
                    summary_parts.append(f"{cell_count} cells detected")
                
                dividing_cells = [obj for obj in objects if obj.get("dividing")]
                if dividing_cells:
                    summary_parts.append(f"{len(dividing_cells)} cells appear to be dividing")
            
            # Other observation types
            if "hypothesis" in observation:
                summary_parts.append(f"Hypothesis: {observation['hypothesis']}")
            
            if "experiment" in observation:
                exp = observation["experiment"]
                summary_parts.append(f"Planned experiment: {exp.get('type', 'unknown')}")
            
            # Image quality metrics
            if "focus_score" in observation:
                focus = observation["focus_score"]
                summary_parts.append(f"Focus quality: {'good' if focus > 0.8 else 'poor'}")
        
        return "; ".join(summary_parts) if summary_parts else str(observation)[:100]
    
    def _summarize_context(self, context: Dict[str, Any]) -> str:
        """Create a concise summary of investigation context"""
        summary_parts = []
        
        if "goal" in context:
            summary_parts.append(f"Goal: {context['goal']}")
        
        if "observations" in context:
            obs_count = len(context["observations"])
            summary_parts.append(f"{obs_count} observations made")
        
        if "hypotheses" in context:
            hyp_count = len(context["hypotheses"])
            summary_parts.append(f"{hyp_count} hypotheses generated")
        
        if "current_focus" in context and context["current_focus"]:
            summary_parts.append(f"Current focus: {context['current_focus']}")
        
        return "; ".join(summary_parts) if summary_parts else "No context available"
    
    def set_reasoner(self, reasoner):
        """Set a different LLM reasoner (for real LLM integration)"""
        self.reasoner = reasoner
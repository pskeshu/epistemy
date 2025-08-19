"""
Epistemic Investigation Orchestrator

This module provides the main orchestration system for scientific investigations.
It coordinates tool execution, manages investigation context, and adapts research
strategies based on experimental results and scientific objectives.
"""

from typing import Dict, Any, List, Optional
import asyncio
from datetime import datetime

from .tool_registry import EpistemyToolRegistry
from .hooks import ScientificProtocolHooks  
from .tool_calls import ScientificToolCallExecutor, ToolCallQueue, ScientificToolCall, create_tool_call
from .task_generator import ContextualTaskGenerator


class EpistemicOrchestrator:
    """
    Main orchestrator for scientific investigations
    
    Coordinates the execution of scientific investigations by:
    1. Managing stateless, composable scientific tools
    2. Using intelligent task generation for adaptive strategies  
    3. Providing comprehensive validation and safety systems
    4. Maintaining investigation context for informed decision-making
    
    The orchestrator follows a flexible architecture that can adapt to
    unexpected discoveries and generate novel experimental approaches.
    """
    
    def __init__(self, microscope, llm_reasoner=None):
        # Core components
        self.tool_registry = EpistemyToolRegistry(microscope, llm_reasoner)
        self.hook_system = ScientificProtocolHooks()
        self.executor = ScientificToolCallExecutor(self.tool_registry, self.hook_system)
        self.task_generator = ContextualTaskGenerator(llm_reasoner)
        self.tool_queue = ToolCallQueue()
        
        # Investigation state (minimal, context-focused)
        self.investigation_context = {
            "goal": "",
            "observations": [],
            "hypotheses": [],
            "current_focus": None,
            "start_time": None,
            "tool_call_history": []
        }
        
        # Configuration
        self.max_iterations = 50
        self.max_execution_time = 300  # 5 minutes
        self.running = False
        
        print(f"Initialized EpistemicOrchestrator with {len(self.tool_registry.tools)} tools")
        print(f"Available tools: {list(self.tool_registry.tools.keys())}")
    
    async def investigate(self, research_goal: str):
        """
        Main investigation loop - much simpler than the old version
        """
        print(f"\n=== Starting Investigation ===")
        print(f"Goal: {research_goal}")
        
        self.running = True
        self.investigation_context["goal"] = research_goal
        self.investigation_context["start_time"] = datetime.now()
        
        try:
            # Generate initial tool calls from goal
            print("Generating initial investigation plan...")
            initial_calls = await self.task_generator.generate_tasks_from_goal(research_goal)
            
            # Convert to ScientificToolCall objects
            tool_calls = []
            for call_dict in initial_calls:
                tool_call = create_tool_call(
                    tool_name=call_dict["tool_name"],
                    parameters=call_dict["parameters"], 
                    rationale=call_dict["rationale"],
                    context=self.investigation_context,
                    priority=call_dict.get("priority", 1.0)
                )
                tool_calls.append(tool_call)
            
            await self.tool_queue.add_tool_calls(tool_calls)
            print(f"Queued {len(tool_calls)} initial tool calls")
            
            # Execute investigation loop
            iteration = 0
            while self.running and iteration < self.max_iterations:
                iteration += 1
                print(f"\n--- Investigation Iteration {iteration} ---")
                
                # Check if we should continue
                if await self._should_stop_investigation():
                    print("Investigation completion criteria met")
                    break
                
                # Execute next batch of tool calls
                executed_results = await self._execute_tool_call_batch()
                
                if not executed_results:
                    print("No more tool calls to execute")
                    break
                
                # Update investigation context with results
                self._update_investigation_context(executed_results)
                
                # Generate follow-up tool calls based on results
                await self._generate_follow_up_tool_calls(executed_results)
                
                # Print progress
                stats = await self.tool_queue.get_queue_stats()
                print(f"Queue status: {stats}")
                
                # Safety check for execution time
                if self._execution_time_exceeded():
                    print(f"Maximum execution time ({self.max_execution_time}s) exceeded")
                    break
            
            self.running = False
            print(f"\nInvestigation completed after {iteration} iterations")
            
        except Exception as e:
            print(f"Investigation failed with error: {e}")
            import traceback
            traceback.print_exc()
            self.running = False
        
        # Generate final report
        self.generate_investigation_report()
    
    async def _execute_tool_call_batch(self) -> List[Dict[str, Any]]:
        """
        Execute the next batch of tool calls
        For now, execute one at a time - could be made parallel later
        """
        executed_results = []
        
        # Execute one tool call
        tool_call = await self.tool_queue.get_next_tool_call()
        
        if tool_call:
            print(f"Executing: {tool_call.tool_name} - {tool_call.rationale}")
            
            # Execute the tool call
            result = await self.executor.execute(tool_call)
            
            # Mark as completed in queue
            await self.tool_queue.mark_completed(tool_call)
            
            # Store result
            result_dict = {
                "tool_call": tool_call,
                "result": result,
                "success": result.success
            }
            executed_results.append(result_dict)
            
            # Add to history
            self.investigation_context["tool_call_history"].append(result_dict)
            
            # Print result summary
            if result.success:
                print(f"  Success: {self._summarize_tool_result(result.result)}")
            else:
                print(f"  Failed: {result.error}")
        
        return executed_results
    
    async def _generate_follow_up_tool_calls(self, executed_results: List[Dict[str, Any]]):
        """
        Generate follow-up tool calls based on execution results
        This is where the adaptive behavior comes from
        """
        new_tool_calls = []
        
        for result_dict in executed_results:
            if not result_dict["success"]:
                # Handle failures
                tool_call = result_dict["tool_call"]
                error = result_dict["result"].error
                
                try:
                    recovery_calls = await self.task_generator.generate_tasks_from_failure(
                        failed_task={
                            "tool_name": tool_call.tool_name,
                            "parameters": tool_call.parameters,
                            "rationale": tool_call.rationale
                        },
                        error=error,
                        context=self.investigation_context
                    )
                    
                    for call_dict in recovery_calls:
                        recovery_tool_call = create_tool_call(
                            tool_name=call_dict["tool_name"],
                            parameters=call_dict["parameters"],
                            rationale=f"Recovery: {call_dict['rationale']}",
                            context=self.investigation_context,
                            priority=call_dict.get("priority", 0.5)  # Lower priority for recovery
                        )
                        new_tool_calls.append(recovery_tool_call)
                    
                except Exception as e:
                    print(f"Failed to generate recovery tasks: {e}")
            else:
                # Handle successful results - generate follow-ups
                tool_call = result_dict["tool_call"]
                observation = result_dict["result"].result
                
                try:
                    # Update context before generating follow-ups
                    self._update_context_with_result(tool_call, observation)
                    
                    follow_up_calls = await self.task_generator.generate_tasks_from_observation(
                        observation=observation,
                        context=self.investigation_context
                    )
                    
                    for call_dict in follow_up_calls:
                        follow_up_tool_call = create_tool_call(
                            tool_name=call_dict["tool_name"],
                            parameters=call_dict["parameters"],
                            rationale=call_dict["rationale"],
                            context=self.investigation_context,
                            priority=call_dict.get("priority", 1.0)
                        )
                        new_tool_calls.append(follow_up_tool_call)
                
                except Exception as e:
                    print(f"Failed to generate follow-up tasks: {e}")
        
        # Add new tool calls to queue
        if new_tool_calls:
            await self.tool_queue.add_tool_calls(new_tool_calls)
            print(f"Generated {len(new_tool_calls)} follow-up tool calls")
    
    def _update_investigation_context(self, executed_results: List[Dict[str, Any]]):
        """
        Update investigation context with new results
        Keep this minimal - only essential information for decision making
        """
        for result_dict in executed_results:
            if result_dict["success"]:
                tool_call = result_dict["tool_call"]
                result_data = result_dict["result"].result
                self._update_context_with_result(tool_call, result_data)
    
    def _update_context_with_result(self, tool_call, result_data):
        """Helper to update context with a single result"""
        # Update context based on tool type
        if tool_call.tool_name == "analyze_image":
            self.investigation_context["observations"].append({
                "type": "image_analysis",
                "data": result_data,
                "timestamp": datetime.now().isoformat()
            })
        
        elif tool_call.tool_name == "reason_about_observation":
            hypotheses = result_data.get("hypotheses", [])
            self.investigation_context["hypotheses"].extend(hypotheses)
        
        elif tool_call.tool_name == "plan_experiment":
            # Update current focus
            experiment = result_data.get("experiment", {})
            self.investigation_context["current_focus"] = experiment.get("type", "unknown")
    
    async def _should_stop_investigation(self) -> bool:
        """
        Determine if investigation should stop
        Much simpler than old success criteria system
        """
        # Stop if queue is empty
        if await self.tool_queue.is_empty():
            return True
        
        # Stop if we have gathered sufficient information
        context = self.investigation_context
        
        # Basic completeness check
        has_observations = len(context.get("observations", [])) >= 2
        has_hypotheses = len(context.get("hypotheses", [])) >= 1
        has_experiments = context.get("current_focus") is not None
        
        # Stop if we have a complete cycle of scientific investigation
        if has_observations and has_hypotheses and has_experiments:
            return True
        
        # Stop if too many failures without progress
        exec_stats = self.executor.get_execution_stats()
        if exec_stats["failed_executions"] > exec_stats["successful_executions"] * 2:
            print("Too many failures - stopping investigation")
            return True
        
        return False
    
    def _execution_time_exceeded(self) -> bool:
        """Check if maximum execution time has been exceeded"""
        if not self.investigation_context["start_time"]:
            return False
        
        elapsed = (datetime.now() - self.investigation_context["start_time"]).total_seconds()
        return elapsed > self.max_execution_time
    
    def _summarize_tool_result(self, result: Any) -> str:
        """Create a concise summary of tool execution result"""
        if isinstance(result, dict):
            if "objects_detected" in result:
                return f"Found {len(result['objects_detected'])} objects"
            elif "hypotheses" in result:
                return f"Generated {len(result['hypotheses'])} hypotheses"
            elif "experiment" in result:
                exp_type = result["experiment"].get("type", "unknown")
                return f"Planned {exp_type} experiment"
            elif "success" in result:
                return f"Operation {'succeeded' if result['success'] else 'failed'}"
            elif "status" in result:
                return f"Status: {result['status']}"
        
        return str(result)[:50] + ("..." if len(str(result)) > 50 else "")
    
    def generate_investigation_report(self):
        """
        Generate final investigation report
        Much simpler than the old system
        """
        print("\n" + "="*60)
        print("EPISTEMIC INVESTIGATION REPORT")
        print("="*60)
        
        context = self.investigation_context
        
        print(f"Research Goal: {context['goal']}")
        if context.get('start_time'):
            duration = (datetime.now() - context['start_time']).total_seconds()
            print(f"Investigation Duration: {duration:.1f} seconds")
        
        print(f"\nData Collection:")
        print(f"  Observations made: {len(context.get('observations', []))}")
        print(f"  Hypotheses generated: {len(context.get('hypotheses', []))}")
        print(f"  Tool calls executed: {len(context.get('tool_call_history', []))}")
        
        # Tool usage statistics
        exec_stats = self.executor.get_execution_stats()
        print(f"\nExecution Statistics:")
        print(f"  Total executions: {exec_stats['total_executions']}")
        print(f"  Successful: {exec_stats['successful_executions']}")
        print(f"  Failed: {exec_stats['failed_executions']}")
        
        success_rate = 0
        if exec_stats['total_executions'] > 0:
            success_rate = exec_stats['successful_executions'] / exec_stats['total_executions'] * 100
        print(f"  Success rate: {success_rate:.1f}%")
        
        # Tool breakdown
        print(f"\nTool Usage:")
        for tool_name, stats in exec_stats['tools_used'].items():
            total_uses = stats['success'] + stats['failure']
            print(f"  {tool_name}: {total_uses} uses ({stats['success']} successful)")
        
        # Hypotheses summary
        hypotheses = context.get('hypotheses', [])
        if hypotheses:
            print(f"\nGenerated Hypotheses:")
            for i, hypothesis in enumerate(hypotheses[:3], 1):  # Show top 3
                h_text = hypothesis.get('hypothesis', 'Unknown')
                confidence = hypothesis.get('confidence', 0)
                print(f"  {i}. {h_text} (confidence: {confidence:.2f})")
        
        # Current focus
        if context.get('current_focus'):
            print(f"\nCurrent Research Focus: {context['current_focus']}")
        
        print("\n" + "="*60)
    
    def add_custom_hook(self, hook_func, hook_type="pre"):
        """Add custom validation or processing hook"""
        if hook_type == "pre":
            self.hook_system.add_pre_tool_handler(hook_func)
        elif hook_type == "post":
            self.hook_system.add_post_tool_handler(hook_func)
    
    def get_investigation_context(self) -> Dict[str, Any]:
        """Get current investigation context"""
        return self.investigation_context.copy()
    
    async def pause_investigation(self):
        """Pause the investigation"""
        self.running = False
        print("Investigation paused")
    
    async def resume_investigation(self):
        """Resume a paused investigation"""
        if not self.running and not await self.tool_queue.is_empty():
            self.running = True
            print("Investigation resumed")
            # Continue where we left off
            # Implementation would depend on how we want to handle resume
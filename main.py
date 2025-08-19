"""
Epistemy Scientific Investigation System

This module demonstrates the epistemy system for automated scientific investigations
using microscopy. It showcases intelligent task generation, tool-based execution,
and adaptive investigation strategies.
"""

import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.orchestrator import EpistemicOrchestrator
from microscope.simple_mock_microscope import SimpleMockMicroscope as MockMicroscope


async def main():
    print("Epistemy - Scientific Investigation System")
    print("="*50)
    
    # Initialize microscope
    microscope = MockMicroscope()
    print(f"Initializing mock microscope... Connected: {microscope.connect()}")
    
    # Create the new orchestrator
    orchestrator = EpistemicOrchestrator(microscope)
    
    # Test research goals
    test_goals = [
        "Track cell divisions in nematode embryo and identify any abnormal patterns",
        "Analyze cellular morphology and detect stress indicators",
        "Investigate microbial behavior under varying conditions"
    ]
    
    # Let user choose goal or use default
    print(f"\nAvailable research goals:")
    for i, goal in enumerate(test_goals, 1):
        print(f"  {i}. {goal}")
    
    try:
        choice = input(f"\nSelect goal (1-{len(test_goals)}) or press Enter for default: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(test_goals):
            research_goal = test_goals[int(choice) - 1]
        else:
            research_goal = test_goals[0]  # Default
    except (EOFError, KeyboardInterrupt):
        research_goal = test_goals[0]
    
    print(f"\nSelected Research Goal: {research_goal}")
    
    try:
        # Run investigation
        await orchestrator.investigate(research_goal)
        
        # Show final context
        context = orchestrator.get_investigation_context()
        print(f"\nFinal Investigation Context:")
        print(f"  Observations: {len(context.get('observations', []))}")
        print(f"  Hypotheses: {len(context.get('hypotheses', []))}")
        
    except KeyboardInterrupt:
        print("\nInvestigation interrupted by user.")
        await orchestrator.pause_investigation()
    except Exception as e:
        print(f"\nError during investigation: {e}")
        import traceback
        traceback.print_exc()
    finally:
        microscope.disconnect()
        print("\nMicroscope disconnected.")


async def demo_tool_registry():
    """Demonstrate the tool registry in isolation"""
    print("\n" + "="*50)
    print("TOOL REGISTRY DEMONSTRATION")
    print("="*50)
    
    microscope = MockMicroscope()
    microscope.connect()
    
    from core.tool_registry import EpistemyToolRegistry
    
    registry = EpistemyToolRegistry(microscope)
    
    print("Available tools:")
    tools = registry.get_available_tools()
    for tool_name, metadata in tools.items():
        print(f"  {tool_name}: {metadata['description']}")
    
    # Test each tool
    test_cases = [
        ("acquire_image", {"exposure": 100}),
        ("analyze_image", {"detailed": True}),
        ("reason_about_observation", {"observations": {"cells_detected": 5}}),
        ("plan_experiment", {"hypothesis": {"hypothesis": "Test hypothesis", "testable_predictions": ["prediction1"]}}),
        ("control_hardware", {"operation": "move_stage", "target_position": {"x": 10, "y": 20}})
    ]
    
    print("\nTesting tools:")
    for tool_name, params in test_cases:
        try:
            print(f"\n  Testing {tool_name}...")
            result = await registry.execute(tool_name, params)
            print(f"    Success: {type(result).__name__} result")
        except Exception as e:
            print(f"    Failed: {e}")
    
    microscope.disconnect()


async def demo_hooks():
    """Demonstrate the hooks system"""
    print("\n" + "="*50) 
    print("HOOKS SYSTEM DEMONSTRATION")
    print("="*50)
    
    from core.hooks import ScientificProtocolHooks, ValidationError
    
    hooks = ScientificProtocolHooks()
    
    # Test validation cases
    test_cases = [
        {
            "name": "Safe microscope operation",
            "tool_call": {
                "tool_name": "control_hardware",
                "parameters": {"operation": "move_stage", "target_position": {"x": 10, "y": 20}}
            }
        },
        {
            "name": "Unsafe microscope operation (out of range)",
            "tool_call": {
                "tool_name": "control_hardware", 
                "parameters": {"operation": "move_stage", "target_position": {"x": 2000, "y": 2000}}
            }
        },
        {
            "name": "Valid hypothesis generation",
            "tool_call": {
                "tool_name": "reason_about_observation",
                "parameters": {"observations": {"cells_detected": 5}}
            }
        },
        {
            "name": "Invalid hypothesis generation (no observations)",
            "tool_call": {
                "tool_name": "reason_about_observation",
                "parameters": {}
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n  Testing: {test_case['name']}")
        try:
            hooks.pre_tool_execution(test_case['tool_call'])
            print(f"    ✓ Validation passed")
        except ValidationError as e:
            print(f"    ✗ Validation failed: {e}")
        except Exception as e:
            print(f"    ✗ Unexpected error: {e}")


if __name__ == "__main__":
    print("Choose demo mode:")
    print("1. Full investigation (default)")
    print("2. Tool registry demo")
    print("3. Hooks system demo")
    
    try:
        choice = input("Select mode (1-3) or press Enter for default: ").strip()
    except (EOFError, KeyboardInterrupt):
        choice = "1"
    
    if choice == "2":
        asyncio.run(demo_tool_registry())
    elif choice == "3":
        asyncio.run(demo_hooks())
    else:
        asyncio.run(main())
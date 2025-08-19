import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator.main_orchestrator import Orchestrator
from microscope.mock_microscope import MockMicroscope


async def main():
    print("Vision-Language Orchestration System for Microscopy")
    print("="*50)
    
    microscope = MockMicroscope()
    print(f"Initializing mock microscope... Connected: {microscope.connect()}")
    
    orchestrator = Orchestrator(microscope)
    
    research_goal = "Track cell divisions in nematode embryo and identify any abnormal patterns"
    print(f"\nResearch Goal: {research_goal}")
    
    try:
        await orchestrator.investigate(research_goal)
        
        orchestrator.generate_report()
        
    except KeyboardInterrupt:
        print("\nInvestigation interrupted by user.")
    except Exception as e:
        print(f"\nError during investigation: {e}")
        import traceback
        traceback.print_exc()
    finally:
        microscope.disconnect()
        print("\nMicroscope disconnected.")


if __name__ == "__main__":
    asyncio.run(main())
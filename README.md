# Epistemy: Vision-Language Orchestration System for Microscopy

An agentic AI system that orchestrates fluorescence microscopy by integrating epistemic reasoning (understanding/knowledge) with empirical actions (physical control). The system uses Vision-Language Models (VLMs) and Large Language Models (LLMs) to autonomously conduct scientific investigations.

## Overview

Epistemy demonstrates the epistemic-empirical loop in automated scientific discovery:
- **Epistemic reasoning**: Understanding observations and generating hypotheses
- **Empirical actions**: Controlling microscope hardware to gather evidence
- **Dynamic task generation**: Actions spawn new tasks based on what is observed

## Quick Start

1. **Setup Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run Basic Investigation**
   ```bash
   python main.py
   ```

3. **Watch the System Work**
   The system will:
   - Parse your research goal into actionable tasks
   - Execute tasks using specialized agents
   - Generate follow-up tasks based on observations
   - Provide a complete investigation report

## Architecture

### Multi-Agent System
- **VisionAgent**: Analyzes images for cellular features and objects
- **ReasoningAgent**: Generates hypotheses and plans experiments  
- **HardwareControlAgent**: Controls microscope hardware
- **Orchestrator**: Coordinates all agents and manages task flow

### Dynamic Task System
Tasks can spawn other tasks based on observations:
```python
# Example: Image acquisition spawns analysis
acquire_image_task -> analyze_image_task -> hypothesis_task -> experiment_task
```

### Key Components

#### 1. Epistemic Seed Processor
Converts research goals into structured investigation plans:
```python
goal = "Track cell divisions in nematode embryo"
# Becomes: structured objectives + initial tasks + success criteria
```

#### 2. Task Queue with Dependencies
```python
class Task:
    type: TaskType           # ACQUIRE_IMAGE, ANALYZE_IMAGE, etc.
    dependencies: List[str]  # Must complete before execution  
    priority: float         # Higher priority = executed first
    rationale: str          # Why this task exists
```

#### 3. Mock Microscope
Simulates real microscope for development/testing:
- Generates synthetic cellular images
- Simulates stage movement and focusing
- Returns realistic imaging data

## Example Usage

```python
from orchestrator.main_orchestrator import Orchestrator
from microscope.mock_microscope import MockMicroscope

# Initialize system
microscope = MockMicroscope()
orchestrator = Orchestrator(microscope)

# Define research goal
goal = "Identify abnormal cell division patterns"

# Run autonomous investigation
await orchestrator.investigate(goal)
orchestrator.generate_report()
```

## Current Capabilities

✅ **Implemented (Phase 1)**
- [x] Multi-agent architecture with message passing
- [x] Dynamic task queue with dependency resolution
- [x] Epistemic seed processing (goal → tasks)
- [x] Mock microscope simulation
- [x] Basic vision analysis (object detection, counting)
- [x] Hypothesis generation based on observations
- [x] Complete investigation workflow and reporting

🚧 **Next Steps (Phases 2-4)**
- [ ] Real VLM/LLM integration (CLIP, BLIP, GPT-4V)
- [ ] Sophisticated computer vision (cell tracking, lineage analysis)
- [ ] Real microscope hardware control
- [ ] Reference map system with spatial/temporal memory
- [ ] Advanced reasoning with uncertainty quantification
- [ ] Domain-specific agents for C. elegans embryo analysis

## File Structure

```
epistemy/
├── agents/
│   ├── base_agent.py      # Abstract Agent class
│   └── simple_agents.py   # Vision, Reasoning, Hardware agents
├── tasks/
│   └── task_system.py     # Task and TaskQueue classes
├── orchestrator/
│   └── main_orchestrator.py  # Main coordination logic
├── microscope/
│   └── mock_microscope.py    # Simulated microscope hardware
├── experiments/           # Domain-specific implementations
├── main.py               # Entry point
├── requirements.txt      # Dependencies
└── README.md            # This file
```

## Research Goals Examples

The system can parse and execute various research objectives:

- `"Track cell divisions in nematode embryo and identify any abnormal patterns"`
- `"Survey sample for fluorescent markers and quantify expression levels"`
- `"Monitor cellular migration patterns over time"`
- `"Detect and characterize cellular stress responses"`

## Dependencies

Core scientific computing and AI libraries:
- `numpy`, `opencv-python`, `pillow` - Image processing
- `transformers`, `openai` - AI models (future integration)
- `scikit-image`, `matplotlib` - Advanced imaging and visualization
- `asyncio` - Asynchronous task execution
- `pytest` - Testing framework

## Development Principles

1. **Tasks are autonomous** - Carry all context needed for execution
2. **Agents are specialized** - Each does one thing well  
3. **Communication is asynchronous** - Agents work independently
4. **Observations drive actions** - What you see determines what you do next
5. **Everything is logged** - Complete audit trail of decisions
6. **Failure is expected** - Robust error handling and recovery

## Testing

The system includes comprehensive testing capabilities:

```bash
# Run with mock microscope (default)
python main.py

# Test specific components
python -m pytest tests/

# View task execution flow
# (Enable detailed logging in orchestrator)
```

## Contributing

This is a research prototype demonstrating autonomous scientific investigation. Key areas for contribution:

1. **Computer Vision**: Better cell detection, tracking, and analysis
2. **AI Integration**: Real VLM/LLM integration for advanced reasoning
3. **Hardware Control**: Real microscope API integrations
4. **Domain Knowledge**: Biological expertise for C. elegans and other model organisms
5. **Evaluation**: Metrics for autonomous investigation quality

## License

Research prototype - see individual component licenses for dependencies.

## Citation

If you use this system in research, please cite:
```
Epistemy: Vision-Language Orchestration System for Microscopy
Autonomous Scientific Investigation through Epistemic-Empirical Loops
```
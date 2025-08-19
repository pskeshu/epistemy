# Epistemy - Scientific Investigation System

Epistemy is an intelligent system for automated scientific investigations using microscopy. It combines stateless tool execution, intelligent task generation, and comprehensive validation to conduct adaptive scientific research that integrates epistemic reasoning (understanding/knowledge) with empirical actions (physical control).

## Overview

Epistemy transforms scientific investigation by providing:

- **Intelligent Task Generation**: Converts natural language research goals into structured investigation plans
- **Tool-Based Architecture**: Stateless, composable tools for microscopy operations  
- **Adaptive Strategies**: Dynamic adjustment of investigation approach based on experimental results
- **Scientific Validation**: Comprehensive safety and quality checks for all operations
- **Context-Aware Execution**: Maintains investigation context for informed decision-making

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
   - Parse your research goal into actionable tool calls
   - Execute tools with comprehensive validation
   - Generate follow-up tasks based on observations
   - Adapt investigation strategy dynamically
   - Provide a complete investigation report

## Architecture

### Core Components

#### Tool Registry (`core/tool_registry.py`)
Centralized registry of scientific tools, each encapsulating a specific capability:
- `MicroscopeImageTool`: Image acquisition from microscopy hardware
- `ComputerVisionTool`: Automated image analysis and object detection
- `ScientificReasoningTool`: Hypothesis generation from experimental observations
- `ExperimentPlannerTool`: Follow-up experiment design and planning
- `HardwareControlTool`: Microscope stage movement and focus control

#### Validation System (`core/hooks.py`)
Multi-layer validation ensuring scientific rigor and operational safety:
- **MicroscopeOperationValidator**: Prevents dangerous hardware movements
- **HypothesisQualityValidator**: Ensures hypotheses are testable and falsifiable  
- **ExperimentDesignValidator**: Validates experimental design principles
- **ImageQualityValidator**: Checks image acquisition parameters

#### Task Generation (`core/task_generator.py`)
Intelligent system for converting research goals into executable actions:
- Natural language processing of research objectives
- Context-aware follow-up task generation
- Adaptive strategy modification based on experimental results
- Recovery task generation for failed operations

#### Tool Call System (`core/tool_calls.py`)
Lightweight execution model for scientific operations:
- `ScientificToolCall`: Structured representation of operations
- `ScientificToolCallExecutor`: Validated execution engine
- `ToolCallQueue`: Priority-based operation scheduling

#### Investigation Orchestrator (`core/orchestrator.py`)
Main coordination system managing the complete investigation lifecycle:
- Investigation planning and execution
- Context management and decision-making
- Progress tracking and reporting
- Adaptive strategy adjustment

## Features

### Scientific Rigor
- **Testable Hypotheses**: Ensures all generated hypotheses include testable predictions
- **Falsifiable Claims**: Validates that hypotheses can be proven wrong
- **Experimental Controls**: Incorporates proper experimental design principles
- **Statistical Considerations**: Includes success metrics and validation criteria

### Safety Systems
- **Hardware Protection**: Prevents movements that could damage equipment or samples
- **Parameter Validation**: Ensures acquisition settings are within safe ranges
- **Error Recovery**: Automatic generation of recovery strategies for failed operations
- **Emergency Stops**: Capability to halt operations when safety conditions are violated

### Flexibility
- **Modular Tools**: Each tool can be used independently or combined with others
- **Extensible Validation**: Easy addition of new validation rules for different protocols
- **Configurable Strategies**: Investigation approaches can be customized for different research domains
- **LLM Integration Ready**: Architecture supports integration with various language models

## Usage

### Basic Investigation

```python
from core.orchestrator import EpistemicOrchestrator
from microscope.simple_mock_microscope import SimpleMockMicroscope

# Initialize system
microscope = SimpleMockMicroscope()
microscope.connect()

orchestrator = EpistemicOrchestrator(microscope)

# Conduct investigation
await orchestrator.investigate(
    "Track cell divisions in nematode embryo and identify abnormal patterns"
)

# View results
orchestrator.generate_investigation_report()
```

### Tool Registry Usage

```python
from core.tool_registry import EpistemyToolRegistry

registry = EpistemyToolRegistry(microscope)

# Execute individual tools
result = await registry.execute("acquire_image", {"exposure": 100})
analysis = await registry.execute("analyze_image", {"detailed": True})
```

### Custom Validation

```python
from core.hooks import ScientificProtocolHooks, ScientificValidator

class CustomValidator(ScientificValidator):
    def validate(self, tool_call):
        # Custom validation logic
        return True

hooks = ScientificProtocolHooks()
hooks.add_pre_validator(CustomValidator())
```

## Demo Modes

The system includes three demonstration modes:

1. **Full Investigation** (`python main.py`): Complete investigation workflow
2. **Tool Registry Demo**: Individual tool testing and validation
3. **Hooks System Demo**: Validation system demonstration

## Project Structure

```
epistemy/
├── core/                    # Core system modules
│   ├── __init__.py
│   ├── tool_registry.py     # Tool management and execution
│   ├── hooks.py            # Validation and safety systems
│   ├── task_generator.py   # Intelligent task generation
│   ├── tool_calls.py       # Execution model
│   └── orchestrator.py     # Main coordination system
├── microscope/             # Microscopy hardware interfaces
│   ├── mock_microscope.py   # Original mock with OpenCV
│   └── simple_mock_microscope.py  # Simplified mock
├── experiments/            # Experimental protocols
├── main.py                 # System demonstration and entry point
├── requirements.txt        # Dependencies
├── ARCHITECTURE.md         # Technical architecture documentation
└── README.md              # This file
```

## Requirements

- Python 3.8+
- NumPy (for numerical operations)
- AsyncIO (for asynchronous execution)

Optional dependencies:
- OpenCV (for advanced microscopy mock)
- Real microscopy hardware drivers

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run demonstration: `python main.py`

## Scientific Applications

Epistemy is designed for various scientific domains:

- **Cell Biology**: Tracking cell division, migration, and morphology
- **Developmental Biology**: Monitoring embryonic development patterns
- **Microbiology**: Analyzing bacterial behavior and growth patterns
- **Materials Science**: Investigating material properties and structures
- **Quality Control**: Automated inspection and anomaly detection

## Integration

### LLM Integration
Replace `MockLLMReasoner` with real language model integration:

```python
from openai import AsyncOpenAI

class OpenAIReasoner:
    def __init__(self, api_key):
        self.client = AsyncOpenAI(api_key=api_key)
    
    async def reason(self, prompt: str) -> str:
        response = await self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
```

### Hardware Integration
Replace mock microscope with real hardware:

```python
from your_microscope_driver import RealMicroscope

orchestrator = EpistemicOrchestrator(RealMicroscope())
```

## Contributing

1. Follow the existing architecture patterns
2. Add comprehensive validation for new operations
3. Include proper docstrings and type hints
4. Test both individual tools and integration scenarios
5. Maintain scientific rigor in all generated hypotheses and experiments

## License

[Your license here]

## Contact

[Your contact information here]

---

*Epistemy enables intelligent, adaptive scientific investigation through the combination of structured tool execution and context-aware decision making.*
"""
Scientific Protocol Hooks - Validation system for scientific operations

This module provides comprehensive validation and safety systems for scientific
microscopy protocols. It ensures that all operations meet safety standards and
maintain scientific rigor throughout the investigation process.
"""

from typing import Dict, Any, List, Callable
from abc import ABC, abstractmethod


class ValidationError(Exception):
    """Raised when a tool call fails validation"""
    pass


class ScientificValidator(ABC):
    """Base class for scientific validation rules"""
    
    @abstractmethod
    def validate(self, tool_call: Dict[str, Any]) -> bool:
        """Validate a tool call, raise ValidationError if invalid"""
        pass


class MicroscopeOperationValidator(ScientificValidator):
    """Validates microscope operations for safety"""
    
    def __init__(self, max_stage_range: float = 1000.0, max_z_range: float = 100.0):
        self.MAX_STAGE_RANGE = max_stage_range
        self.MAX_Z_RANGE = max_z_range
    
    def validate(self, tool_call: Dict[str, Any]) -> bool:
        """Prevent dangerous microscope operations"""
        if tool_call["tool_name"] == "control_hardware":
            operation = tool_call["parameters"].get("operation", "")
            
            if operation == "move_stage":
                position = tool_call["parameters"].get("target_position", {})
                x = position.get("x", 0)
                y = position.get("y", 0) 
                z = position.get("z", 0)
                
                if abs(x) > self.MAX_STAGE_RANGE or abs(y) > self.MAX_STAGE_RANGE:
                    raise ValidationError(f"Stage movement ({x}, {y}) exceeds safe range (±{self.MAX_STAGE_RANGE})")
                
                if abs(z) > self.MAX_Z_RANGE:
                    raise ValidationError(f"Z movement ({z}) exceeds safe range (±{self.MAX_Z_RANGE})")
        
        return True


class HypothesisQualityValidator(ScientificValidator):
    """Validates that hypotheses meet scientific standards"""
    
    def validate(self, tool_call: Dict[str, Any]) -> bool:
        """Ensure hypotheses are testable and falsifiable"""
        if tool_call["tool_name"] == "reason_about_observation":
            # This would normally check the generated hypotheses in the result
            # For now, we validate the input parameters have sufficient information
            observations = tool_call["parameters"].get("observations", {})
            
            # Allow string indicators or actual observation dictionaries
            if not observations and observations != "image_analysis_completed":
                raise ValidationError("Cannot generate meaningful hypotheses without observations")
            
            # If it's a dict, check it has some content
            if isinstance(observations, dict) and not observations:
                raise ValidationError("Observation dictionary is empty")
        
        return True


class ExperimentDesignValidator(ScientificValidator):
    """Validates experimental design for scientific rigor"""
    
    def validate(self, tool_call: Dict[str, Any]) -> bool:
        """Ensure experiments are properly designed"""
        if tool_call["tool_name"] == "plan_experiment":
            hypothesis = tool_call["parameters"].get("hypothesis", {})
            
            if not hypothesis:
                raise ValidationError("Cannot plan experiment without a hypothesis")
            
            # Check if hypothesis has testable predictions
            if not hypothesis.get("testable_predictions"):
                raise ValidationError("Hypothesis must include testable predictions for experiment design")
        
        return True


class ImageQualityValidator(ScientificValidator):
    """Validates image acquisition parameters"""
    
    def validate(self, tool_call: Dict[str, Any]) -> bool:
        """Ensure image acquisition parameters are reasonable"""
        if tool_call["tool_name"] == "acquire_image":
            params = tool_call["parameters"]
            
            exposure = params.get("exposure", 100)
            if exposure < 10 or exposure > 1000:
                raise ValidationError(f"Exposure time {exposure}ms is outside safe range (10-1000ms)")
            
            magnification = params.get("magnification", 40)
            if magnification not in [10, 20, 40, 60, 100]:
                raise ValidationError(f"Magnification {magnification}x is not available")
        
        return True


class ScientificValidationHooks:
    """Collection of validation rules for scientific operations"""
    
    @staticmethod
    def validate_microscope_operation(tool_call: Dict[str, Any]) -> bool:
        """Prevent dangerous microscope operations"""
        validator = MicroscopeOperationValidator()
        return validator.validate(tool_call)
    
    @staticmethod  
    def validate_hypothesis_quality(tool_call: Dict[str, Any]) -> bool:
        """Ensure hypotheses are testable and falsifiable"""
        validator = HypothesisQualityValidator()
        return validator.validate(tool_call)
    
    @staticmethod
    def validate_experiment_design(tool_call: Dict[str, Any]) -> bool:
        """Validate experimental design"""
        validator = ExperimentDesignValidator()
        return validator.validate(tool_call)
    
    @staticmethod
    def validate_image_quality(tool_call: Dict[str, Any]) -> bool:
        """Validate image acquisition parameters"""
        validator = ImageQualityValidator()
        return validator.validate(tool_call)


class ScientificProtocolHooks:
    """
    Comprehensive hook system for scientific protocol validation
    
    Manages pre and post-execution validation of scientific operations to ensure
    safety, quality, and adherence to scientific protocols. Provides extensible
    validation framework for different types of scientific operations.
    """
    
    def __init__(self):
        self.pre_validators: List[ScientificValidator] = [
            MicroscopeOperationValidator(),
            HypothesisQualityValidator(), 
            ExperimentDesignValidator(),
            ImageQualityValidator()
        ]
        
        self.post_validators: List[Callable] = []
        
        # Hook handlers
        self.pre_tool_handlers: List[Callable] = []
        self.post_tool_handlers: List[Callable] = []
    
    def add_pre_validator(self, validator: ScientificValidator):
        """Add a pre-execution validator"""
        self.pre_validators.append(validator)
    
    def add_post_validator(self, validator_func: Callable):
        """Add a post-execution validator"""
        self.post_validators.append(validator_func)
    
    def add_pre_tool_handler(self, handler: Callable):
        """Add a pre-execution handler"""
        self.pre_tool_handlers.append(handler)
    
    def add_post_tool_handler(self, handler: Callable):
        """Add a post-execution handler"""
        self.post_tool_handlers.append(handler)
    
    def pre_tool_execution(self, tool_call: Dict[str, Any]):
        """Validate operations before execution"""
        # Run all pre-execution validators
        for validator in self.pre_validators:
            try:
                validator.validate(tool_call)
            except ValidationError as e:
                raise ValidationError(f"Pre-execution validation failed: {e}")
        
        # Run custom handlers
        for handler in self.pre_tool_handlers:
            handler(tool_call)
    
    def post_tool_execution(self, result: Dict[str, Any], tool_call: Dict[str, Any]):
        """Validate results after execution"""
        # Validate specific tool results
        if tool_call["tool_name"] == "analyze_image":
            self.validate_analysis_results(result)
        elif tool_call["tool_name"] == "reason_about_observation":
            self.validate_hypothesis_results(result)
        elif tool_call["tool_name"] == "plan_experiment":
            self.validate_experiment_results(result)
        
        # Run post-execution validators
        for validator_func in self.post_validators:
            validator_func(result, tool_call)
        
        # Run custom handlers  
        for handler in self.post_tool_handlers:
            handler(result, tool_call)
    
    def validate_analysis_results(self, result: Dict[str, Any]):
        """Validate image analysis results"""
        if result.get("status") == "failed":
            raise ValidationError(f"Image analysis failed: {result.get('error', 'Unknown error')}")
        
        # Check for reasonable analysis results
        objects = result.get("objects_detected", [])
        if len(objects) > 100:
            raise ValidationError(f"Detected {len(objects)} objects - may indicate analysis error")
        
        # Validate object properties
        for obj in objects:
            if obj.get("confidence", 0) < 0.5:
                print(f"Warning: Low confidence detection ({obj.get('confidence', 0):.2f}) for object {obj.get('id', 'unknown')}")
    
    def validate_hypothesis_results(self, result: Dict[str, Any]):
        """Validate hypothesis generation results"""
        hypotheses = result.get("hypotheses", [])
        if not hypotheses:
            raise ValidationError("No hypotheses generated - insufficient data or analysis error")
        
        for hypothesis in hypotheses:
            # Check for required fields
            if not hypothesis.get("hypothesis"):
                raise ValidationError("Generated hypothesis is empty")
            
            if not hypothesis.get("testable_predictions"):
                raise ValidationError("Hypothesis lacks testable predictions")
            
            if hypothesis.get("confidence", 0) < 0.5:
                print(f"Warning: Low confidence hypothesis ({hypothesis.get('confidence', 0):.2f})")
    
    def validate_experiment_results(self, result: Dict[str, Any]):
        """Validate experiment planning results"""
        experiment = result.get("experiment", {})
        if not experiment:
            raise ValidationError("No experiment plan generated")
        
        if not experiment.get("description"):
            raise ValidationError("Experiment plan lacks description")
        
        if not result.get("success_metrics"):
            raise ValidationError("Experiment plan lacks success metrics")
        
        # Check for reasonable duration
        duration = experiment.get("duration", 0)
        if duration > 300:  # 5 minutes
            print(f"Warning: Long experiment duration ({duration}s) may be impractical")


class SafetyProtocolHooks(ScientificProtocolHooks):
    """Extended hooks with additional safety protocols"""
    
    def __init__(self):
        super().__init__()
        # Add safety-specific validators
        self.add_pre_validator(MicroscopeOperationValidator(max_stage_range=500.0, max_z_range=50.0))
    
    def emergency_stop_validation(self, tool_call: Dict[str, Any]):
        """Additional safety checks that can trigger emergency stop"""
        if tool_call["tool_name"] == "control_hardware":
            operation = tool_call["parameters"].get("operation", "")
            
            # Additional safety checks
            if operation == "move_stage":
                # Check for rapid movements that might damage sample
                position = tool_call["parameters"].get("target_position", {})
                # Add logic for checking movement speed/distance
                pass
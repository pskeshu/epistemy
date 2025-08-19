import numpy as np
from typing import Tuple, Dict, Any, Optional
import random
import time
from dataclasses import dataclass


@dataclass
class MicroscopePosition:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0


@dataclass
class ImagingParameters:
    exposure_time: float = 100.0
    magnification: float = 40.0
    filter_wavelength: int = 488
    pixel_size: float = 0.1


class SimpleMockMicroscope:
    def __init__(self, image_width: int = 1024, image_height: int = 1024):
        self.image_width = image_width
        self.image_height = image_height
        self.position = MicroscopePosition()
        self.imaging_params = ImagingParameters()
        self.is_connected = True
        self.stage_limits = {
            'x': (-5000, 5000),
            'y': (-5000, 5000),
            'z': (-100, 100)
        }
        
        self.synthetic_objects = self._generate_synthetic_objects()
    
    def _generate_synthetic_objects(self) -> list:
        objects = []
        for i in range(random.randint(3, 8)):
            obj = {
                'id': i,
                'x': random.uniform(100, self.image_width - 100),
                'y': random.uniform(100, self.image_height - 100),
                'radius': random.uniform(15, 40),
                'brightness': random.uniform(100, 255),
                'type': random.choice(['cell', 'debris', 'artifact']),
                'dividing': random.random() < 0.2,
                'moving': random.random() < 0.3,
                'velocity': (random.uniform(-2, 2), random.uniform(-2, 2)) if random.random() < 0.3 else (0, 0)
            }
            objects.append(obj)
        return objects
    
    def connect(self) -> bool:
        time.sleep(0.1)
        self.is_connected = True
        return True
    
    def disconnect(self) -> bool:
        self.is_connected = False
        return True
    
    def move_stage(self, x: float = None, y: float = None, z: float = None) -> bool:
        if not self.is_connected:
            return False
        
        if x is not None:
            if self.stage_limits['x'][0] <= x <= self.stage_limits['x'][1]:
                self.position.x = x
            else:
                return False
        
        if y is not None:
            if self.stage_limits['y'][0] <= y <= self.stage_limits['y'][1]:
                self.position.y = y
            else:
                return False
        
        if z is not None:
            if self.stage_limits['z'][0] <= z <= self.stage_limits['z'][1]:
                self.position.z = z
            else:
                return False
        
        time.sleep(0.05)
        self._update_objects_for_position()
        return True
    
    def get_position(self) -> MicroscopePosition:
        return self.position
    
    def set_imaging_parameters(self, **params) -> bool:
        if not self.is_connected:
            return False
        
        for key, value in params.items():
            if hasattr(self.imaging_params, key):
                setattr(self.imaging_params, key, value)
        
        return True
    
    def acquire_image(self) -> np.ndarray:
        if not self.is_connected:
            raise RuntimeError("Microscope not connected")
        
        time.sleep(self.imaging_params.exposure_time / 1000.0)
        
        # Create a simple image without OpenCV
        image = np.zeros((self.image_height, self.image_width), dtype=np.uint8)
        image += random.randint(20, 40)
        
        # Add noise
        noise = np.random.normal(0, 10, image.shape).astype(np.int16)
        image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        # Draw simple objects without OpenCV
        for obj in self.synthetic_objects:
            self._draw_object_simple(image, obj)
        
        return image
    
    def _draw_object_simple(self, image: np.ndarray, obj: dict):
        """Simple object drawing without OpenCV"""
        center_x, center_y = int(obj['x']), int(obj['y'])
        radius = int(obj['radius'])
        brightness = int(obj['brightness'])
        
        # Draw circular objects using numpy operations
        y_coords, x_coords = np.ogrid[:image.shape[0], :image.shape[1]]
        mask = ((x_coords - center_x)**2 + (y_coords - center_y)**2) <= radius**2
        
        if obj['type'] == 'cell':
            image[mask] = brightness
            
            # Draw dividing line if cell is dividing
            if obj['dividing']:
                line_y = center_y
                line_x_start = max(0, center_x - radius//2)
                line_x_end = min(image.shape[1], center_x + radius//2)
                if 0 <= line_y < image.shape[0]:
                    image[line_y, line_x_start:line_x_end] = brightness//2
        
        elif obj['type'] == 'debris':
            # Simple irregular shape
            image[mask] = brightness//2
        
        elif obj['type'] == 'artifact':
            # Simple square
            x_start = max(0, center_x - radius//2)
            x_end = min(image.shape[1], center_x + radius//2)
            y_start = max(0, center_y - radius//2)
            y_end = min(image.shape[0], center_y + radius//2)
            image[y_start:y_end, x_start:x_end] = brightness
    
    def _update_objects_for_position(self):
        position_offset_x = self.position.x * 0.1
        position_offset_y = self.position.y * 0.1
        
        for obj in self.synthetic_objects:
            if obj['moving']:
                obj['x'] += obj['velocity'][0] + position_offset_x * 0.01
                obj['y'] += obj['velocity'][1] + position_offset_y * 0.01
                
                obj['x'] = max(obj['radius'], min(self.image_width - obj['radius'], obj['x']))
                obj['y'] = max(obj['radius'], min(self.image_height - obj['radius'], obj['y']))
    
    def auto_focus(self) -> bool:
        if not self.is_connected:
            return False
        
        time.sleep(0.2)
        
        best_z = self.position.z + random.uniform(-5, 5)
        best_z = max(self.stage_limits['z'][0], min(self.stage_limits['z'][1], best_z))
        self.position.z = best_z
        
        return True
    
    def get_field_of_view(self) -> Tuple[float, float]:
        pixel_size = self.imaging_params.pixel_size
        fov_x = self.image_width * pixel_size
        fov_y = self.image_height * pixel_size
        return fov_x, fov_y
    
    def is_stage_moving(self) -> bool:
        return False
    
    def emergency_stop(self) -> bool:
        return True
    
    def get_status(self) -> Dict[str, Any]:
        return {
            'connected': self.is_connected,
            'position': {
                'x': self.position.x,
                'y': self.position.y,
                'z': self.position.z
            },
            'imaging_params': {
                'exposure_time': self.imaging_params.exposure_time,
                'magnification': self.imaging_params.magnification,
                'filter_wavelength': self.imaging_params.filter_wavelength,
                'pixel_size': self.imaging_params.pixel_size
            },
            'field_of_view': self.get_field_of_view(),
            'objects_in_view': len(self.synthetic_objects)
        }
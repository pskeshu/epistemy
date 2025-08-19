import numpy as np
import cv2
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


class MockMicroscope:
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
        
        image = np.zeros((self.image_height, self.image_width), dtype=np.uint8)
        image += random.randint(20, 40)
        
        noise = np.random.normal(0, 10, image.shape).astype(np.int16)
        image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        for obj in self.synthetic_objects:
            self._draw_object(image, obj)
        
        return image
    
    def _draw_object(self, image: np.ndarray, obj: dict):
        center = (int(obj['x']), int(obj['y']))
        radius = int(obj['radius'])
        brightness = int(obj['brightness'])
        
        if obj['type'] == 'cell':
            cv2.circle(image, center, radius, brightness, -1)
            
            if obj['dividing']:
                cv2.line(image, 
                        (center[0] - radius//2, center[1]), 
                        (center[0] + radius//2, center[1]), 
                        brightness//2, 2)
            
            cv2.circle(image, center, radius//3, brightness//3, -1)
        
        elif obj['type'] == 'debris':
            points = np.array([
                [center[0] + random.randint(-radius, radius), 
                 center[1] + random.randint(-radius, radius)]
                for _ in range(6)
            ])
            cv2.fillPoly(image, [points], brightness//2)
        
        elif obj['type'] == 'artifact':
            cv2.rectangle(image, 
                         (center[0] - radius//2, center[1] - radius//2),
                         (center[0] + radius//2, center[1] + radius//2),
                         brightness, -1)
    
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
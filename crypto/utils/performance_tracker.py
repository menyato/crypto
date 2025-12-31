"""
utils/performance_tracker.py - FPS tracking and performance monitoring
"""

import time
from datetime import datetime
from config import RESOLUTION

class PerformanceTracker:
    def __init__(self):
        self.fps_history = []
        self.start_time = time.time()
        self.frames_processed = 0
        self.max_history_size = 60  # Keep last 60 FPS readings
    
    def update_fps(self, fps):
        """Update FPS tracking"""
        self.fps_history.append(fps)
        self.frames_processed += 1
        
        # Trim history if too long
        if len(self.fps_history) > self.max_history_size:
            self.fps_history.pop(0)
    
    def get_stats(self):
        """Get performance statistics"""
        if not self.fps_history:
            return {
                'current_fps': 0,
                'average_fps': 0,
                'max_fps': 0,
                'min_fps': 0,
                'uptime': time.time() - self.start_time,
                'frames_processed': self.frames_processed
            }
        
        return {
            'current_fps': self.fps_history[-1] if self.fps_history else 0,
            'average_fps': sum(self.fps_history) / len(self.fps_history),
            'max_fps': max(self.fps_history),
            'min_fps': min(self.fps_history),
            'uptime': time.time() - self.start_time,
            'frames_processed': self.frames_processed
        }
    
    def get_performance_grade(self, fps):
        """Get performance grade based on FPS"""
        if fps >= 25:
            return {'grade': 'Excellent', 'color': 'green', 'fps': fps}
        elif fps >= 15:
            return {'grade': 'Good', 'color': 'yellow', 'fps': fps}
        elif fps >= 5:
            return {'grade': 'Fair', 'color': 'orange', 'fps': fps}
        else:
            return {'grade': 'Poor', 'color': 'red', 'fps': fps}
    
    def reset(self):
        """Reset performance tracker"""
        self.fps_history = []
        self.start_time = time.time()
        self.frames_processed = 0
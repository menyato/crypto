"""
camera/stream_generator.py - Frame generation and streaming
"""

import time
from config import FPS_TARGET, LOG_PERFORMANCE_INTERVAL

class StreamGenerator:
    def __init__(self, camera_manager):
        self.camera = camera_manager
        self.frame_counter = 0
        self.current_fps = 0
        self.last_fps_update = time.time()
        self.streaming_active = False
    
    def generate_frames(self):
        """Generate frames for HTTP streaming with high performance"""
        print("Stream generator: Starting")
        
        # Performance tracking
        last_frame_time = time.time()
        frames_sent = 0
        last_log_time = time.time()
        
        self.streaming_active = True
        
        while self.streaming_active:
            try:
                current_time = time.time()
                
                # Calculate target frame interval
                frame_interval = 1.0 / FPS_TARGET
                
                # Skip if we're sending frames too fast
                if current_time - last_frame_time < frame_interval:
                    time.sleep(0.001)
                    continue
                
                # Get latest frame
                frame_data = self.camera.get_latest_frame()
                
                if frame_data:
                    # Send frame
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + 
                           frame_data + b'\r\n')
                    
                    # Update timing
                    last_frame_time = current_time
                    frames_sent += 1
                    self.frame_counter += 1
                    
                    # Update FPS calculation every second
                    if current_time - self.last_fps_update >= 1.0:
                        self.current_fps = self.frame_counter
                        self.frame_counter = 0
                        self.last_fps_update = current_time
                    
                    # Log streaming performance
                    if LOG_PERFORMANCE_INTERVAL and current_time - last_log_time >= LOG_PERFORMANCE_INTERVAL:
                        stream_fps = frames_sent / (current_time - last_log_time)
                        print(f"Stream FPS: {stream_fps:.1f}")
                        frames_sent = 0
                        last_log_time = current_time
                
                # Small sleep to prevent 100% CPU
                time.sleep(0.001)
                
            except Exception as e:
                print(f"Stream generator error: {e}")
                time.sleep(0.1)
        
        print("Stream generator: Exiting")
    
    def get_performance_info(self):
        """Get current performance information"""
        return {
            'streaming_fps': self.current_fps,
            'target_fps': FPS_TARGET,
            'streaming_active': self.streaming_active,
            'frame_counter': self.frame_counter
        }
    
    def stop(self):
        """Stop the stream generator"""
        self.streaming_active = False
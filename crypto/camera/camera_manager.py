"""
camera/camera_manager.py - Camera class and management
"""

import cv2
import threading
import time
import numpy as np
import queue
from config import RESOLUTION, JPEG_QUALITY, BUFFER_SIZE, CAMERA_BACKENDS, FPS_TARGET

class HighPerformanceCamera:
    def __init__(self):
        self.cap = None
        self.latest_frame = None
        self.latest_frame_time = 0
        self.is_capturing = False
        self.capture_thread = None
        self.frame_lock = threading.Lock()
        self.frame_ready = threading.Event()
        self.frame_queue = queue.Queue(maxsize=BUFFER_SIZE)
        self.placeholder = self._create_placeholder()
        self.backend_map = {
            'CAP_DSHOW': cv2.CAP_DSHOW,
            'CAP_MSMF': cv2.CAP_MSMF,
            'CAP_ANY': cv2.CAP_ANY
        }
        
    def _create_placeholder(self):
        """Create placeholder image once"""
        frame = np.zeros((RESOLUTION[1], RESOLUTION[0], 3), dtype=np.uint8)
        cv2.putText(frame, "NO CAMERA FEED", (120, 220), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(frame, "Click 'Start Camera'", (180, 260), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 1)
        _, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        return jpeg.tobytes()
    
    def initialize(self, camera_index=0):
        """Initialize camera with optimized settings"""
        if self.is_capturing:
            return True, "Camera already running"
            
        try:
            print(f"Initializing camera at index {camera_index}...")
            
            for backend_name, backend_desc in CAMERA_BACKENDS:
                backend_code = self.backend_map.get(backend_name, cv2.CAP_ANY)
                self.cap = cv2.VideoCapture(camera_index, backend_code)
                
                if self.cap.isOpened():
                    print(f"  Camera opened with {backend_desc} backend")
                    
                    # Set optimal properties for streaming
                    self._set_camera_properties()
                    
                    # Test frame capture
                    if self._test_camera():
                        self.is_capturing = True
                        self._start_capture_thread()
                        return True, f"Camera started with {backend_desc}"
                    
                    print(f"  Backend {backend_desc} opened but couldn't read frames")
                    self.cap.release()
            
            return False, "No working backend found"
            
        except Exception as e:
            error_msg = f"Camera initialization error: {e}"
            print(f"  {error_msg}")
            return False, error_msg
    
    def _set_camera_properties(self):
        """Set camera properties for optimal streaming"""
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, RESOLUTION[0])
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, RESOLUTION[1])
        self.cap.set(cv2.CAP_PROP_FPS, FPS_TARGET)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimal buffer
        self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)   # Disable autofocus if available
    
    def _test_camera(self):
        """Test if camera can capture frames"""
        for _ in range(5):  # Try a few times
            ret, test_frame = self.cap.read()
            if ret:
                actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
                print(f"  Success! Resolution: {actual_width}x{actual_height}, FPS: {actual_fps}")
                return True
        return False
    
    def _start_capture_thread(self):
        """Start high-performance capture thread"""
        if self.capture_thread is None or not self.capture_thread.is_alive():
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            print("Capture thread started")
    
    def _capture_loop(self):
        """High-performance frame capture loop"""
        print("Capture loop: Starting")
        last_log_time = time.time()
        frames_captured = 0
        
        while self.is_capturing and self.cap is not None:
            try:
                ret, frame = self.cap.read()
                
                if ret:
                    # Resize if needed
                    if frame.shape[1] != RESOLUTION[0] or frame.shape[0] != RESOLUTION[1]:
                        frame = cv2.resize(frame, RESOLUTION)
                    
                    # Encode to JPEG
                    _, jpeg = cv2.imencode('.jpg', frame, [
                        cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY,
                        cv2.IMWRITE_JPEG_OPTIMIZE, 1
                    ])
                    
                    # Update latest frame
                    with self.frame_lock:
                        self.latest_frame = jpeg.tobytes()
                        self.latest_frame_time = time.time()
                    
                    frames_captured += 1
                    
                    # Log performance
                    current_time = time.time()
                    if current_time - last_log_time >= 5:
                        fps = frames_captured / (current_time - last_log_time)
                        print(f"Capture FPS: {fps:.1f}")
                        frames_captured = 0
                        last_log_time = current_time
                
                else:
                    print("Capture loop: Failed to read frame")
                    time.sleep(0.1)
                    
            except Exception as e:
                print(f"Capture loop error: {e}")
                time.sleep(0.1)
        
        print("Capture loop: Exiting")
    
    def get_latest_frame(self):
        """Get the most recent frame"""
        with self.frame_lock:
            if self.latest_frame is not None:
                return self.latest_frame
            return self.placeholder
    
    def get_status(self):
        """Get camera status information"""
        with self.frame_lock:
            return {
                'is_capturing': self.is_capturing,
                'has_frame': self.latest_frame is not None,
                'last_frame_time': self.latest_frame_time
            }
    
    def release(self):
        """Release camera resources"""
        print("Releasing camera...")
        self.is_capturing = False
        
        # Wait for capture thread to finish
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=1.0)
        
        # Release camera
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        
        with self.frame_lock:
            self.latest_frame = None
        
        print("Camera released")
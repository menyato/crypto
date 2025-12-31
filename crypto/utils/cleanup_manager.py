"""
utils/cleanup_manager.py - Cleanup and shutdown management
"""

import atexit
import signal
import sys

class CleanupManager:
    def __init__(self):
        self.cleanup_handlers = []
        self._setup_signal_handlers()
    
    def register_cleanup(self, handler, *args, **kwargs):
        """Register a cleanup handler"""
        self.cleanup_handlers.append((handler, args, kwargs))
        atexit.register(handler, *args, **kwargs)
    
    def cleanup_all(self):
        """Execute all registered cleanup handlers"""
        print("\nStarting cleanup...")
        for handler, args, kwargs in reversed(self.cleanup_handlers):
            try:
                handler(*args, **kwargs)
            except Exception as e:
                print(f"Error during cleanup: {e}")
        print("Cleanup complete")
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            print(f"\nReceived signal {signum}, initiating shutdown...")
            self.cleanup_all()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)   # Ctrl+C
        signal.signal(signal.SIGTERM, signal_handler)  # Termination signal
    
    def add_camera_cleanup(self, camera):
        """Add camera cleanup handler"""
        self.register_cleanup(camera.release)
    
    def add_stream_cleanup(self, stream_generator):
        """Add stream generator cleanup handler"""
        self.register_cleanup(stream_generator.stop)
"""
app.py - Main Flask application entry point
"""

import logging
from flask import Flask

# Import configurations
from config import SERVER_HOST, SERVER_PORT, DEBUG_MODE, THREADED, USE_RELOADER

# Import modules
from camera.camera_manager import HighPerformanceCamera
from camera.stream_generator import StreamGenerator
from utils.performance_tracker import PerformanceTracker
from utils.cleanup_manager import CleanupManager
from utils.network_utils import get_local_ip, get_server_urls, get_available_cameras

# Import routes
from routes.api_routes import setup_api_routes
from routes.view_routes import setup_view_routes
from routes.error_handlers import setup_error_handlers

# Disable Flask and Werkzeug logging for better performance
logging.getLogger('werkzeug').setLevel(logging.WARNING)

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    # Initialize components
    camera_manager = HighPerformanceCamera()
    stream_generator = StreamGenerator(camera_manager)
    performance_tracker = PerformanceTracker()
    cleanup_manager = CleanupManager()
    
    # Register cleanup handlers
    cleanup_manager.add_camera_cleanup(camera_manager)
    cleanup_manager.add_stream_cleanup(stream_generator)
    
    # Setup routes
    setup_api_routes(app, camera_manager, stream_generator, performance_tracker)
    setup_view_routes(app, stream_generator)
    setup_error_handlers(app)
    
    return app, camera_manager, stream_generator, performance_tracker, cleanup_manager

def print_startup_banner():
    """Print startup banner with server information"""
    local_ip = get_local_ip()
    server_urls = get_server_urls(local_ip, SERVER_PORT)
    cameras = get_available_cameras()
    
    print(f"\n{'='*60}")
    print(f"      HIGH-PERFORMANCE VIDEO STREAMING SERVER")
    print(f"{'='*60}")
    print(f"Target FPS: 30")
    print(f"Resolution: 640x480")
    print(f"\nServer URLs:")
    print(f"  Local:      {server_urls['local']}")
    print(f"  Network:    {server_urls['network']}")
    print(f"\nAvailable Cameras:")
    
    working_cams = [cam for cam in cameras if cam['working']]
    if working_cams:
        for cam in working_cams:
            print(f"  ✓ Camera index {cam['index']}: {cam['resolution']}")
    else:
        print("  ✗ No working cameras found!")
        for cam in cameras:
            if not cam['working']:
                print(f"  - Camera index {cam['index']}: {cam['error']}")
    
    print(f"{'='*60}")
    print("Press Ctrl+C to stop the server")
    print(f"{'='*60}\n")

if __name__ == '__main__':
    # Create application
    app, camera_manager, stream_generator, performance_tracker, cleanup_manager = create_app()
    
    # Print startup information
    print_startup_banner()
    
    try:
        # Run the application
        app.run(
            host=SERVER_HOST,
            port=SERVER_PORT,
            debug=DEBUG_MODE,
            threaded=THREADED,
            use_reloader=USE_RELOADER
        )
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        cleanup_manager.cleanup_all()
    except Exception as e:
        print(f"\nError starting server: {e}")
        cleanup_manager.cleanup_all()
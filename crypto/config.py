"""
config.py - Configuration settings for the video streaming server
"""

import os
from datetime import datetime

# Performance Configuration
FPS_TARGET = 30
RESOLUTION = (640, 480)
JPEG_QUALITY = 85
BUFFER_SIZE = 2
MAX_CAMERA_INDEX = 5

# Server Configuration
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5000
DEBUG_MODE = False
THREADED = True
USE_RELOADER = False

# Camera Backends (Windows specific)
CAMERA_BACKENDS = [
    ('CAP_DSHOW', 'DirectShow'),
    ('CAP_MSMF', 'Media Foundation'),
    ('CAP_ANY', 'Any')
]

# Logging Configuration
LOG_PERFORMANCE_INTERVAL = 5  # seconds
LOG_CAMERA_STARTUP = True
LOG_STREAM_STATS = True

# Paths
TEMPLATE_FOLDER = 'templates'
STATIC_FOLDER = 'static'

# Application Information
APP_NAME = "High-Performance Video Streaming Server"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Private Network Video Streaming Server"

def get_app_info():
    """Get application information dictionary"""
    return {
        'name': APP_NAME,
        'version': APP_VERSION,
        'description': APP_DESCRIPTION,
        'start_time': datetime.now().isoformat(),
        'config': {
            'fps_target': FPS_TARGET,
            'resolution': f"{RESOLUTION[0]}x{RESOLUTION[1]}",
            'host': SERVER_HOST,
            'port': SERVER_PORT
        }
    }
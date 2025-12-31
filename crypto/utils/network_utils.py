"""
utils/network_utils.py - Network utilities and information
"""

import socket
import platform
from datetime import datetime

def get_local_ip():
    """Get local IP address"""
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return local_ip
    except:
        return "127.0.0.1"

def get_network_info():
    """Get comprehensive network information"""
    try:
        hostname = socket.gethostname()
        local_ip = get_local_ip()
        
        # Try to get external IP (may not always work)
        external_ip = "Not Available"
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                external_ip = s.getsockname()[0]
        except:
            pass
        
        return {
            'hostname': hostname,
            'local_ip': local_ip,
            'external_ip': external_ip,
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'timestamp': datetime.now().isoformat()
        }
    except Exception as e:
        return {
            'error': str(e),
            'local_ip': '127.0.0.1',
            'timestamp': datetime.now().isoformat()
        }

def get_available_cameras(max_index=5):
    """Check available camera indices"""
    import cv2
    
    available = []
    for i in range(max_index):
        try:
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened():
                success, frame = cap.read()
                if success:
                    available.append({
                        'index': i,
                        'working': True,
                        'resolution': f'{frame.shape[1]}x{frame.shape[0]}' if frame is not None else 'Unknown'
                    })
                else:
                    available.append({
                        'index': i,
                        'working': False,
                        'error': 'Cannot read frames'
                    })
                cap.release()
            else:
                available.append({
                    'index': i,
                    'working': False,
                    'error': 'Cannot open'
                })
        except Exception as e:
            available.append({
                'index': i,
                'working': False,
                'error': str(e)
            })
    
    return available

def get_server_urls(local_ip, port=5000):
    """Get all possible server URLs"""
    return {
        'local': f"http://localhost:{port}",
        'network': f"http://{local_ip}:{port}",
        'all_interfaces': f"http://0.0.0.0:{port}"
    }
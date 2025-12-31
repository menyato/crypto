"""
routes/api_routes.py - API endpoints
"""

from flask import jsonify, request
from datetime import datetime
from config import RESOLUTION, FPS_TARGET

def setup_api_routes(app, camera_manager, stream_generator, performance_tracker):
    """Setup all API routes"""
    
    @app.route('/camera_status')
    def camera_status():
        """Check camera status"""
        camera_status_info = camera_manager.get_status()
        perf_info = stream_generator.get_performance_info()
        
        status = {
            'active': camera_status_info['is_capturing'],
            'has_frame': camera_status_info['has_frame'],
            'fps': perf_info['streaming_fps'],
            'resolution': f"{RESOLUTION[0]}x{RESOLUTION[1]}",
            'timestamp': datetime.now().isoformat(),
            'last_frame_time': camera_status_info['last_frame_time']
        }
        return jsonify(status)
    
    @app.route('/start_camera', methods=['POST'])
    def start_camera():
        """Start the camera"""
        try:
            success, message = camera_manager.initialize()
            if success:
                # Brief pause for camera to stabilize
                import time
                time.sleep(0.5)
                return jsonify({
                    'success': True,
                    'message': f'Camera started at {FPS_TARGET} FPS - {message}'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': message
                })
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error: {str(e)}'
            })
    
    @app.route('/stop_camera', methods=['POST'])
    def stop_camera():
        """Stop the camera"""
        try:
            camera_manager.release()
            return jsonify({
                'success': True,
                'message': 'Camera stopped'
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error: {str(e)}'
            })
    
    @app.route('/performance')
    def performance():
        """Get performance information"""
        perf_info = stream_generator.get_performance_info()
        camera_status_info = camera_manager.get_status()
        stats = performance_tracker.get_stats()
        
        info = {
            'streaming_fps': perf_info['streaming_fps'],
            'target_fps': FPS_TARGET,
            'resolution': f"{RESOLUTION[0]}x{RESOLUTION[1]}",
            'camera_active': camera_status_info['is_capturing'],
            'streaming_active': perf_info['streaming_active'],
            'performance_stats': stats,
            'timestamp': datetime.now().isoformat()
        }
        
        # Update performance tracker
        performance_tracker.update_fps(perf_info['streaming_fps'])
        
        return jsonify(info)
    
    @app.route('/camera_settings', methods=['POST'])
    def camera_settings():
        """Adjust camera settings"""
        try:
            data = request.json
            new_fps = data.get('fps', FPS_TARGET)
            new_width = data.get('width', RESOLUTION[0])
            new_height = data.get('height', RESOLUTION[1])
            
            # Note: In a real implementation, you would update the camera settings
            # For now, we'll just acknowledge the request
            return jsonify({
                'success': True,
                'message': f'Settings requested: {new_width}x{new_height} @ {new_fps}FPS',
                'note': 'Camera settings update requires camera reinitialization'
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error: {str(e)}'
            })
    
    @app.route('/system_info')
    def system_info():
        """Get system information"""
        from utils.network_utils import get_network_info, get_available_cameras
        
        network_info = get_network_info()
        cameras = get_available_cameras()
        
        info = {
            'network': network_info,
            'cameras': cameras,
            'app_config': {
                'fps_target': FPS_TARGET,
                'resolution': f"{RESOLUTION[0]}x{RESOLUTION[1]}",
                'jpeg_quality': 85
            }
        }
        return jsonify(info)
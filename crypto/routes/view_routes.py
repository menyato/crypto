"""
routes/view_routes.py - View routes (HTML pages)
"""

from flask import render_template, Response
from config import get_app_info

def setup_view_routes(app, stream_generator):
    """Setup all view routes"""
    
    @app.route('/')
    def index():
        """Render the main page"""
        app_info = get_app_info()
        return render_template('index.html', app_info=app_info)
    
    @app.route('/video_feed')
    def video_feed():
        """Video streaming route"""
        return Response(stream_generator.generate_frames(),
                        mimetype='multipart/x-mixed-replace; boundary=frame')
    
    @app.route('/dashboard')
    def dashboard():
        """Advanced dashboard view"""
        app_info = get_app_info()
        return render_template('dashboard.html', app_info=app_info)
    
    @app.route('/health')
    def health_check():
        """Health check endpoint for monitoring"""
        from datetime import datetime
        return {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'service': 'video-streaming-server'
        }
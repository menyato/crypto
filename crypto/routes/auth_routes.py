"""
Authentication Routes - Handles user registration and key exchange
"""

from flask import request, jsonify, session
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def setup_auth_routes(app, user_manager, encryption_manager):
    """Setup authentication routes"""
    
    @app.route('/api/register', methods=['POST'])
    def register_user():
        """Register a new user"""
        try:
            data = request.get_json()
            username = data.get('username')
            client_public_key = data.get('public_key')
            
            if not username or not client_public_key:
                return jsonify({
                    'error': 'Username and public key are required'
                }), 400
            
            # Get client IP
            if request.headers.get('X-Forwarded-For'):
                ip_address = request.headers.getlist('X-Forwarded-For')[0].split(',')[0]
            else:
                ip_address = request.remote_addr
            
            # Register user
            user = user_manager.register_user(username, ip_address, client_public_key)
            
            # Create session
            session['user_id'] = user.user_id
            session['username'] = user.username
            
            # Return server's public key for key exchange
            return jsonify({
                'success': True,
                'user_id': user.user_id,
                'server_public_key': encryption_manager.get_server_public_key(),
                'message': f'Welcome {username}!'
            })
            
        except Exception as e:
            logger.error(f"Registration error: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/exchange_keys', methods=['POST'])
    def exchange_keys():
        """Complete key exchange with client"""
        try:
            data = request.get_json()
            encrypted_aes_key = data.get('encrypted_key')
            
            if not encrypted_aes_key:
                return jsonify({'error': 'Encrypted key required'}), 400
            
            user_id = session.get('user_id')
            if not user_id:
                return jsonify({'error': 'Not authenticated'}), 401
            
            # Decrypt the AES key sent by client
            aes_key, aes_iv = encryption_manager.decrypt_client_key(encrypted_aes_key)
            
            # Store keys for this user
            user_manager.update_user_keys(user_id, aes_key, aes_iv)
            
            return jsonify({
                'success': True,
                'message': 'Key exchange completed'
            })
            
        except Exception as e:
            logger.error(f"Key exchange error: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/logout', methods=['POST'])
    def logout():
        """Logout user"""
        user_id = session.get('user_id')
        if user_id:
            user_manager.remove_user(user_id)
            session.clear()
        
        return jsonify({'success': True, 'message': 'Logged out'})
    
    @app.route('/api/user_info')
    def user_info():
        """Get current user info"""
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'authenticated': False})
        
        user = user_manager.get_user(user_id)
        if not user:
            session.clear()
            return jsonify({'authenticated': False})
        
        return jsonify({
            'authenticated': True,
            'user_id': user.user_id,
            'username': user.username,
            'is_stream_recipient': user.is_stream_recipient,
            'has_encryption_keys': user.aes_key is not None
        })
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from services.auth_service import AuthService
from utils.validators import validate_email, validate_password
from app import get_supabase_client
import logging

auth_bp = Blueprint('auth', __name__)
auth_service = AuthService()

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        
        # Validate email format
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate password strength
        if not validate_password(password):
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        # Create user in Supabase
        supabase_user = auth_service.create_user(email, password)
        if not supabase_user:
            logging.error(f"Failed to create Supabase user for email: {email}")
            # Check if user already exists by trying to sign them in
            try:
                existing_user = auth_service.sign_in_user(email, password)
                if existing_user:
                    logging.info(f"User {email} already exists, proceeding with profile creation")
                    supabase_user = existing_user
                else:
                    return jsonify({'error': 'Failed to create user account'}), 500
            except Exception as e:
                logging.error(f"Error checking existing user: {str(e)}")
                return jsonify({'error': 'Failed to create user account'}), 500
        
        # Create user profile in Supabase
        supabase = get_supabase_client()
        if supabase:
            try:
                profile_data = {
                    'supabase_user_id': supabase_user['id'],
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name
                }
                
                result = supabase.table('user_profiles').insert(profile_data).execute()
                if not result.data:
                    logging.error(f"Failed to create user profile for user: {supabase_user['id']}")
                    # Return success even if profile creation fails (user is created in Supabase)
                    user_profile = {
                        'id': supabase_user['id'],
                        'supabase_user_id': supabase_user['id'],
                        'email': email,
                        'first_name': first_name,
                        'last_name': last_name
                    }
                else:
                    user_profile = result.data[0]
            except Exception as e:
                logging.error(f"Profile creation error: {str(e)}")
                # Return success even if profile creation fails
                user_profile = {
                    'id': supabase_user['id'],
                    'supabase_user_id': supabase_user['id'],
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name
                }
        else:
            return jsonify({'error': 'Database connection failed'}), 500
        
        # Generate JWT tokens
        access_token = create_access_token(identity=user_profile['id'])
        refresh_token = create_refresh_token(identity=user_profile['id'])
        
        return jsonify({
            'message': 'User created successfully',
            'user': user_profile,
            'access_token': access_token,
            'refresh_token': refresh_token
        }), 201
        
    except Exception as e:
        logging.error(f"Signup error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/signin', methods=['POST'])
def signin():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        # Validate email format
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Authenticate with Supabase
        supabase_user = auth_service.sign_in_user(email, password)
        if not supabase_user:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Get user profile from Supabase
        supabase = get_supabase_client()
        if supabase:
            result = supabase.table('user_profiles').select('*').eq('supabase_user_id', supabase_user['id']).execute()
            if not result.data:
                return jsonify({'error': 'User profile not found'}), 404
            
            user_profile = result.data[0]
        else:
            return jsonify({'error': 'Database connection failed'}), 500
        
        # Check if user is active
        if not user_profile.get('is_active', True):
            return jsonify({'error': 'Account is deactivated'}), 403
        
        # Generate JWT tokens
        access_token = create_access_token(identity=user_profile['id'])
        refresh_token = create_refresh_token(identity=user_profile['id'])
        
        return jsonify({
            'message': 'Login successful',
            'user': user_profile,
            'access_token': access_token,
            'refresh_token': refresh_token
        }), 200
        
    except Exception as e:
        logging.error(f"Signin error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/signout', methods=['POST'])
@jwt_required()
def signout():
    """User logout endpoint"""
    try:
        # Get current user
        current_user_id = get_jwt_identity()
        supabase = get_supabase_client()
        
        if supabase:
            result = supabase.table('user_profiles').select('supabase_user_id').eq('id', current_user_id).execute()
            if result.data:
                supabase_user_id = result.data[0]['supabase_user_id']
                # Sign out from Supabase
                auth_service.sign_out_user(supabase_user_id)
        
        return jsonify({'message': 'Logout successful'}), 200
        
    except Exception as e:
        logging.error(f"Signout error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token endpoint"""
    try:
        current_user_id = get_jwt_identity()
        supabase = get_supabase_client()
        
        if supabase:
            result = supabase.table('user_profiles').select('*').eq('id', current_user_id).execute()
            if not result.data:
                return jsonify({'error': 'User not found'}), 404
            
            user_profile = result.data[0]
            
            if not user_profile.get('is_active', True):
                return jsonify({'error': 'User not found or inactive'}), 404
            
            # Generate new access token
            access_token = create_access_token(identity=user_profile['id'])
            
            return jsonify({
                'access_token': access_token,
                'user': user_profile
            }), 200
        else:
            return jsonify({'error': 'Database connection failed'}), 500
        
    except Exception as e:
        logging.error(f"Refresh token error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile endpoint"""
    try:
        current_user_id = get_jwt_identity()
        supabase = get_supabase_client()
        
        if supabase:
            result = supabase.table('user_profiles').select('*').eq('id', current_user_id).execute()
            if not result.data:
                return jsonify({'error': 'User not found'}), 404
            
            user_profile = result.data[0]
            
            return jsonify({
                'user': user_profile
            }), 200
        else:
            return jsonify({'error': 'Database connection failed'}), 500
        
    except Exception as e:
        logging.error(f"Get profile error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile endpoint"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        supabase = get_supabase_client()
        if supabase:
            # Update allowed fields
            update_data = {}
            if 'first_name' in data:
                update_data['first_name'] = data['first_name'].strip()
            if 'last_name' in data:
                update_data['last_name'] = data['last_name'].strip()
            if 'phone_number' in data:
                update_data['phone_number'] = data['phone_number'].strip()
            if 'date_of_birth' in data:
                update_data['date_of_birth'] = data['date_of_birth']
            if 'country' in data:
                update_data['country'] = data['country'].strip()
            if 'city' in data:
                update_data['city'] = data['city'].strip()
            if 'profile_picture_url' in data:
                update_data['profile_picture_url'] = data['profile_picture_url'].strip()
            
            result = supabase.table('user_profiles').update(update_data).eq('id', current_user_id).execute()
            
            if result.data:
                return jsonify({
                    'message': 'Profile updated successfully',
                    'user': result.data[0]
                }), 200
            else:
                return jsonify({'error': 'Failed to update profile'}), 500
        else:
            return jsonify({'error': 'Database connection failed'}), 500
        
    except Exception as e:
        logging.error(f"Update profile error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password endpoint"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('current_password') or not data.get('new_password'):
            return jsonify({'error': 'Current password and new password are required'}), 400
        
        current_password = data['current_password']
        new_password = data['new_password']
        
        # Validate new password strength
        if not validate_password(new_password):
            return jsonify({'error': 'New password must be at least 8 characters long'}), 400
        
        supabase = get_supabase_client()
        if supabase:
            result = supabase.table('user_profiles').select('supabase_user_id').eq('id', current_user_id).execute()
            if result.data:
                supabase_user_id = result.data[0]['supabase_user_id']
                # Change password in Supabase
                success = auth_service.change_password(supabase_user_id, current_password, new_password)
                if not success:
                    return jsonify({'error': 'Failed to change password. Check current password.'}), 400
                
                return jsonify({'message': 'Password changed successfully'}), 200
            else:
                return jsonify({'error': 'User not found'}), 404
        else:
            return jsonify({'error': 'Database connection failed'}), 500
        
    except Exception as e:
        logging.error(f"Change password error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/confirm-email', methods=['POST'])
def confirm_email():
    """Confirm user email with token"""
    try:
        data = request.get_json()
        
        if not data or not data.get('token'):
            return jsonify({'error': 'Token is required'}), 400
        
        token = data['token']
        
        # Confirm email with Supabase
        success = auth_service.confirm_email(token)
        if not success:
            return jsonify({'error': 'Invalid or expired token'}), 400
        
        return jsonify({'message': 'Email confirmed successfully'}), 200
        
    except Exception as e:
        logging.error(f"Email confirmation error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

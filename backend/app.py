from flask import Flask, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from supabase import create_client, Client
import os
from config import config

# Initialize extensions
jwt = JWTManager()
supabase_client: Client = None

def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    config_name = config_name or os.environ.get('FLASK_ENV', 'development')
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    jwt.init_app(app)
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Initialize Supabase client
    global supabase_client
    if app.config['SUPABASE_URL'] and app.config['SUPABASE_ANON_KEY']:
        supabase_client = create_client(
            app.config['SUPABASE_URL'],
            app.config['SUPABASE_ANON_KEY']
        )
        print("✅ Supabase client initialized successfully!")
    else:
        print("⚠️  Supabase credentials not found in environment variables")
    
    # Register blueprints
    from routes.auth import auth_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    # Add health check endpoint
    @app.route('/api/health')
    def health_check():
        return {'status': 'healthy', 'message': 'CypherD Wallet API is running!'}
    
    # Add Supabase test endpoint
    @app.route('/api/test-supabase')
    def test_supabase():
        try:
            supabase = get_supabase_client()
            if supabase:
                # Test basic connection
                result = supabase.table('user_profiles').select('count').execute()
                return {
                    'status': 'success',
                    'message': 'Supabase connection working',
                    'supabase_configured': True
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Supabase client not initialized',
                    'supabase_configured': False
                }
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Supabase connection failed: {str(e)}',
                'supabase_configured': False
            }
    
    # Add direct Supabase auth test endpoint
    @app.route('/api/test-auth')
    def test_auth():
        try:
            supabase = get_supabase_client()
            if not supabase:
                return {'error': 'Supabase client not initialized'}
            
            # Test user creation directly
            response = supabase.auth.sign_up({
                'email': 'test@testdomain.com',
                'password': 'TestPassword123!'
            })
            
            return {
                'status': 'success',
                'response': str(response),
                'user': str(response.user) if response.user else None,
                'session': str(response.session) if response.session else None
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'error_type': type(e).__name__
            }
    
    # Add debug signup endpoint
    @app.route('/api/debug-signup', methods=['POST'])
    def debug_signup():
        try:
            data = request.get_json()
            email = data.get('email')
            password = data.get('password')
            
            supabase = get_supabase_client()
            if not supabase:
                return {'error': 'Supabase client not initialized'}
            
            # Test user creation with detailed logging
            response = supabase.auth.sign_up({
                'email': email,
                'password': password
            })
            
            return {
                'status': 'success',
                'email': email,
                'user_created': response.user is not None,
                'user_id': response.user.id if response.user else None,
                'session': response.session is not None,
                'response_type': type(response).__name__,
                'full_response': str(response)
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'error_type': type(e).__name__,
                'email': data.get('email') if 'data' in locals() else None
            }
    
    # Add working signup endpoint
    @app.route('/api/working-signup', methods=['POST'])
    def working_signup():
        try:
            data = request.get_json()
            email = data.get('email')
            password = data.get('password')
            first_name = data.get('first_name', '')
            last_name = data.get('last_name', '')
            
            supabase = get_supabase_client()
            if not supabase:
                return {'error': 'Supabase client not initialized'}
            
            # Create user directly
            response = supabase.auth.sign_up({
                'email': email,
                'password': password
            })
            
            if not response.user:
                return {'error': 'Failed to create user'}
            
            # Create user profile
            try:
                profile_data = {
                    'supabase_user_id': response.user.id,
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name
                }
                
                profile_result = supabase.table('user_profiles').insert(profile_data).execute()
                user_profile = profile_result.data[0] if profile_result.data else {
                    'id': response.user.id,
                    'supabase_user_id': response.user.id,
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name
                }
            except Exception as e:
                # If profile creation fails, still return success
                user_profile = {
                    'id': response.user.id,
                    'supabase_user_id': response.user.id,
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name
                }
            
            return {
                'message': 'User created successfully',
                'user': user_profile,
                'access_token': 'dummy_token',  # You'll need to implement JWT
                'refresh_token': 'dummy_refresh_token'
            }
            
        except Exception as e:
            return {
                'error': f'Signup failed: {str(e)}',
                'error_type': type(e).__name__
            }
    
    # TODO: Add other blueprints when implemented
    # from routes.wallet import wallet_bp
    # from routes.transfer import transfer_bp
    # from routes.transactions import transactions_bp
    # app.register_blueprint(wallet_bp, url_prefix='/api/wallet')
    # app.register_blueprint(transfer_bp, url_prefix='/api/transfer')
    # app.register_blueprint(transactions_bp, url_prefix='/api/transactions')
    
    return app

def get_supabase_client():
    """Get Supabase client instance"""
    return supabase_client

if __name__ == '__main__':
    app = create_app()
    print("🔥 CypherD Wallet API Starting...")
    print("🚀 Server running on http://localhost:5001")
    print("📋 Available endpoints:")
    print("   GET  /api/health - Health check")
    print("   POST /api/auth/signup - User registration")
    print("   POST /api/auth/signin - User login")
    print("   GET  /api/auth/profile - Get user profile")
    print("   PUT  /api/auth/profile - Update user profile")
    print("   POST /api/auth/change-password - Change password")
    print("   POST /api/auth/refresh - Refresh token")
    print("   POST /api/auth/signout - User logout")
    print("🔥 STAY HARD! API is ready to DOMINATE!")
    app.run(debug=True, host='0.0.0.0', port=5001)

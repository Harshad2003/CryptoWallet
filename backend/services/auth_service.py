from flask import current_app
from supabase import Client
import logging

class AuthService:
    """Service class for handling Supabase authentication"""
    
    def __init__(self):
        self.supabase_client = None
    
    def get_supabase_client(self) -> Client:
        """Get Supabase client instance"""
        if not self.supabase_client:
            from app import get_supabase_client
            self.supabase_client = get_supabase_client()
        return self.supabase_client
    
    def create_user(self, email: str, password: str) -> dict:
        """Create a new user in Supabase"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return None
            
            logging.info(f"Attempting to create user with email: {email}")
            
            # Create user in Supabase
            response = supabase.auth.sign_up({
                'email': email,
                'password': password
            })
            
            logging.info(f"Supabase response: {response}")
            
            if response.user:
                logging.info(f"User created successfully: {email}")
                return {
                    'id': response.user.id,
                    'email': response.user.email,
                    'created_at': response.user.created_at
                }
            else:
                logging.error(f"Failed to create user: {response}")
                return None
                
        except Exception as e:
            logging.error(f"Error creating user {email}: {str(e)}")
            return None
    
    def sign_in_user(self, email: str, password: str) -> dict:
        """Sign in user with Supabase"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return None
            
            # Sign in user
            response = supabase.auth.sign_in_with_password({
                'email': email,
                'password': password
            })
            
            if response.user:
                logging.info(f"User signed in successfully: {email}")
                return {
                    'id': response.user.id,
                    'email': response.user.email,
                    'last_sign_in_at': response.user.last_sign_in_at
                }
            else:
                logging.error(f"Failed to sign in user: {response}")
                return None
                
        except Exception as e:
            logging.error(f"Error signing in user {email}: {str(e)}")
            return None
    
    def sign_out_user(self, user_id: str) -> bool:
        """Sign out user from Supabase"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return False
            
            # Sign out user
            response = supabase.auth.sign_out()
            
            logging.info(f"User signed out successfully: {user_id}")
            return True
            
        except Exception as e:
            logging.error(f"Error signing out user {user_id}: {str(e)}")
            return False
    
    def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        """Change user password in Supabase"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return False
            
            # Update password
            response = supabase.auth.update_user({
                'password': new_password
            })
            
            if response.user:
                logging.info(f"Password changed successfully for user: {user_id}")
                return True
            else:
                logging.error(f"Failed to change password: {response}")
                return False
                
        except Exception as e:
            logging.error(f"Error changing password for user {user_id}: {str(e)}")
            return False
    
    def reset_password(self, email: str) -> bool:
        """Send password reset email"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return False
            
            # Send password reset email
            response = supabase.auth.reset_password_email(email)
            
            logging.info(f"Password reset email sent to: {email}")
            return True
            
        except Exception as e:
            logging.error(f"Error sending password reset email to {email}: {str(e)}")
            return False
    
    def verify_user(self, user_id: str) -> bool:
        """Verify user account"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return False
            
            # Get user and check verification status
            response = supabase.auth.get_user()
            
            if response.user and response.user.email_confirmed_at:
                logging.info(f"User verified: {user_id}")
                return True
            else:
                logging.error(f"User not verified: {user_id}")
                return False
                
        except Exception as e:
            logging.error(f"Error verifying user {user_id}: {str(e)}")
            return False
    
    def get_user_by_id(self, user_id: str) -> dict:
        """Get user information by ID"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return None
            
            # Get user
            response = supabase.auth.get_user()
            
            if response.user:
                return {
                    'id': response.user.id,
                    'email': response.user.email,
                    'created_at': response.user.created_at,
                    'last_sign_in_at': response.user.last_sign_in_at,
                    'email_confirmed_at': response.user.email_confirmed_at
                }
            else:
                return None
                
        except Exception as e:
            logging.error(f"Error getting user {user_id}: {str(e)}")
            return None
    
    def confirm_email(self, token: str) -> bool:
        """Confirm user email with token"""
        try:
            supabase = self.get_supabase_client()
            if not supabase:
                logging.error("Supabase client not initialized")
                return False
            
            # Verify the token
            response = supabase.auth.verify_otp({
                'token': token,
                'type': 'email'
            })
            
            if response.user:
                logging.info(f"Email confirmed successfully for user: {response.user.id}")
                return True
            else:
                logging.error(f"Failed to confirm email: {response}")
                return False
                
        except Exception as e:
            logging.error(f"Error confirming email: {str(e)}")
            return False

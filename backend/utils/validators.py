import re
from email_validator import validate_email as email_validator, EmailNotValidError

def validate_email(email: str) -> bool:
    """Validate email format and domain"""
    try:
        if not email or not isinstance(email, str):
            return False
        
        # Basic email regex validation (more permissive for testing)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, email):
            return False
        
        # Additional checks
        if len(email) > 254:  # RFC 5321 limit
            return False
        
        # Check for valid characters
        if not email.count('@') == 1:
            return False
        
        local_part, domain = email.split('@')
        if len(local_part) > 64:  # RFC 5321 limit
            return False
        
        if len(domain) < 2:
            return False
        
        return True
        
    except Exception:
        return False

def validate_password(password: str) -> bool:
    """Validate password strength"""
    if not password or not isinstance(password, str):
        return False
    
    # Minimum 8 characters
    if len(password) < 8:
        return False
    
    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False
    
    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False
    
    # Check for at least one digit
    if not re.search(r'\d', password):
        return False
    
    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    
    return True

def validate_ethereum_address(address: str) -> bool:
    """Validate Ethereum address format"""
    if not address or not isinstance(address, str):
        return False
    
    # Ethereum address should be 42 characters long and start with 0x
    if not re.match(r'^0x[a-fA-F0-9]{40}$', address):
        return False
    
    return True

def validate_mnemonic(mnemonic: str) -> bool:
    """Validate mnemonic phrase format"""
    if not mnemonic or not isinstance(mnemonic, str):
        return False
    
    # Split mnemonic into words
    words = mnemonic.strip().split()
    
    # Check if it has 12 or 24 words
    if len(words) not in [12, 24]:
        return False
    
    # Check if all words are valid (basic check)
    for word in words:
        if not word.isalpha() or len(word) < 3:
            return False
    
    return True

def validate_amount(amount: str) -> bool:
    """Validate amount format"""
    try:
        if not amount or not isinstance(amount, str):
            return False
        
        # Convert to float and check if positive
        amount_float = float(amount)
        return amount_float > 0
        
    except ValueError:
        return False

def validate_phone_number(phone: str) -> bool:
    """Validate phone number format"""
    if not phone or not isinstance(phone, str):
        return False
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if it has 10-15 digits
    if len(digits_only) < 10 or len(digits_only) > 15:
        return False
    
    return True

def sanitize_input(input_string: str) -> str:
    """Sanitize user input"""
    if not input_string or not isinstance(input_string, str):
        return ""
    
    # Remove leading/trailing whitespace
    sanitized = input_string.strip()
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\']', '', sanitized)
    
    return sanitized

def validate_transaction_data(data: dict) -> tuple[bool, str]:
    """Validate transaction data"""
    if not data or not isinstance(data, dict):
        return False, "Invalid data format"
    
    # Check required fields
    required_fields = ['from_address', 'to_address', 'amount']
    for field in required_fields:
        if field not in data:
            return False, f"Missing required field: {field}"
    
    # Validate addresses
    if not validate_ethereum_address(data['from_address']):
        return False, "Invalid sender address"
    
    if not validate_ethereum_address(data['to_address']):
        return False, "Invalid recipient address"
    
    # Validate amount
    if not validate_amount(str(data['amount'])):
        return False, "Invalid amount"
    
    # Check if sender and recipient are different
    if data['from_address'].lower() == data['to_address'].lower():
        return False, "Sender and recipient cannot be the same"
    
    return True, "Valid"

def validate_user_profile_data(data: dict) -> tuple[bool, str]:
    """Validate user profile data"""
    if not data or not isinstance(data, dict):
        return False, "Invalid data format"
    
    # Validate email if provided
    if 'email' in data and data['email']:
        if not validate_email(data['email']):
            return False, "Invalid email format"
    
    # Validate phone number if provided
    if 'phone_number' in data and data['phone_number']:
        if not validate_phone_number(data['phone_number']):
            return False, "Invalid phone number format"
    
    # Validate date of birth if provided
    if 'date_of_birth' in data and data['date_of_birth']:
        try:
            from datetime import datetime
            datetime.strptime(data['date_of_birth'], '%Y-%m-%d')
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"
    
    return True, "Valid"

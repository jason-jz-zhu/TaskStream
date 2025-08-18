import re
from email_validator import validate_email as email_validate, EmailNotValidError

def validate_email(email):
    """Validate email address format"""
    try:
        valid = email_validate(email)
        return True
    except EmailNotValidError:
        return False

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False
    
    # Add more password requirements here if needed
    # - At least one uppercase letter
    # - At least one lowercase letter
    # - At least one digit
    # - At least one special character
    
    return True

def validate_slug(slug):
    """Validate slug format (lowercase alphanumeric with hyphens)"""
    pattern = r'^[a-z0-9]+(?:-[a-z0-9]+)*$'
    return bool(re.match(pattern, slug)) and len(slug) <= 255

def validate_workflow_name(name):
    """Validate workflow name"""
    return bool(name and name.strip() and len(name.strip()) <= 255)

def validate_node_id(node_id):
    """Validate node ID format"""
    pattern = r'^[a-zA-Z0-9_-]+$'
    return bool(re.match(pattern, node_id)) and len(node_id) <= 255

def validate_json_schema(data, required_fields=None):
    """Basic JSON schema validation"""
    if not isinstance(data, dict):
        return False, "Data must be a JSON object"
    
    if required_fields:
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    return True, "Valid"
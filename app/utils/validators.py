import re
from email_validator import validate_email, EmailNotValidError

def validate_phone(phone):
    """Validate phone number"""
    pattern = r'^[\d\s\-\+\(\)]{10,20}$'
    return bool(re.match(pattern, phone))

def validate_required_fields(data, required_fields):
    """Validate required fields"""
    errors = []
    for field in required_fields:
        if field not in data or not str(data[field]).strip():
            errors.append({'field': field, 'message': f'{field} is required'})
    return errors

def validate_inquiry_data(data):
    """Validate inquiry form data"""
    errors = []
    
    # Required fields
    required = ['parentName', 'parentEmail', 'parentPhone', 'studentName', 
                'currentGrade', 'interestedProgram', 'inquiryType', 'message']
    
    for field in required:
        if field not in data or not str(data[field]).strip():
            errors.append({'field': field, 'message': f'{field.replace("_", " ").title()} is required'})
    
    if errors:
        return errors
    
    # Validate email
    try:
        validate_email(data['parentEmail'])
    except EmailNotValidError:
        errors.append({'field': 'parentEmail', 'message': 'Please enter a valid email'})
    
    # Validate phone
    if not validate_phone(data['parentPhone']):
        errors.append({'field': 'parentPhone', 'message': 'Please enter a valid phone number'})
    
    # Validate parent name length
    if len(data['parentName']) > 100:
        errors.append({'field': 'parentName', 'message': 'Parent name cannot exceed 100 characters'})
    
    # Validate student name length
    if len(data['studentName']) > 100:
        errors.append({'field': 'studentName', 'message': 'Student name cannot exceed 100 characters'})
    
    # Validate grade
    valid_grades = ['8th', '9th', '10th', '11th', '12th', 'Other']
    if data['currentGrade'] not in valid_grades:
        errors.append({'field': 'currentGrade', 'message': 'Please select a valid grade'})
    
    # Validate program
    valid_programs = ['Science', 'Commerce', 'Arts', 'Engineering', 'Medicine', 'Law', 'Management', 'Other']
    if data['interestedProgram'] not in valid_programs:
        errors.append({'field': 'interestedProgram', 'message': 'Please select a valid program'})
    
    # Validate inquiry type
    valid_types = ['Admission', 'Fees', 'Facilities', 'Curriculum', 'Scholarships', 'Other']
    if data['inquiryType'] not in valid_types:
        errors.append({'field': 'inquiryType', 'message': 'Please select a valid inquiry type'})
    
    # Validate message length
    if len(data['message']) < 10:
        errors.append({'field': 'message', 'message': 'Message must be at least 10 characters'})
    if len(data['message']) > 2000:
        errors.append({'field': 'message', 'message': 'Message cannot exceed 2000 characters'})
    
    return errors

def validate_login_data(data):
    """Validate login data"""
    errors = []
    
    if 'username' not in data or not str(data['username']).strip():
        errors.append({'field': 'username', 'message': 'Username is required'})
    
    if 'password' not in data or not str(data['password']).strip():
        errors.append({'field': 'password', 'message': 'Password is required'})
    
    return errors

def validate_registration_data(data):
    """Validate registration data"""
    errors = []
    
    required = ['username', 'email', 'password']
    for field in required:
        if field not in data or not str(data[field]).strip():
            errors.append({'field': field, 'message': f'{field.title()} is required'})
    
    if errors:
        return errors
    
    # Validate username length
    if len(data['username']) < 3:
        errors.append({'field': 'username', 'message': 'Username must be at least 3 characters'})
    if len(data['username']) > 30:
        errors.append({'field': 'username', 'message': 'Username cannot exceed 30 characters'})
    
    # Validate email
    try:
        validate_email(data['email'])
    except EmailNotValidError:
        errors.append({'field': 'email', 'message': 'Please enter a valid email'})
    
    # Validate password length
    if len(data['password']) < 6:
        errors.append({'field': 'password', 'message': 'Password must be at least 6 characters'})
    
    return errors

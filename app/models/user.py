import bcrypt
from datetime import datetime
from app.utils.db import get_db

class User:
    collection_name = 'users'
    
    @staticmethod
    def get_collection():
        return get_db()[User.collection_name]
    
    @staticmethod
    def hash_password(password):
        """Hash a password"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(12)).decode('utf-8')
    
    @staticmethod
    def check_password(password, hashed):
        """Check if password matches hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    @staticmethod
    def create(data):
        """Create a new user"""
        collection = User.get_collection()
        
        # Hash password
        data['password'] = User.hash_password(data['password'])
        
        # Set defaults
        data['role'] = data.get('role', 'admin')
        data['isActive'] = True
        data['createdAt'] = datetime.utcnow()
        data['updatedAt'] = datetime.utcnow()
        data['lastLogin'] = None
        
        result = collection.insert_one(data)
        data['_id'] = result.inserted_id
        return data
    
    @staticmethod
    def find_by_username(username):
        """Find user by username"""
        collection = User.get_collection()
        return collection.find_one({'username': username})
    
    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        collection = User.get_collection()
        return collection.find_one({'email': email.lower()})
    
    @staticmethod
    def find_by_id(user_id):
        """Find user by ID"""
        from bson.objectid import ObjectId
        collection = User.get_collection()
        return collection.find_one({'_id': ObjectId(user_id)})
    
    @staticmethod
    def update_last_login(user_id):
        """Update last login timestamp"""
        from bson.objectid import ObjectId
        collection = User.get_collection()
        collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'lastLogin': datetime.utcnow()}}
        )
    
    @staticmethod
    def to_json(user, include_password=False):
        """Convert user document to JSON"""
        from bson.objectid import ObjectId
        
        if user is None:
            return None
        
        result = {
            'id': str(user['_id']),
            'username': user['username'],
            'email': user['email'],
            'role': user.get('role', 'admin'),
            'isActive': user.get('isActive', True),
            'lastLogin': user['lastLogin'].isoformat() if user.get('lastLogin') else None,
            'createdAt': user['createdAt'].isoformat() if user.get('createdAt') else None,
        }
        
        if include_password:
            result['password'] = user['password']
        
        return result
    
    @staticmethod
    def exists(username=None, email=None):
        """Check if user exists"""
        collection = User.get_collection()
        query = {}
        
        if username:
            query['username'] = username
        if email:
            query['email'] = email.lower()
        
        return collection.find_one(query) is not None

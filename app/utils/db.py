from pymongo import MongoClient, ASCENDING, TEXT
from flask import current_app
import os

# Global database client
_db_client = None
_db = None

def get_db():
    """Get database connection"""
    global _db_client, _db
    
    if _db is None:
        mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/college-crm')
        _db_client = MongoClient(mongodb_uri)
        _db = _db_client.get_default_database()
        
        # Create indexes
        _create_indexes()
    
    return _db

def get_client():
    """Get MongoDB client"""
    global _db_client
    if _db_client is None:
        mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/college-crm')
        _db_client = MongoClient(mongodb_uri)
    return _db_client

def _create_indexes():
    """Create database indexes"""
    db = get_db()
    
    # Inquiries collection indexes
    inquiries = db.inquiries
    inquiries.create_index([('status', ASCENDING), ('createdAt', ASCENDING)])
    inquiries.create_index([('parentEmail', ASCENDING)])
    inquiries.create_index([('parentName', TEXT), ('studentName', TEXT)])
    
    # Users collection indexes
    users = db.users
    users.create_index([('email', ASCENDING)], unique=True)
    users.create_index([('username', ASCENDING)], unique=True)

def close_db():
    """Close database connection"""
    global _db_client
    if _db_client:
        _db_client.close()
        _db_client = None

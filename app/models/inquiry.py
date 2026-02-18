from datetime import datetime
from app.utils.db import get_db

class Inquiry:
    collection_name = 'inquiries'
    
    @staticmethod
    def get_collection():
        return get_db()[Inquiry.collection_name]
    
    @staticmethod
    def create(data):
        """Create a new inquiry"""
        collection = Inquiry.get_collection()
        
        # Set defaults
        data['status'] = 'pending'
        data['adminNotes'] = ''
        data['createdAt'] = datetime.utcnow()
        data['updatedAt'] = datetime.utcnow()
        data['contactedAt'] = None
        data['resolvedAt'] = None
        
        result = collection.insert_one(data)
        data['_id'] = result.inserted_id
        return data
    
    @staticmethod
    def find_by_id(inquiry_id):
        """Find inquiry by ID"""
        from bson.objectid import ObjectId
        collection = Inquiry.get_collection()
        return collection.find_one({'_id': ObjectId(inquiry_id)})
    
    @staticmethod
    def find_all(filters=None, sort_by='createdAt', order='desc', page=1, limit=10):
        """Find all inquiries with filters and pagination"""
        collection = Inquiry.get_collection()
        
        # Build query
        query = {}
        if filters:
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('search'):
                search_regex = {'$regex': filters['search'], '$options': 'i'}
                query['$or'] = [
                    {'parentName': search_regex},
                    {'parentEmail': search_regex},
                    {'studentName': search_regex}
                ]
        
        # Sort
        sort_order = -1 if order == 'desc' else 1
        
        # Pagination
        skip = (page - 1) * limit
        
        # Execute query
        cursor = collection.find(query).sort(sort_by, sort_order).skip(skip).limit(limit)
        inquiries = list(cursor)
        
        # Get total count
        total = collection.count_documents(query)
        
        return inquiries, total
    
    @staticmethod
    def update(inquiry_id, data):
        """Update an inquiry"""
        from bson.objectid import ObjectId
        collection = Inquiry.get_collection()
        
        # Handle status change timestamps
        set_data = {'updatedAt': datetime.utcnow()}
        
        if 'status' in data:
            set_data['status'] = data['status']
            if data['status'] == 'contacted':
                set_data['contactedAt'] = datetime.utcnow()
            if data['status'] == 'resolved':
                set_data['resolvedAt'] = datetime.utcnow()
        
        if 'adminNotes' in data:
            set_data['adminNotes'] = data['adminNotes']
        
        collection.update_one(
            {'_id': ObjectId(inquiry_id)},
            {'$set': set_data}
        )
        
        return Inquiry.find_by_id(inquiry_id)
    
    @staticmethod
    def delete(inquiry_id):
        """Delete an inquiry"""
        from bson.objectid import ObjectId
        collection = Inquiry.get_collection()
        result = collection.delete_one({'_id': ObjectId(inquiry_id)})
        return result.deleted_count > 0
    
    @staticmethod
    def count_by_status(status=None):
        """Count inquiries by status"""
        collection = Inquiry.get_collection()
        if status:
            return collection.count_documents({'status': status})
        return collection.count_documents({})
    
    @staticmethod
    def count_recent(days=7):
        """Count inquiries from last N days"""
        collection = Inquiry.get_collection()
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        return collection.count_documents({'createdAt': {'$gte': cutoff_date}})
    
    @staticmethod
    def aggregate_by_field(field):
        """Aggregate inquiries by a field"""
        collection = Inquiry.get_collection()
        pipeline = [
            {'$group': {'_id': f'${field}', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]
        return list(collection.aggregate(pipeline))
    
    @staticmethod
    def get_daily_trend(days=30):
        """Get daily inquiry count trend"""
        collection = Inquiry.get_collection()
        from datetime import timedelta
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        pipeline = [
            {'$match': {'createdAt': {'$gte': cutoff_date}}},
            {
                '$group': {
                    '_id': {
                        '$dateToString': {'format': '%Y-%m-%d', 'date': '$createdAt'}
                    },
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        return list(collection.aggregate(pipeline))
    
    @staticmethod
    def get_average_resolution_time():
        """Calculate average resolution time in days"""
        collection = Inquiry.get_collection()
        
        pipeline = [
            {
                '$match': {
                    'status': 'resolved',
                    'resolvedAt': {'$exists': True}
                }
            },
            {
                '$project': {
                    'resolutionTime': {
                        '$divide': [
                            {'$subtract': ['$resolvedAt', '$createdAt']},
                            1000 * 60 * 60 * 24  # Convert to days
                        ]
                    }
                }
            },
            {
                '$group': {
                    '_id': None,
                    'average': {'$avg': '$resolutionTime'}
                }
            }
        ]
        
        result = list(collection.aggregate(pipeline))
        if result and result[0].get('average'):
            return round(result[0]['average'], 1)
        return 0
    
    @staticmethod
    def to_json(inquiry):
        """Convert inquiry document to JSON"""
        if inquiry is None:
            return None
        
        return {
            '_id': str(inquiry['_id']),
            'parentName': inquiry['parentName'],
            'parentEmail': inquiry['parentEmail'],
            'parentPhone': inquiry['parentPhone'],
            'studentName': inquiry['studentName'],
            'currentGrade': inquiry['currentGrade'],
            'interestedProgram': inquiry['interestedProgram'],
            'inquiryType': inquiry['inquiryType'],
            'message': inquiry['message'],
            'status': inquiry.get('status', 'pending'),
            'adminNotes': inquiry.get('adminNotes', ''),
            'createdAt': inquiry['createdAt'].isoformat() if inquiry.get('createdAt') else None,
            'updatedAt': inquiry['updatedAt'].isoformat() if inquiry.get('updatedAt') else None,
            'contactedAt': inquiry['contactedAt'].isoformat() if inquiry.get('contactedAt') else None,
            'resolvedAt': inquiry['resolvedAt'].isoformat() if inquiry.get('resolvedAt') else None,
        }

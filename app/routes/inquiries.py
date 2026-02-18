from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import csv
import io

from app.models.inquiry import Inquiry
from app.utils.validators import validate_inquiry_data

inquiries_bp = Blueprint('inquiries', __name__)

# Create a separate limiter for inquiry submissions
inquiry_limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[]
)

@inquiries_bp.route('', methods=['POST'])
@inquiry_limiter.limit("5 per hour")
def create_inquiry():
    """Create a new inquiry (public endpoint with rate limiting)"""
    data = request.get_json()
    
    # Validate input
    errors = validate_inquiry_data(data)
    if errors:
        return jsonify({
            'success': False,
            'message': 'Validation failed',
            'errors': errors
        }), 400
    
    # Create inquiry
    inquiry_data = {
        'parentName': data['parentName'].strip(),
        'parentEmail': data['parentEmail'].strip().lower(),
        'parentPhone': data['parentPhone'].strip(),
        'studentName': data['studentName'].strip(),
        'currentGrade': data['currentGrade'],
        'interestedProgram': data['interestedProgram'],
        'inquiryType': data['inquiryType'],
        'message': data['message'].strip()
    }
    
    inquiry = Inquiry.create(inquiry_data)
    
    return jsonify({
        'success': True,
        'message': 'Inquiry submitted successfully',
        'data': Inquiry.to_json(inquiry)
    }), 201

@inquiries_bp.route('', methods=['GET'])
@jwt_required()
def get_inquiries():
    """Get all inquiries (admin only)"""
    # Get query parameters
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    sort_by = request.args.get('sortBy', 'createdAt')
    order = request.args.get('order', 'desc')
    
    # Build filters
    filters = {}
    if status in ['pending', 'contacted', 'resolved']:
        filters['status'] = status
    if search:
        filters['search'] = search
    
    # Get inquiries
    inquiries, total = Inquiry.find_all(
        filters=filters,
        sort_by=sort_by,
        order=order,
        page=page,
        limit=limit
    )
    
    # Calculate pagination
    pages = (total + limit - 1) // limit
    
    return jsonify({
        'success': True,
        'data': [Inquiry.to_json(inquiry) for inquiry in inquiries],
        'pagination': {
            'page': page,
            'limit': limit,
            'total': total,
            'pages': pages
        }
    })

@inquiries_bp.route('/<inquiry_id>', methods=['GET'])
@jwt_required()
def get_inquiry(inquiry_id):
    """Get a single inquiry by ID"""
    inquiry = Inquiry.find_by_id(inquiry_id)
    
    if not inquiry:
        return jsonify({
            'success': False,
            'message': 'Inquiry not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': Inquiry.to_json(inquiry)
    })

@inquiries_bp.route('/<inquiry_id>', methods=['PUT'])
@jwt_required()
def update_inquiry(inquiry_id):
    """Update an inquiry"""
    data = request.get_json()
    
    # Check if inquiry exists
    inquiry = Inquiry.find_by_id(inquiry_id)
    if not inquiry:
        return jsonify({
            'success': False,
            'message': 'Inquiry not found'
        }), 404
    
    # Validate status if provided
    if 'status' in data and data['status'] not in ['pending', 'contacted', 'resolved']:
        return jsonify({
            'success': False,
            'message': 'Invalid status value'
        }), 400
    
    # Validate admin notes if provided
    if 'adminNotes' in data and len(data['adminNotes']) > 1000:
        return jsonify({
            'success': False,
            'message': 'Notes cannot exceed 1000 characters'
        }), 400
    
    # Build update data
    update_data = {}
    if 'status' in data:
        update_data['status'] = data['status']
    if 'adminNotes' in data:
        update_data['adminNotes'] = data['adminNotes']
    
    # Update inquiry
    updated_inquiry = Inquiry.update(inquiry_id, update_data)
    
    return jsonify({
        'success': True,
        'message': 'Inquiry updated successfully',
        'data': Inquiry.to_json(updated_inquiry)
    })

@inquiries_bp.route('/<inquiry_id>', methods=['DELETE'])
@jwt_required()
def delete_inquiry(inquiry_id):
    """Delete an inquiry"""
    # Check if inquiry exists
    inquiry = Inquiry.find_by_id(inquiry_id)
    if not inquiry:
        return jsonify({
            'success': False,
            'message': 'Inquiry not found'
        }), 404
    
    # Delete inquiry
    Inquiry.delete(inquiry_id)
    
    return jsonify({
        'success': True,
        'message': 'Inquiry deleted successfully'
    })

@inquiries_bp.route('/export/csv', methods=['GET'])
@jwt_required()
def export_csv():
    """Export inquiries to CSV"""
    status = request.args.get('status', '')
    
    # Build filters
    filters = {}
    if status in ['pending', 'contacted', 'resolved']:
        filters['status'] = status
    
    # Get all inquiries (no pagination for export)
    inquiries, _ = Inquiry.find_all(filters=filters, limit=10000)
    
    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write headers
    writer.writerow([
        'ID', 'Parent Name', 'Parent Email', 'Parent Phone',
        'Student Name', 'Current Grade', 'Interested Program',
        'Inquiry Type', 'Message', 'Status', 'Admin Notes',
        'Created At', 'Updated At'
    ])
    
    # Write data
    for inquiry in inquiries:
        writer.writerow([
            str(inquiry['_id']),
            inquiry['parentName'],
            inquiry['parentEmail'],
            inquiry['parentPhone'],
            inquiry['studentName'],
            inquiry['currentGrade'],
            inquiry['interestedProgram'],
            inquiry['inquiryType'],
            inquiry['message'],
            inquiry.get('status', 'pending'),
            inquiry.get('adminNotes', ''),
            inquiry['createdAt'].isoformat() if inquiry.get('createdAt') else '',
            inquiry['updatedAt'].isoformat() if inquiry.get('updatedAt') else ''
        ])
    
    # Create response
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename=inquiries-{__import__("datetime").datetime.utcnow().strftime("%Y-%m-%d")}.csv'
        }
    )

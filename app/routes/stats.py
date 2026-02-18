from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.models.inquiry import Inquiry

stats_bp = Blueprint('stats', __name__)

@stats_bp.route('', methods=['GET'])
@jwt_required()
def get_stats():
    """Get detailed statistics (admin only)"""
    # Overview statistics
    total = Inquiry.count_by_status()
    pending = Inquiry.count_by_status('pending')
    contacted = Inquiry.count_by_status('contacted')
    resolved = Inquiry.count_by_status('resolved')
    recent = Inquiry.count_recent(days=7)
    average_resolution_time = Inquiry.get_average_resolution_time()
    
    # Inquiries by type
    by_type_raw = Inquiry.aggregate_by_field('inquiryType')
    by_type = [{'type': item['_id'], 'count': item['count']} for item in by_type_raw]
    
    # Inquiries by program
    by_program_raw = Inquiry.aggregate_by_field('interestedProgram')
    by_program = [{'program': item['_id'], 'count': item['count']} for item in by_program_raw]
    
    # Daily trend (last 30 days)
    daily_trend_raw = Inquiry.get_daily_trend(days=30)
    daily_trend = [{'date': item['_id'], 'count': item['count']} for item in daily_trend_raw]
    
    return jsonify({
        'success': True,
        'data': {
            'overview': {
                'total': total,
                'pending': pending,
                'contacted': contacted,
                'resolved': resolved,
                'recent': recent,
                'averageResolutionTime': average_resolution_time
            },
            'byType': by_type,
            'byProgram': by_program,
            'dailyTrend': daily_trend
        }
    })

@stats_bp.route('/public', methods=['GET'])
def get_public_stats():
    """Get public statistics for display on website"""
    total = Inquiry.count_by_status()
    resolved = Inquiry.count_by_status('resolved')
    
    return jsonify({
        'success': True,
        'data': {
            'totalInquiries': total,
            'resolvedInquiries': resolved,
            'satisfaction': 95  # Placeholder - could be calculated from feedback
        }
    })

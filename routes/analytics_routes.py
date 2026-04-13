"""
analytics_routes.py - Analytics API Routes
============================================
Defines the HTTP endpoints for analytics:
- GET /api/analytics         → Get analytics for all URLs
- GET /api/analytics/<code>  → Get analytics for a specific URL
- GET /api/analytics/<code>/hourly → Get hourly click distribution

These endpoints are consumed by the Streamlit dashboard.
"""

from flask import Blueprint, jsonify
from services.analytics_service import (
    get_all_analytics,
    get_url_analytics,
    get_clicks_by_hour,
)

# Create a Blueprint for analytics routes
analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/api/analytics", methods=["GET"])
def all_analytics():
    """
    GET /api/analytics - Get analytics for all URLs.

    Response:
    {
        "total_urls": 42,
        "total_clicks": 1500,
        "top_urls": [...],
        "clicks_over_time": {"2026-04-01": 10, "2026-04-02": 15, ...},
        "all_urls": [...]
    }
    """
    data = get_all_analytics()
    return jsonify(data), 200


@analytics_bp.route("/api/analytics/<short_code>", methods=["GET"])
def url_analytics(short_code):
    """
    GET /api/analytics/<short_code> - Get analytics for a specific URL.

    Response:
    {
        "url": { ... },
        "total_clicks": 150,
        "clicks_by_date": {"2026-04-01": 10, ...},
        "recent_clicks": [...]
    }
    """
    data = get_url_analytics(short_code)

    if data is None:
        return jsonify({"error": "URL not found"}), 404

    return jsonify(data), 200


@analytics_bp.route("/api/analytics/<short_code>/hourly", methods=["GET"])
def hourly_analytics(short_code):
    """
    GET /api/analytics/<short_code>/hourly - Get clicks by hour of day.

    Response:
    {
        "clicks_by_hour": {"0": 5, "1": 2, ..., "23": 10}
    }
    """
    data = get_clicks_by_hour(short_code)

    if data is None:
        return jsonify({"error": "URL not found"}), 404

    return jsonify({"clicks_by_hour": data}), 200

"""
url_routes.py - URL Shortening & Redirection Routes
=====================================================
Defines the HTTP endpoints for:
- POST /shorten     → Create a new short URL
- GET /<short_code> → Redirect to original URL
- DELETE /<short_code> → Delete a short URL

What is a Blueprint?
- A Blueprint is a way to organize routes in Flask
- Instead of putting all routes in app.py, we group them logically
- This makes the code modular and easier to maintain
"""

from flask import Blueprint, request, jsonify, redirect, abort
from services.url_service import (
    create_short_url,
    get_url_by_code,
    check_url_expired,
    record_click,
    delete_url,
)

# Create a Blueprint for URL-related routes
url_bp = Blueprint("url", __name__)


@url_bp.route("/shorten", methods=["POST"])
def shorten_url():
    """
    POST /shorten - Create a new short URL.

    Request Body (JSON):
    {
        "long_url": "https://example.com/very/long/path",
        "custom_alias": "my-link",        // optional
        "expires_in_hours": 24            // optional
    }

    Response (201 Created):
    {
        "short_url": "http://localhost:5000/abc123",
        "short_code": "abc123",
        "long_url": "https://example.com/very/long/path",
        ...
    }
    """
    # Parse JSON from request body
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    # Extract fields
    long_url = data.get("long_url")
    custom_alias = data.get("custom_alias")
    expires_in_hours = data.get("expires_in_hours")

    # Call the service to create the short URL
    result, status_code = create_short_url(long_url, custom_alias, expires_in_hours)

    # If it was successful, add the full short URL to the response
    if status_code == 201:
        host = request.host_url.rstrip("/")
        result["short_url"] = f"{host}/{result['short_code']}"

    return jsonify(result), status_code


@url_bp.route("/<short_code>", methods=["GET"])
def redirect_url(short_code):
    """
    GET /<short_code> - Redirect to the original URL.

    How it works:
    1. Look up the short code in the database
    2. Check if the link has expired
    3. Record the click (analytics)
    4. Redirect the user to the original URL

    HTTP 302 = Temporary Redirect
    - Tells the browser "go to this other URL instead"
    - Browser follows the redirect automatically
    """
    # Step 1: Look up the URL
    url_obj = get_url_by_code(short_code)

    if not url_obj:
        return jsonify({"error": "Short URL not found"}), 404

    # Step 2: Check if expired
    if check_url_expired(url_obj):
        return jsonify({"error": "This short URL has expired"}), 410  # 410 Gone

    # Step 3: Record the click
    ip_address = request.remote_addr
    user_agent = request.headers.get("User-Agent", "")[:500]  # Limit length
    record_click(url_obj, ip_address, user_agent)

    # Step 4: Redirect to original URL
    return redirect(url_obj.long_url, code=302)


@url_bp.route("/<short_code>", methods=["DELETE"])
def remove_url(short_code):
    """
    DELETE /<short_code> - Delete a short URL and all its analytics.

    Response (200):
    { "message": "URL deleted successfully" }
    """
    success = delete_url(short_code)

    if not success:
        return jsonify({"error": "Short URL not found"}), 404

    return jsonify({"message": "URL deleted successfully"}), 200

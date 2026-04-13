"""
app.py - Main Flask Application
==================================
This is the entry point of our URL Shortener backend.

What happens here:
1. Create the Flask app
2. Load configuration
3. Initialize the database
4. Register route blueprints
5. Start the server

How to run:
    python app.py
"""

from flask import Flask
from config import Config
from models import db
from routes.url_routes import url_bp
from routes.analytics_routes import analytics_bp


def create_app():
    """
    Application Factory Pattern.

    Why use a factory?
    - Makes it easy to create multiple app instances (for testing)
    - Keeps global state clean
    - Industry best practice for Flask apps
    """
    # Step 1: Create the Flask app
    app = Flask(__name__)

    # Step 2: Load configuration from config.py
    app.config.from_object(Config)

    # Step 3: Initialize the database with the app
    db.init_app(app)

    # Step 4: Register Blueprints (route groups)
    # url_bp handles: POST /shorten, GET /<short_code>
    app.register_blueprint(url_bp)

    # analytics_bp handles: GET /api/analytics, GET /api/analytics/<code>
    app.register_blueprint(analytics_bp)

    # Step 5: Create database tables if they don't exist
    with app.app_context():
        db.create_all()

    return app


# Create the app instance
app = create_app()


# --- Health Check Endpoint ---
@app.route("/api/health", methods=["GET"])
def health_check():
    """Simple endpoint to verify the server is running."""
    return {"status": "healthy", "message": "URL Shortener API is running!"}, 200


# --- Run the Server ---
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Smart URL Shortener - Backend Server")
    print("=" * 60)
    print(f"   Server:    http://{Config.FLASK_HOST}:{Config.FLASK_PORT}")
    print(f"   Database:  {Config.DB_NAME}@{Config.DB_HOST}")
    print(f"   Debug:     {Config.FLASK_DEBUG}")
    print("=" * 60)
    print("\nEndpoints:")
    print("   POST /shorten              -> Create short URL")
    print("   GET  /<short_code>         -> Redirect to original")
    print("   GET  /api/analytics        -> All analytics")
    print("   GET  /api/analytics/<code> -> URL-specific analytics")
    print("   GET  /api/health           -> Health check")
    print("=" * 60 + "\n")

    app.run(
        host=Config.FLASK_HOST,
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG,
    )

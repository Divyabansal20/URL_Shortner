"""
models.py - Database Models (SQLAlchemy ORM)
=============================================
Defines the structure of our database tables as Python classes.

What is an ORM?
- ORM = Object Relational Mapper
- Instead of writing raw SQL, we define Python classes
- Each class = a database table
- Each instance = a row in that table
- SQLAlchemy translates Python operations into SQL queries
"""

from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

# Create the SQLAlchemy instance
# This will be initialized with the Flask app in app.py
db = SQLAlchemy()


class URL(db.Model):
    """
    URL Model - Represents a shortened URL.

    This table stores the mapping between short codes and original URLs.
    Think of it as a dictionary: short_code → long_url
    """

    __tablename__ = "urls"

    # Primary key - auto-incrementing integer
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # The short code (e.g., 'abc123') - must be unique
    short_code = db.Column(db.String(10), unique=True, nullable=False, index=True)

    # The original long URL
    long_url = db.Column(db.Text, nullable=False)

    # Optional custom alias (e.g., 'my-portfolio')
    custom_alias = db.Column(db.String(50), unique=True, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = db.Column(db.DateTime, nullable=True)

    # Click counter (denormalized for fast reads)
    click_count = db.Column(db.Integer, default=0)

    # Relationship: one URL can have many clicks
    # 'backref' creates a reverse reference: click.url → the URL object
    # 'lazy=True' means clicks are loaded only when accessed
    clicks = db.relationship("Click", backref="url", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        """Convert the URL object to a dictionary (for JSON responses)."""
        return {
            "id": self.id,
            "short_code": self.short_code,
            "long_url": self.long_url,
            "custom_alias": self.custom_alias,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "click_count": self.click_count,
        }

    def __repr__(self):
        return f"<URL {self.short_code} → {self.long_url[:50]}>"


class Click(db.Model):
    """
    Click Model - Represents a single click event.

    Every time someone visits a short URL, we create a Click record.
    This allows us to track detailed analytics like:
    - When was it clicked?
    - From which IP address?
    - What browser/device was used?
    """

    __tablename__ = "clicks"

    # Primary key
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Foreign key - links this click to a specific URL
    url_id = db.Column(db.Integer, db.ForeignKey("urls.id"), nullable=False)

    # When the click happened
    clicked_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Visitor information (optional)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)

    def to_dict(self):
        """Convert the Click object to a dictionary."""
        return {
            "id": self.id,
            "url_id": self.url_id,
            "clicked_at": self.clicked_at.isoformat() if self.clicked_at else None,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
        }

    def __repr__(self):
        return f"<Click url_id={self.url_id} at {self.clicked_at}>"

"""
url_service.py - URL Business Logic
=====================================
Contains all the business logic for URL operations:
- Generating short codes
- Handling collisions
- Creating shortened URLs
- Looking up URLs for redirection

Why separate services from routes?
- Routes handle HTTP (requests/responses)
- Services handle business logic (the actual work)
- This makes code reusable and testable
"""

import string
import random
from datetime import datetime, timedelta, timezone
from models import db, URL, Click


def generate_short_code(length=6):
    """
    Generate a random short code.

    How it works:
    - We pick random characters from: a-z, A-Z, 0-9
    - That's 62 possible characters per position
    - With 6 positions: 62^6 = 56.8 billion combinations
    - Collision probability is extremely low

    Args:
        length: Number of characters in the short code (default: 6)

    Returns:
        A random string like 'aB3xZ9'
    """
    characters = string.ascii_letters + string.digits  # a-z, A-Z, 0-9
    return "".join(random.choices(characters, k=length))


def create_short_url(long_url, custom_alias=None, expires_in_hours=None):
    """
    Create a new shortened URL.

    This function:
    1. Validates the input
    2. Handles custom aliases or generates a random code
    3. Handles collisions (retries if code already exists)
    4. Saves to database
    5. Returns the created URL object

    Args:
        long_url: The original URL to shorten
        custom_alias: Optional custom alias (e.g., 'my-link')
        expires_in_hours: Optional expiry time in hours

    Returns:
        dict with URL data, or error dict

    Collision Handling:
        - Generate a random code
        - Check if it exists in the database
        - If yes, generate a new one (up to 5 retries)
        - The UNIQUE INDEX on short_code is our safety net
    """
    # --- Step 1: Validate Input ---
    if not long_url:
        return {"error": "Long URL is required"}, 400

    # Add http:// if no scheme is provided
    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url

    # --- Step 2: Handle Custom Alias ---
    if custom_alias:
        # Check if custom alias is already taken
        existing = URL.query.filter_by(custom_alias=custom_alias).first()
        if existing:
            return {"error": f"Custom alias '{custom_alias}' is already taken"}, 409
        short_code = custom_alias
    else:
        # --- Step 3: Generate Unique Short Code ---
        short_code = None
        max_retries = 5

        for attempt in range(max_retries):
            candidate = generate_short_code()
            # Check if this code already exists
            existing = URL.query.filter_by(short_code=candidate).first()
            if not existing:
                short_code = candidate
                break  # Found a unique code!

        if short_code is None:
            return {"error": "Could not generate a unique short code. Try again."}, 500

    # --- Step 4: Calculate Expiry ---
    expires_at = None
    if expires_in_hours:
        expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)

    # --- Step 5: Save to Database ---
    new_url = URL(
        short_code=short_code,
        long_url=long_url,
        custom_alias=custom_alias,
        expires_at=expires_at,
    )

    db.session.add(new_url)
    db.session.commit()

    return new_url.to_dict(), 201


def get_url_by_code(short_code):
    """
    Look up a URL by its short code.

    This is used during redirection. We search by short_code,
    which has a UNIQUE INDEX for O(1) lookup performance.

    Args:
        short_code: The short code to look up

    Returns:
        URL object if found, None otherwise
    """
    return URL.query.filter_by(short_code=short_code).first()


def check_url_expired(url_obj):
    """
    Check if a URL has expired.

    Args:
        url_obj: The URL model object

    Returns:
        True if expired, False otherwise
    """
    if url_obj.expires_at is None:
        return False  # No expiry set → never expires
    # MySQL returns timezone-naive datetimes, so we compare as naive UTC
    return datetime.utcnow() > url_obj.expires_at


def record_click(url_obj, ip_address=None, user_agent=None):
    """
    Record a click event for a URL.

    This function does TWO things:
    1. Creates a Click record (for detailed analytics)
    2. Increments the click_count on the URL (for fast total counts)

    Why both?
    - click_count gives us instant totals without counting rows
    - Click records give us detailed per-click data (time, IP, device)

    Args:
        url_obj: The URL model object that was clicked
        ip_address: Visitor's IP address
        user_agent: Visitor's browser/device info
    """
    # Create a detailed click record
    click = Click(
        url_id=url_obj.id,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.session.add(click)

    # Increment the click counter on the URL
    url_obj.click_count += 1

    # Save both changes in one transaction
    db.session.commit()


def get_all_urls():
    """
    Get all URLs from the database, ordered by creation date (newest first).

    Returns:
        List of URL dictionaries
    """
    urls = URL.query.order_by(URL.created_at.desc()).all()
    return [url.to_dict() for url in urls]


def delete_url(short_code):
    """
    Delete a URL and all its click records.

    Args:
        short_code: The short code of the URL to delete

    Returns:
        True if deleted, False if not found
    """
    url_obj = URL.query.filter_by(short_code=short_code).first()
    if not url_obj:
        return False

    db.session.delete(url_obj)
    db.session.commit()
    return True

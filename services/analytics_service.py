"""
analytics_service.py - Analytics Business Logic
=================================================
Contains all the business logic for analytics operations:
- Getting click statistics for a URL
- Getting clicks over time
- Getting most popular links
- Aggregating analytics data

This service queries the 'clicks' table for detailed data
and the 'urls' table for summary data.
"""

from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from models import db, URL, Click


def get_url_analytics(short_code):
    """
    Get detailed analytics for a specific URL.

    Returns:
        - URL info (short_code, long_url, created_at)
        - Total click count
        - List of recent clicks with timestamps
        - Clicks grouped by date

    Args:
        short_code: The short code to get analytics for

    Returns:
        dict with analytics data, or None if URL not found
    """
    url_obj = URL.query.filter_by(short_code=short_code).first()
    if not url_obj:
        return None

    # Get all clicks for this URL, ordered by time
    clicks = Click.query.filter_by(url_id=url_obj.id).order_by(Click.clicked_at.desc()).all()

    # Group clicks by date for the time-series chart
    clicks_by_date = {}
    for click in clicks:
        if click.clicked_at:
            date_key = click.clicked_at.strftime("%Y-%m-%d")
            clicks_by_date[date_key] = clicks_by_date.get(date_key, 0) + 1

    # Sort by date
    clicks_by_date = dict(sorted(clicks_by_date.items()))

    return {
        "url": url_obj.to_dict(),
        "total_clicks": url_obj.click_count,
        "clicks_by_date": clicks_by_date,
        "recent_clicks": [click.to_dict() for click in clicks[:50]],  # Last 50 clicks
    }


def get_all_analytics():
    """
    Get analytics summary for ALL URLs.

    Returns:
        - List of all URLs with their click counts
        - Overall statistics (total URLs, total clicks)
        - Top 10 most popular links
        - Clicks over the last 30 days
    """
    # All URLs, sorted by click count (most popular first)
    all_urls = URL.query.order_by(URL.click_count.desc()).all()

    # Calculate overall stats
    total_urls = len(all_urls)
    total_clicks = sum(url.click_count for url in all_urls)

    # Top 10 most popular links
    top_urls = [url.to_dict() for url in all_urls[:10]]

    # Clicks over the last 30 days (aggregated by date)
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)

    # Query: group clicks by date for the last 30 days
    daily_clicks = (
        db.session.query(
            func.date(Click.clicked_at).label("date"),
            func.count(Click.id).label("count"),
        )
        .filter(Click.clicked_at >= thirty_days_ago)
        .group_by(func.date(Click.clicked_at))
        .order_by(func.date(Click.clicked_at))
        .all()
    )

    clicks_over_time = {str(row.date): row.count for row in daily_clicks}

    return {
        "total_urls": total_urls,
        "total_clicks": total_clicks,
        "top_urls": top_urls,
        "clicks_over_time": clicks_over_time,
        "all_urls": [url.to_dict() for url in all_urls],
    }


def get_clicks_by_hour(short_code):
    """
    Get clicks grouped by hour of day for a specific URL.
    Useful for understanding when users click links.

    Args:
        short_code: The short code to analyze

    Returns:
        dict mapping hour (0-23) to click count, or None if URL not found
    """
    url_obj = URL.query.filter_by(short_code=short_code).first()
    if not url_obj:
        return None

    clicks = Click.query.filter_by(url_id=url_obj.id).all()

    clicks_by_hour = {str(h): 0 for h in range(24)}
    for click in clicks:
        if click.clicked_at:
            hour = str(click.clicked_at.hour)
            clicks_by_hour[hour] = clicks_by_hour.get(hour, 0) + 1

    return clicks_by_hour

-- ============================================
-- Smart URL Shortener - Database Schema
-- ============================================
-- Run this script to create the database and tables:
--   mysql -u root -p < schema.sql
-- ============================================

-- Create the database
CREATE DATABASE IF NOT EXISTS url_shortener;
USE url_shortener;

-- ============================================
-- Table 1: urls
-- Stores the mapping between short codes and long URLs
-- ============================================
CREATE TABLE IF NOT EXISTS urls (
    id INT AUTO_INCREMENT PRIMARY KEY,

    -- The unique short code (e.g., 'abc123')
    -- UNIQUE INDEX ensures O(1) lookup and prevents duplicates
    short_code VARCHAR(10) NOT NULL,

    -- The original long URL the user wants to shorten
    long_url TEXT NOT NULL,

    -- Optional: user can provide a custom alias like 'my-portfolio'
    custom_alias VARCHAR(50) NULL,

    -- When this short URL was created
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    -- Optional: when this link should expire (NULL = never expires)
    expires_at DATETIME NULL,

    -- Denormalized click counter for fast reads
    -- Updated via UPDATE on every redirect (avoids COUNT query on clicks table)
    click_count INT DEFAULT 0,

    -- Unique index on short_code for O(1) lookup
    UNIQUE INDEX idx_short_code (short_code),

    -- Index on custom_alias for fast lookup when user provides alias
    UNIQUE INDEX idx_custom_alias (custom_alias)
);

-- ============================================
-- Table 2: clicks
-- Stores individual click events for detailed analytics
-- Each row = one click on a short URL
-- ============================================
CREATE TABLE IF NOT EXISTS clicks (
    id INT AUTO_INCREMENT PRIMARY KEY,

    -- Foreign key linking to the urls table
    url_id INT NOT NULL,

    -- When the click happened
    clicked_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    -- IP address of the visitor (IPv4 or IPv6)
    ip_address VARCHAR(45) NULL,

    -- Browser/device info from the User-Agent header
    user_agent VARCHAR(500) NULL,

    -- Foreign key constraint with CASCADE delete
    -- If a URL is deleted, all its click records are also deleted
    FOREIGN KEY (url_id) REFERENCES urls(id) ON DELETE CASCADE,

    -- Index on url_id for fast analytics queries
    INDEX idx_url_id (url_id),

    -- Index on clicked_at for time-based analytics
    INDEX idx_clicked_at (clicked_at)
);

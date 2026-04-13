# 🔗 Smart URL Shortener with Analytics

A complete URL shortener system built with **Flask**, **MySQL**, and **Streamlit**.

## ✨ Features

- **URL Shortening** — Convert long URLs into short, unique links
- **Custom Aliases** — Use your own custom short codes
- **Link Expiry** — Set expiration times for temporary links
- **Click Tracking** — Track every click with timestamps, IP, and device info
- **Analytics Dashboard** — Beautiful Streamlit dashboard with interactive charts
- **Collision Handling** — Automatic retry mechanism for unique code generation

## 🏗️ Architecture

```
Client (Browser) → Flask API → MySQL Database
                      ↑
Streamlit Dashboard ──┘ (via HTTP API)
```

## 📁 Project Structure

```
urlShortner/
├── app.py                    # Main Flask application
├── config.py                 # Configuration (loads from .env)
├── models.py                 # SQLAlchemy database models
├── schema.sql                # Database schema (SQL)
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables
├── routes/
│   ├── url_routes.py         # URL shortening & redirect endpoints
│   └── analytics_routes.py   # Analytics API endpoints
├── services/
│   ├── url_service.py        # URL business logic
│   └── analytics_service.py  # Analytics business logic
├── streamlit_app.py          # Streamlit dashboard
└── README.md                 # This file
```

## 🚀 Setup & Installation

### Prerequisites

- Python 3.8+
- MySQL Server (running on localhost:3306)

### Step 1: Install Dependencies

```bash
cd urlShortner
pip install -r requirements.txt
```

### Step 2: Setup Database

Update the `.env` file with your MySQL credentials:

```env
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=url_shortener
```

Then run the schema:

```bash
mysql -u root -p < schema.sql
```

Or let Flask auto-create the tables (Step 3).

### Step 3: Start Flask Backend

```bash
python app.py
```

The server starts at `http://127.0.0.1:5000`

### Step 4: Start Streamlit Dashboard

Open a **new terminal** and run:

```bash
streamlit run streamlit_app.py
```

The dashboard opens at `http://localhost:8501`

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/shorten` | Create a short URL |
| `GET` | `/<short_code>` | Redirect to original URL |
| `DELETE` | `/<short_code>` | Delete a short URL |
| `GET` | `/api/analytics` | Get all analytics |
| `GET` | `/api/analytics/<code>` | Get URL-specific analytics |
| `GET` | `/api/analytics/<code>/hourly` | Get hourly click distribution |
| `GET` | `/api/health` | Health check |

### Example: Create a Short URL

```bash
curl -X POST http://127.0.0.1:5000/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://www.google.com", "custom_alias": "google"}'
```

### Example: Create with Expiry

```bash
curl -X POST http://127.0.0.1:5000/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://example.com", "expires_in_hours": 24}'
```

## 🗄️ Database Schema

### `urls` table
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-incrementing primary key |
| short_code | VARCHAR(10) | Unique short code (indexed) |
| long_url | TEXT | Original URL |
| custom_alias | VARCHAR(50) | Optional custom alias |
| created_at | DATETIME | Creation timestamp |
| expires_at | DATETIME | Optional expiry time |
| click_count | INT | Total clicks (denormalized) |

### `clicks` table
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-incrementing primary key |
| url_id | INT (FK) | References urls.id |
| clicked_at | DATETIME | Click timestamp |
| ip_address | VARCHAR(45) | Visitor IP |
| user_agent | VARCHAR(500) | Browser/device info |

## 🧠 System Design Concepts

### Collision Handling
- Random 6-char codes → 62^6 = 56.8B combinations
- Retry up to 5 times on collision
- UNIQUE INDEX as database-level safety net

### Scalability (Conceptual)
- **Redis Cache**: Cache short_code → long_url for O(1) redirects
- **Load Balancer**: Distribute traffic across multiple Flask instances
- **DB Sharding**: Partition data by short_code hash
- **Read Replicas**: Route redirect reads to replica databases

## 📝 License

This project is for educational purposes.

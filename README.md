# YouTube Data Harvesting & Warehousing

A **Streamlit** data engineering application that extracts YouTube channel, playlist, video, and comment data via the **YouTube Data API v3**, stages raw documents in **MongoDB**, migrates structured records into **PostgreSQL**, and provides interactive SQL analytics.

## Features

- **API Ingestion:** Fetch channel metadata, playlists, video statistics, and top-level comments for any YouTube Channel ID.
- **Data Lake (MongoDB):** Store raw nested channel documents in MongoDB.
- **Data Warehouse (PostgreSQL):** Normalize and migrate data into `channels`, `playlists`, `videos`, and `comments` tables.
- **SQL Analytics:** Run 10 built-in analytical queries directly from the Streamlit UI (top-viewed videos, most commented videos, average durations, channel rankings, etc.).

## Tech Stack

- **UI:** Streamlit
- **APIs & Data:** YouTube Data API v3 (`google-api-python-client`), Pandas
- **Databases:** MongoDB (`pymongo`), PostgreSQL (`psycopg2`)

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/kbr2898/Youtube-data-harvesting-mongoDB-PostgreSQL-.git
   cd Youtube-data-harvesting-mongoDB-PostgreSQL-
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Add your YOUTUBE_API_KEY, MONGODB_URI, and PostgreSQL credentials
   ```

4. **Run the application**
   ```bash
   streamlit run youtube1.py
   ```

## License

This project is licensed under the [MIT License](LICENSE).

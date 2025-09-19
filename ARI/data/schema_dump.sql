CREATE TABLE songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spotify_id TEXT UNIQUE,
        title TEXT NOT NULL,
        artist_name TEXT NOT NULL,
        album_name TEXT,
        release_date DATE,
        duration_ms INTEGER,
        popularity INTEGER,
        spotify_url TEXT,
        preview_url TEXT,
        explicit BOOLEAN DEFAULT FALSE,
        energy REAL,
        danceability REAL,
        valence REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
CREATE TABLE sqlite_sequence(name,seq);
CREATE TABLE songwriters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        normalized_name TEXT,  -- For matching variations
        genius_id TEXT,
        spotify_artist_id TEXT,
        birth_date DATE,
        nationality TEXT,
        genre TEXT,
        bio TEXT,
        image_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
CREATE TABLE publishers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        normalized_name TEXT,
        publisher_type TEXT,  -- 'major', 'independent', 'self-published'
        parent_company TEXT,
        website TEXT,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
CREATE TABLE song_credits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        song_id INTEGER NOT NULL,
        songwriter_id INTEGER NOT NULL,
        credit_type TEXT NOT NULL,  -- 'writer', 'composer', 'lyricist', 'producer'
        percentage REAL,  -- Publishing percentage if known
        confirmed BOOLEAN DEFAULT FALSE,  -- Manual verification flag
        source TEXT,  -- 'genius', 'spotify', 'manual', etc.
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (song_id) REFERENCES songs (id) ON DELETE CASCADE,
        FOREIGN KEY (songwriter_id) REFERENCES songwriters (id) ON DELETE CASCADE,
        UNIQUE(song_id, songwriter_id, credit_type)
    );
CREATE TABLE songwriter_publishers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        songwriter_id INTEGER NOT NULL,
        publisher_id INTEGER NOT NULL,
        start_date DATE,
        end_date DATE,  -- NULL if current
        deal_type TEXT,  -- 'exclusive', 'co-publishing', 'administration'
        confidence_score REAL,  -- From our publisher finder
        source TEXT,  -- 'google_search', 'manual', 'official'
        source_url TEXT,
        verified BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (songwriter_id) REFERENCES songwriters (id) ON DELETE CASCADE,
        FOREIGN KEY (publisher_id) REFERENCES publishers (id) ON DELETE CASCADE
    );
CREATE TABLE playlists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spotify_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        owner_id TEXT,
        owner_name TEXT,
        follower_count INTEGER,
        track_count INTEGER,
        public BOOLEAN DEFAULT TRUE,
        collaborative BOOLEAN DEFAULT FALSE,
        spotify_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
CREATE TABLE playlist_songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        playlist_id INTEGER NOT NULL,
        song_id INTEGER NOT NULL,
        position INTEGER,  -- Position in playlist
        added_at TIMESTAMP,
        added_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
        FOREIGN KEY (song_id) REFERENCES songs (id) ON DELETE CASCADE,
        UNIQUE(playlist_id, song_id)
    );
CREATE TABLE data_sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_name TEXT NOT NULL,  -- 'spotify', 'genius', 'google_search'
        api_key_used TEXT,
        last_accessed TIMESTAMP,
        rate_limit INTEGER,
        daily_quota INTEGER,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
CREATE TABLE search_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        songwriter_id INTEGER,
        search_query TEXT NOT NULL,
        results_found INTEGER,
        search_type TEXT,  -- 'publisher_search', 'credit_search'
        success BOOLEAN,
        error_message TEXT,
        execution_time REAL,  -- Seconds
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (songwriter_id) REFERENCES songwriters (id)
    );
CREATE INDEX idx_songs_spotify_id ON songs(spotify_id);
CREATE INDEX idx_songs_artist ON songs(artist_name);
CREATE INDEX idx_songwriters_name ON songwriters(normalized_name);
CREATE INDEX idx_publishers_name ON publishers(normalized_name);
CREATE INDEX idx_song_credits_song ON song_credits(song_id);
CREATE INDEX idx_song_credits_songwriter ON song_credits(songwriter_id);
CREATE INDEX idx_songwriter_publishers_songwriter ON songwriter_publishers(songwriter_id);
CREATE INDEX idx_songwriter_publishers_publisher ON songwriter_publishers(publisher_id);
CREATE INDEX idx_search_logs_songwriter ON search_logs(songwriter_id);
CREATE TABLE scrape_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_name TEXT,  -- e.g., "Week 1", "Monthly Update"
                scrape_date DATE NOT NULL,
                scrape_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_playlists INTEGER,
                total_songs INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
CREATE TABLE playlist_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                playlist_id INTEGER NOT NULL,
                scrape_session_id INTEGER NOT NULL,
                snapshot_date DATE NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                follower_count INTEGER,
                track_count INTEGER,
                owner_id TEXT,
                owner_name TEXT,
                public BOOLEAN DEFAULT TRUE,
                collaborative BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                FOREIGN KEY (scrape_session_id) REFERENCES scrape_sessions (id) ON DELETE CASCADE,
                UNIQUE(playlist_id, scrape_session_id)
            );
CREATE TABLE playlist_songs_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                playlist_snapshot_id INTEGER NOT NULL,
                song_id INTEGER NOT NULL,
                position INTEGER,
                added_at TIMESTAMP,
                added_by TEXT,
                scrape_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (playlist_snapshot_id) REFERENCES playlist_snapshots (id) ON DELETE CASCADE,
                FOREIGN KEY (song_id) REFERENCES songs (id) ON DELETE CASCADE,
                UNIQUE(playlist_snapshot_id, song_id)
            );
CREATE INDEX idx_scrape_sessions_date ON scrape_sessions(scrape_date);
CREATE INDEX idx_playlist_snapshots_playlist ON playlist_snapshots(playlist_id);
CREATE INDEX idx_playlist_snapshots_session ON playlist_snapshots(scrape_session_id);
CREATE INDEX idx_playlist_snapshots_date ON playlist_snapshots(snapshot_date);
CREATE INDEX idx_playlist_songs_history_snapshot ON playlist_songs_history(playlist_snapshot_id);
CREATE INDEX idx_playlist_songs_history_song ON playlist_songs_history(song_id);
CREATE INDEX idx_playlist_songs_history_date ON playlist_songs_history(scrape_date);

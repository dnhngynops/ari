-- Add missing tables for normalized artist structure and genre classification
-- These were developed later and are needed for current scripts

-- Artists table (normalized artist data)
CREATE TABLE IF NOT EXISTS artists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    normalized_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Song-Artists junction table (many-to-many relationship)
CREATE TABLE IF NOT EXISTS song_artists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id INTEGER NOT NULL,
    artist_id INTEGER NOT NULL,
    is_primary_artist BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (song_id) REFERENCES songs (id),
    FOREIGN KEY (artist_id) REFERENCES artists (id),
    UNIQUE(song_id, artist_id)
);

-- Artist genres table (from Phase 3)
CREATE TABLE IF NOT EXISTS artist_genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    artist_id INTEGER NOT NULL,
    primary_genre TEXT NOT NULL,
    confidence_score REAL NOT NULL,
    secondary_genres TEXT,
    market_segment TEXT,
    classification_method TEXT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (artist_id) REFERENCES artists (id),
    UNIQUE(artist_id)
);

-- Song genres table (from Phase 3)
CREATE TABLE IF NOT EXISTS song_genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id INTEGER NOT NULL,
    primary_genre TEXT NOT NULL,
    confidence_score REAL NOT NULL,
    secondary_genres TEXT,
    audio_features TEXT,
    artist_genres TEXT,
    classification_method TEXT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (song_id) REFERENCES songs (id),
    UNIQUE(song_id)
);

-- Producer genres table (from Phase 3)
CREATE TABLE IF NOT EXISTS producer_genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producer_id INTEGER NOT NULL,
    primary_genre TEXT NOT NULL,
    confidence_score REAL NOT NULL,
    genre_distribution TEXT NOT NULL,
    total_songs INTEGER NOT NULL,
    genre_percentage REAL NOT NULL,
    secondary_genres TEXT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (producer_id) REFERENCES songwriters (id),
    UNIQUE(producer_id)
);

-- Songwriter genres table (from Phase 3)
CREATE TABLE IF NOT EXISTS songwriter_genres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    songwriter_id INTEGER NOT NULL,
    primary_genre TEXT NOT NULL,
    confidence_score REAL NOT NULL,
    genre_distribution TEXT NOT NULL,
    total_songs INTEGER NOT NULL,
    genre_percentage REAL NOT NULL,
    secondary_genres TEXT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (songwriter_id) REFERENCES songwriters (id),
    UNIQUE(songwriter_id)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_artists_name ON artists(name);
CREATE INDEX IF NOT EXISTS idx_artists_normalized_name ON artists(normalized_name);
CREATE INDEX IF NOT EXISTS idx_song_artists_song_id ON song_artists(song_id);
CREATE INDEX IF NOT EXISTS idx_song_artists_artist_id ON song_artists(artist_id);
CREATE INDEX IF NOT EXISTS idx_artist_genres_artist_id ON artist_genres(artist_id);
CREATE INDEX IF NOT EXISTS idx_artist_genres_primary_genre ON artist_genres(primary_genre);
CREATE INDEX IF NOT EXISTS idx_song_genres_song_id ON song_genres(song_id);
CREATE INDEX IF NOT EXISTS idx_song_genres_primary_genre ON song_genres(primary_genre);
CREATE INDEX IF NOT EXISTS idx_producer_genres_producer_id ON producer_genres(producer_id);
CREATE INDEX IF NOT EXISTS idx_producer_genres_primary_genre ON producer_genres(primary_genre);
CREATE INDEX IF NOT EXISTS idx_songwriter_genres_songwriter_id ON songwriter_genres(songwriter_id);
CREATE INDEX IF NOT EXISTS idx_songwriter_genres_primary_genre ON songwriter_genres(primary_genre); 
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
CREATE TABLE artists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    normalized_name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE song_artists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id INTEGER NOT NULL,
    artist_id INTEGER NOT NULL,
    is_primary_artist BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (song_id) REFERENCES songs (id),
    FOREIGN KEY (artist_id) REFERENCES artists (id),
    UNIQUE(song_id, artist_id)
);
CREATE TABLE artist_genres (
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
CREATE TABLE song_genres (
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
CREATE TABLE producer_genres (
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
CREATE TABLE songwriter_genres (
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
CREATE TABLE playlist_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    playlist_id INTEGER NOT NULL,
                    playlist_type TEXT NOT NULL,
                    expected_size INTEGER,
                    update_frequency TEXT,
                    max_change_threshold REAL,
                    min_change_threshold REAL,
                    description TEXT,
                    last_analyzed TIMESTAMP,
                    total_scrapes INTEGER DEFAULT 0,
                    avg_change_rate REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                    UNIQUE(playlist_id)
                );
CREATE TABLE change_detection_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    playlist_id INTEGER NOT NULL,
                    snapshot_id INTEGER NOT NULL,
                    songs_added INTEGER,
                    songs_removed INTEGER,
                    songs_moved INTEGER,
                    change_percentage REAL,
                    is_anomaly BOOLEAN,
                    change_summary TEXT,
                    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                    FOREIGN KEY (snapshot_id) REFERENCES playlist_snapshots (id) ON DELETE CASCADE
                );
CREATE TABLE producers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        normalized_name TEXT NOT NULL,
        birth_date DATE,
        nationality TEXT,
        genre TEXT,
        bio TEXT,
        image_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(normalized_name)
    );
CREATE TABLE producer_credits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        song_id INTEGER NOT NULL,
        producer_id INTEGER NOT NULL,
        credit_type TEXT NOT NULL DEFAULT 'producer',
        percentage REAL,
        confirmed BOOLEAN DEFAULT FALSE,
        source TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (song_id) REFERENCES songs(id),
        FOREIGN KEY (producer_id) REFERENCES producers(id)
    );
CREATE TABLE producer_raw_content (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producer_name TEXT NOT NULL,
        producer_id INTEGER,
        url TEXT NOT NULL,
        source_type TEXT NOT NULL,
        raw_html TEXT,
        cleaned_text TEXT,
        page_title TEXT,
        meta_description TEXT,
        page_meta TEXT,
        content_length INTEGER,
        extraction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        processing_status TEXT DEFAULT 'raw',
        FOREIGN KEY (producer_id) REFERENCES producers(id),
        UNIQUE(url, producer_name)
    );
CREATE TABLE producer_profiles_enhanced (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producer_id INTEGER NOT NULL,
        real_name TEXT,
        real_name_confidence REAL,
        stage_name TEXT,
        wikipedia_url TEXT,
        official_website TEXT,
        instagram_handle TEXT,
        twitter_handle TEXT,
        youtube_channel TEXT,
        publisher TEXT,
        publisher_confidence REAL,
        manager TEXT,
        manager_confidence REAL,
        record_label TEXT,
        birth_date DATE,
        nationality TEXT,
        bio_summary TEXT,
        profile_completeness_score REAL,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (producer_id) REFERENCES producers(id),
        UNIQUE(producer_id)
    );
CREATE TABLE producer_ai_summaries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producer_name TEXT NOT NULL,
        producer_id INTEGER,
        summary_text TEXT NOT NULL,
        source_query TEXT NOT NULL,
        quality_score REAL DEFAULT 0.0,
        capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        search_session_id TEXT,
        verified BOOLEAN DEFAULT FALSE,
        active BOOLEAN DEFAULT TRUE,
        summary_metadata TEXT,
        FOREIGN KEY (producer_id) REFERENCES producers(id)
    );
CREATE TABLE IF NOT EXISTS "producer_extracted_data" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producer_name TEXT NOT NULL,
    producer_id INTEGER,
    source_url TEXT NOT NULL,
    data_type TEXT NOT NULL CHECK(data_type IN (
        'real_name', 'publisher', 'manager', 'label', 'social_handle', 
        'collaborator', 'bio_info', 'text_paragraph', 'collection_session'
    )),
    extracted_value TEXT NOT NULL,
    confidence_score REAL,
    extraction_method TEXT,
    context TEXT,
    verified BOOLEAN DEFAULT FALSE,
    extraction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (producer_id) REFERENCES producers(id)
);
CREATE TABLE discovered_publications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT NOT NULL UNIQUE,
    confidence_score REAL DEFAULT 0.5,
    discovery_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source_context TEXT,
    times_seen INTEGER DEFAULT 1,
    verified BOOLEAN DEFAULT FALSE,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE known_roster_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT NOT NULL,
                    url_pattern TEXT NOT NULL,
                    publisher_name TEXT NOT NULL,
                    publisher_type TEXT, -- 'publishing', 'management', 'label'
                    confidence_score REAL NOT NULL,
                    discovery_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_verified TIMESTAMP,
                    times_seen INTEGER DEFAULT 1,
                    verified BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE,
                    metadata TEXT,
                    UNIQUE(domain, publisher_name)
                );
CREATE TABLE publication_categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    publication_domain TEXT NOT NULL,
                    category TEXT NOT NULL, -- 'music_industry', 'general_entertainment', 'blog', etc.
                    subcategory TEXT,
                    authority_score REAL DEFAULT 0.5,
                    specialization TEXT, -- 'hip-hop', 'country', 'electronic', etc.
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(publication_domain, category)
                );
CREATE TABLE music_companies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    normalized_name TEXT NOT NULL,
                    website TEXT,
                    company_type TEXT NOT NULL, -- 'independent', 'major_label_group', 'indie_publisher', etc.
                    capabilities TEXT NOT NULL, -- JSON array: ['management', 'publishing', 'label']
                    parent_company_id INTEGER,
                    parent_company_name TEXT,
                    established_year INTEGER,
                    headquarters TEXT,
                    description TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT, -- JSON for additional info
                    FOREIGN KEY (parent_company_id) REFERENCES music_companies(id)
                );
CREATE TABLE agencies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    normalized_name TEXT NOT NULL,
                    website TEXT,
                    agency_type TEXT NOT NULL, -- 'booking', 'talent', 'literary', 'brand'
                    specialization TEXT, -- 'live_performance', 'brand_deals', 'sync', 'multi_service'
                    tier TEXT, -- 'major', 'boutique', 'regional'
                    established_year INTEGER,
                    headquarters TEXT,
                    description TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    UNIQUE(name)
                );
CREATE TABLE creator_company_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_name TEXT NOT NULL,
                    creator_type TEXT, -- 'producer', 'songwriter', 'artist'
                    company_id INTEGER NOT NULL,
                    company_name TEXT NOT NULL, -- Denormalized for easier queries
                    relationship_type TEXT NOT NULL, -- 'management', 'publishing', 'label', 'distribution'
                    relationship_status TEXT DEFAULT 'active', -- 'active', 'inactive', 'rumored'
                    start_date DATE,
                    end_date DATE,
                    is_active BOOLEAN DEFAULT TRUE,
                    source_url TEXT, -- Where we discovered this relationship
                    confidence_score REAL DEFAULT 0.5,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (company_id) REFERENCES music_companies(id)
                );
CREATE TABLE creator_agency_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_name TEXT NOT NULL,
                    creator_type TEXT, -- 'producer', 'songwriter', 'artist'
                    agency_id INTEGER NOT NULL,
                    agency_name TEXT NOT NULL, -- Denormalized for easier queries
                    representation_type TEXT NOT NULL, -- 'booking', 'brand', 'sync', 'general_talent'
                    relationship_status TEXT DEFAULT 'active',
                    start_date DATE,
                    end_date DATE,
                    is_active BOOLEAN DEFAULT TRUE,
                    source_url TEXT,
                    confidence_score REAL DEFAULT 0.5,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (agency_id) REFERENCES agencies(id)
                );
CREATE TABLE company_roster_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_id INTEGER,
                    agency_id INTEGER,
                    url TEXT NOT NULL UNIQUE,
                    page_type TEXT NOT NULL, -- 'management_roster', 'publishing_roster', 'label_roster', 'booking_roster'
                    page_title TEXT,
                    last_scraped TIMESTAMP,
                    last_updated TIMESTAMP, -- When the page content was last changed
                    creators_found INTEGER DEFAULT 0,
                    active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    CHECK ((company_id IS NOT NULL AND agency_id IS NULL) OR 
                           (company_id IS NULL AND agency_id IS NOT NULL)),
                    FOREIGN KEY (company_id) REFERENCES music_companies(id),
                    FOREIGN KEY (agency_id) REFERENCES agencies(id)
                );
CREATE TABLE dsp_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL UNIQUE,
                    dsp_category TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    creator_name TEXT,
                    page_title TEXT,
                    page_type TEXT,
                    confidence_score REAL DEFAULT 0.8,
                    is_verified BOOLEAN DEFAULT FALSE,
                    follower_count INTEGER,
                    track_count INTEGER,
                    discovery_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    notes TEXT
                );
CREATE TABLE creator_dsp_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_name TEXT NOT NULL,
                    dsp_page_id INTEGER NOT NULL,
                    relationship_type TEXT NOT NULL,
                    is_primary BOOLEAN DEFAULT FALSE,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (dsp_page_id) REFERENCES dsp_pages(id)
                );
CREATE TABLE IF NOT EXISTS "producer_urls" (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producer_name TEXT NOT NULL,
                producer_id INTEGER,
                url TEXT NOT NULL,
                url_category TEXT NOT NULL CHECK(url_category IN (
                    'social_media', 'wikipedia', 'credit_source', 'publication', 
                    'dsp_platform', 'official_website', 'google_ai_summary', 'roster_pages',
                    'dsp_artist_page', 'dsp_producer_playlist', 'dsp_songwriter_credits',
                    'dsp_playlist', 'dsp_album', 'dsp_track', 'dsp_generic', 'other'
                )),
                title TEXT,
                snippet TEXT,
                search_query TEXT,
                capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT TRUE,
                processed BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (producer_id) REFERENCES producers(id),
                UNIQUE(url, producer_name)
            );
CREATE TABLE producer_urls_targeted (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    url_category TEXT NOT NULL,
                    url_subcategory TEXT,
                    title TEXT,
                    snippet TEXT,
                    priority_score REAL DEFAULT 0.5,
                    collection_phase TEXT,  -- 'broad' or 'targeted'
                    capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processed BOOLEAN DEFAULT FALSE,
                    UNIQUE(producer_name, url)
                );
CREATE TABLE targeted_collection_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    total_urls_collected INTEGER,
                    broad_phase_urls INTEGER,
                    targeted_phase_urls INTEGER,
                    categories_found TEXT,  -- JSON string
                    collection_time_seconds REAL,
                    quality_score REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
CREATE TABLE playlist_datasets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_name TEXT NOT NULL UNIQUE,
    dataset_date TEXT NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE session_dataset_mapping (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id INTEGER NOT NULL,
    session_id INTEGER NOT NULL,
    FOREIGN KEY (dataset_id) REFERENCES playlist_datasets (id),
    FOREIGN KEY (session_id) REFERENCES scrape_sessions (id),
    UNIQUE(dataset_id, session_id)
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
CREATE INDEX idx_scrape_sessions_date ON scrape_sessions(scrape_date);
CREATE INDEX idx_playlist_snapshots_playlist ON playlist_snapshots(playlist_id);
CREATE INDEX idx_playlist_snapshots_session ON playlist_snapshots(scrape_session_id);
CREATE INDEX idx_playlist_snapshots_date ON playlist_snapshots(snapshot_date);
CREATE INDEX idx_playlist_songs_history_snapshot ON playlist_songs_history(playlist_snapshot_id);
CREATE INDEX idx_playlist_songs_history_song ON playlist_songs_history(song_id);
CREATE INDEX idx_playlist_songs_history_date ON playlist_songs_history(scrape_date);
CREATE INDEX idx_artists_name ON artists(name);
CREATE INDEX idx_artists_normalized_name ON artists(normalized_name);
CREATE INDEX idx_song_artists_song_id ON song_artists(song_id);
CREATE INDEX idx_song_artists_artist_id ON song_artists(artist_id);
CREATE INDEX idx_artist_genres_artist_id ON artist_genres(artist_id);
CREATE INDEX idx_artist_genres_primary_genre ON artist_genres(primary_genre);
CREATE INDEX idx_song_genres_song_id ON song_genres(song_id);
CREATE INDEX idx_song_genres_primary_genre ON song_genres(primary_genre);
CREATE INDEX idx_producer_genres_producer_id ON producer_genres(producer_id);
CREATE INDEX idx_producer_genres_primary_genre ON producer_genres(primary_genre);
CREATE INDEX idx_songwriter_genres_songwriter_id ON songwriter_genres(songwriter_id);
CREATE INDEX idx_songwriter_genres_primary_genre ON songwriter_genres(primary_genre);
CREATE INDEX idx_known_roster_pages_domain ON known_roster_pages(domain);
CREATE INDEX idx_known_roster_pages_publisher ON known_roster_pages(publisher_name);
CREATE INDEX idx_publication_categories_domain ON publication_categories(publication_domain);
CREATE INDEX idx_music_companies_normalized_name ON music_companies(normalized_name);
CREATE INDEX idx_music_companies_type ON music_companies(company_type);
CREATE INDEX idx_music_companies_parent ON music_companies(parent_company_id);
CREATE INDEX idx_agencies_normalized_name ON agencies(normalized_name);
CREATE INDEX idx_agencies_type ON agencies(agency_type);
CREATE INDEX idx_creator_company_creator ON creator_company_relationships(creator_name);
CREATE INDEX idx_creator_company_company ON creator_company_relationships(company_id);
CREATE INDEX idx_creator_company_type ON creator_company_relationships(relationship_type);
CREATE INDEX idx_creator_company_active ON creator_company_relationships(is_active);
CREATE INDEX idx_creator_agency_creator ON creator_agency_relationships(creator_name);
CREATE INDEX idx_creator_agency_agency ON creator_agency_relationships(agency_id);
CREATE INDEX idx_creator_agency_type ON creator_agency_relationships(representation_type);
CREATE INDEX idx_roster_pages_company ON company_roster_pages(company_id);
CREATE INDEX idx_roster_pages_agency ON company_roster_pages(agency_id);
CREATE INDEX idx_roster_pages_type ON company_roster_pages(page_type);
CREATE INDEX idx_dsp_pages_category ON dsp_pages(dsp_category);
CREATE INDEX idx_dsp_pages_platform ON dsp_pages(platform);
CREATE INDEX idx_dsp_pages_creator ON dsp_pages(creator_name);
CREATE INDEX idx_creator_dsp_creator ON creator_dsp_relationships(creator_name);
CREATE INDEX idx_producer_urls_category ON producer_urls(url_category);
CREATE INDEX idx_producer_urls_producer ON producer_urls(producer_name);
CREATE INDEX idx_producer_urls_url ON producer_urls(url);
CREATE INDEX idx_producer_urls_name ON producer_urls(producer_name);
CREATE INDEX idx_producer_raw_content_name ON producer_raw_content(producer_name);
CREATE INDEX idx_producer_extracted_data_name ON producer_extracted_data(producer_name);

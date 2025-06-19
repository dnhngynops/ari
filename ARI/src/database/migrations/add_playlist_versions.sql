-- Migration: Add playlist_versions table
-- Description: Adds a new table to better track different versions of playlists, especially for complete refresh playlists like New Music Friday

-- Create the new table
CREATE TABLE playlist_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    playlist_id INTEGER NOT NULL,
    version_date DATE NOT NULL,
    version_name TEXT NOT NULL,
    is_complete_refresh BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (playlist_id) REFERENCES playlists(id),
    UNIQUE(playlist_id, version_date)
);

-- Add index for faster lookups
CREATE INDEX idx_playlist_versions_date ON playlist_versions(version_date);
CREATE INDEX idx_playlist_versions_refresh ON playlist_versions(is_complete_refresh);

-- Add trigger to update playlist_snapshots
CREATE TRIGGER after_playlist_version_insert
AFTER INSERT ON playlist_versions
BEGIN
    UPDATE playlist_snapshots 
    SET version_id = NEW.id 
    WHERE playlist_id = NEW.playlist_id 
    AND snapshot_date = NEW.version_date;
END;

-- Add version_id column to playlist_snapshots if it doesn't exist
ALTER TABLE playlist_snapshots ADD COLUMN version_id INTEGER REFERENCES playlist_versions(id); 
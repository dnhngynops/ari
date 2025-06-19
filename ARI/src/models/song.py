"""
Data models for songs and related entities.
Provides clean interfaces for working with song data.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class Song:
    """Represents a song with all its metadata."""
    title: str
    artist_name: str
    spotify_id: Optional[str] = None
    isrc: Optional[str] = None
    album_name: Optional[str] = None
    release_date: Optional[str] = None
    duration_ms: Optional[int] = None
    popularity: Optional[int] = None
    spotify_url: Optional[str] = None
    preview_url: Optional[str] = None
    explicit: bool = False
    energy: Optional[float] = None
    danceability: Optional[float] = None
    valence: Optional[float] = None
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # Related data
    songwriters: List['Songwriter'] = field(default_factory=list)
    credits: List['SongCredit'] = field(default_factory=list)
    
    def __post_init__(self):
        """Clean and validate data after initialization."""
        if self.title:
            self.title = self.title.strip()
        if self.artist_name:
            self.artist_name = self.artist_name.strip()
    
    @classmethod
    def from_spotify_track(cls, track_data: Dict[str, Any]) -> 'Song':
        """Create a Song from Spotify track data."""
        track = track_data
        if 'track' in track_data:  # Handle playlist track format
            track = track_data['track']
        
        artists = ', '.join([artist['name'] for artist in track.get('artists', [])])
        
        return cls(
            title=track.get('name', ''),
            artist_name=artists,
            spotify_id=track.get('id'),
            album_name=track.get('album', {}).get('name'),
            release_date=track.get('album', {}).get('release_date'),
            duration_ms=track.get('duration_ms'),
            popularity=track.get('popularity'),
            spotify_url=track.get('external_urls', {}).get('spotify'),
            preview_url=track.get('preview_url'),
            explicit=track.get('explicit', False)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database insertion."""
        return {
            'title': self.title,
            'artist_name': self.artist_name,
            'spotify_id': self.spotify_id,
            'isrc': self.isrc,
            'album_name': self.album_name,
            'release_date': self.release_date,
            'duration_ms': self.duration_ms,
            'popularity': self.popularity,
            'spotify_url': self.spotify_url,
            'preview_url': self.preview_url,
            'explicit': self.explicit,
            'energy': self.energy,
            'danceability': self.danceability,
            'valence': self.valence
        }


@dataclass
class Songwriter:
    """Represents a songwriter/creator."""
    name: str
    normalized_name: Optional[str] = None
    genius_id: Optional[str] = None
    spotify_artist_id: Optional[str] = None
    birth_date: Optional[str] = None
    nationality: Optional[str] = None
    genre: Optional[str] = None
    bio: Optional[str] = None
    image_url: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Clean and normalize data."""
        if self.name:
            self.name = self.name.strip()
            if not self.normalized_name:
                self.normalized_name = self.name.lower().replace(' ', '_')


@dataclass
class SongCredit:
    """Represents a credit relationship between a song and songwriter."""
    song_id: int
    songwriter_id: int
    credit_type: str  # 'writer', 'composer', 'lyricist', 'producer'
    percentage: Optional[float] = None
    confirmed: bool = False
    source: Optional[str] = None  # 'genius', 'spotify', 'manual'
    id: Optional[int] = None
    created_at: Optional[datetime] = None


@dataclass 
class Publisher:
    """Represents a music publisher."""
    name: str
    normalized_name: Optional[str] = None
    publisher_type: Optional[str] = None  # 'major', 'independent', 'self-published'
    parent_company: Optional[str] = None
    website: Optional[str] = None
    description: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None 
#!/usr/bin/env python3
"""
Multi-Source Genre Classification System
A&R-grade precision through weighted reasoning across multiple data sources
"""

import os
import sys
import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.chartmetric_client import ChartmetricClient
from phase3.spotify_genre_client import SpotifyGenreClient
from phase3.lastfm_genre_client import LastFmGenreClient

@dataclass
class GenreClassification:
    """Individual genre classification from a specific source"""
    name: str
    confidence: float
    source: str
    source_id: Optional[str] = None
    category: str = 'unknown'  # primary, secondary, sub, community, etc.
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ArtistGenreProfile:
    """Complete genre profile for an artist across all sources"""
    artist_name: str
    artist_id: Optional[str] = None
    classifications: List[GenreClassification] = field(default_factory=list)
    confidence_score: float = 0.0
    primary_genre: Optional[str] = None
    secondary_tags: List[str] = field(default_factory=list)  # Independent secondary genre tags
    crossover_indicators: List[str] = field(default_factory=list)
    a_and_r_insights: Dict[str, Any] = field(default_factory=dict)
    source_data: Dict[str, Any] = field(default_factory=dict)
    last_updated: datetime = field(default_factory=datetime.now)

class GenreClassificationSystem:
    """
    Multi-source genre classification system for A&R-grade precision
    
    Data Sources:
    1. Chartmetric (industry standard)
    2. Spotify API (algorithmic + audio features + playlist placement)
    3. Last.fm (community consensus)
    """
    
    def __init__(self):
        # Initialize clients
        self.chartmetric_client = ChartmetricClient()
        
        # Initialize Spotify client (optional - depends on API keys)
        try:
            self.spotify_client = SpotifyGenreClient()
            self.spotify_available = True
        except Exception as e:
            print(f"   ⚠️  Spotify API not available: {e}")
            self.spotify_client = None
            self.spotify_available = False
        
        # Initialize Last.fm client (optional - works with or without API key)
        try:
            self.lastfm_client = LastFmGenreClient()
            self.lastfm_available = True
        except Exception as e:
            print(f"   ⚠️  Last.fm API not available: {e}")
            self.lastfm_client = None
            self.lastfm_available = False
        
        # HIERARCHICAL GENRE SYSTEM
        # Primary Genres (fixed, broad categories for business/A&R purposes)
        self.primary_genres = [
            'pop', 'hip-hop', 'rock', 'alternative', 'country', 
            'electronic', 'r&b', 'latin', 'folk', 'jazz', 'other'
        ]
        
        # Primary Genre Mapping Rules (detailed genre -> primary genre)
        self.primary_genre_mapping = {
            # Pop variants
            'pop': 'pop',
            'dance pop': 'pop',
            'electropop': 'pop',
            'synth pop': 'pop',
            'teen pop': 'pop',
            'power pop': 'pop',
            'art pop': 'pop',
            'baroque pop': 'pop',
            'chamber pop': 'pop',
            
            # Hip-Hop variants
            'rap': 'hip-hop',
            'hip-hop': 'hip-hop',
            'hip hop': 'hip-hop',
            'trap': 'hip-hop',
            'pop rap': 'hip-hop',
            'melodic rap': 'hip-hop',
            'conscious hip hop': 'hip-hop',
            'old school hip hop': 'hip-hop',
            'east coast hip hop': 'hip-hop',
            'west coast hip hop': 'hip-hop',
            'southern hip hop': 'hip-hop',
            'drill': 'hip-hop',
            'grime': 'hip-hop',
            
            # Rock variants
            'rock': 'rock',
            'hard rock': 'rock',
            'classic rock': 'rock',
            'progressive rock': 'rock',
            'psychedelic rock': 'rock',
            'garage rock': 'rock',
            'blues rock': 'rock',
            'folk rock': 'rock',
            'pop rock': 'rock',
            'punk rock': 'rock',
            'metal': 'rock',
            'heavy metal': 'rock',
            
            # Alternative variants
            'alternative': 'alternative',
            'alternative rock': 'alternative',
            'indie': 'alternative',
            'indie rock': 'alternative',
            'indie pop': 'alternative',
            'alternative pop': 'alternative',
            'indie folk': 'alternative',
            'shoegaze': 'alternative',
            'post-punk': 'alternative',
            'post-rock': 'alternative',
            'emo': 'alternative',
            'grunge': 'alternative',
            'new wave': 'alternative',
            'britpop': 'alternative',
            
            # Country variants
            'country': 'country',
            'country pop': 'country',
            'new country': 'country',
            'country rock': 'country',
            'americana': 'country',
            'bluegrass': 'country',
            'country folk': 'country',
            
            # Electronic variants
            'electronic': 'electronic',
            'edm': 'electronic',
            'house': 'electronic',
            'techno': 'electronic',
            'trance': 'electronic',
            'dubstep': 'electronic',
            'ambient': 'electronic',
            'drum and bass': 'electronic',
            'breakbeat': 'electronic',
            'garage': 'electronic',
            'uk garage': 'electronic',
            'future bass': 'electronic',
            'synthwave': 'electronic',
            
            # R&B variants
            'r&b': 'r&b',
            'rnb': 'r&b',
            'rhythm and blues': 'r&b',
            'soul': 'r&b',
            'neo soul': 'r&b',
            'contemporary r&b': 'r&b',
            'funk': 'r&b',
            'gospel': 'r&b',
            'motown': 'r&b',
            
            # Latin variants
            'latin': 'latin',
            'reggaeton': 'latin',
            'latin pop': 'latin',
            'latin trap': 'latin',
            'salsa': 'latin',
            'bachata': 'latin',
            'merengue': 'latin',
            'cumbia': 'latin',
            'regional mexican': 'latin',
            'mariachi': 'latin',
            
            # Folk variants
            'folk': 'folk',
            'acoustic': 'folk',
            'singer-songwriter': 'folk',
            'contemporary folk': 'folk',
            'traditional folk': 'folk',
            'celtic': 'folk',
            'world music': 'folk',
            'world': 'folk',
            
            # Jazz variants
            'jazz': 'jazz',
            'contemporary jazz': 'jazz',
            'smooth jazz': 'jazz',
            'bebop': 'jazz',
            'swing': 'jazz',
            'fusion': 'jazz',
            'latin jazz': 'jazz',
            'acid jazz': 'jazz',
        }
        
        # Enhanced source reliability weights (0.0 to 1.0)
        self.source_weights = {
            # Chartmetric (industry standard)
            'chartmetric_primary': 0.95,      # Highest reliability
            'chartmetric_secondary': 0.85,
            'chartmetric_sub': 0.75,
            'chartmetric_spotify': 0.80,      # Spotify data via Chartmetric
            
            # Spotify Direct (algorithmic)
            'spotify_direct': 0.90,           # Direct Spotify genre classification
            'spotify_audio_features': 0.70,   # Audio feature inference
            'spotify_playlist_context': 0.75, # Playlist placement analysis
            
            # Last.fm (community consensus)
            'lastfm_community': 0.65,         # Community tags
            'lastfm_consensus_strong': 0.80,  # Strong community consensus
            'lastfm_consensus_moderate': 0.65,
            'lastfm_consensus_weak': 0.50,
            
            # Chart positions (market validation)
            'chart_position': 0.90,
        }
        
        # Enhanced A&R significance mapping (now based on primary genres)
        self.ar_significance = {
            'pop': {
                'market_segment': 'Mainstream pop market',
                'radio_formats': ['Pop', 'Top 40', 'Hot AC'],
                'playlist_strategy': 'Pop playlists, mainstream appeal',
                'demographic': 'General mainstream audience',
                'signing_priority': 'High - broad market appeal'
            },
            'hip-hop': {
                'market_segment': 'Hip-hop core market',
                'radio_formats': ['Hip-hop', 'Rhythmic', 'Urban'],
                'playlist_strategy': 'Hip-hop playlists, rap-focused',
                'demographic': 'Hip-hop fans, urban demographic',
                'signing_priority': 'High - dominant streaming genre'
            },
            'rock': {
                'market_segment': 'Traditional rock market',
                'radio_formats': ['Rock', 'Alternative', 'Classic Rock'],
                'playlist_strategy': 'Rock playlists, guitar-driven focus',
                'demographic': 'Rock music fans',
                'signing_priority': 'Medium - stable but niche market'
            },
            'alternative': {
                'market_segment': 'Alternative with mainstream potential',
                'radio_formats': ['Alternative', 'Adult Alternative', 'Hot AC'],
                'playlist_strategy': 'Alternative playlists, indie crossover',
                'demographic': 'Alternative fans, college demographic',
                'signing_priority': 'Medium-High - growth potential'
            },
            'country': {
                'market_segment': 'Country music market',
                'radio_formats': ['Country', 'Country Airplay'],
                'playlist_strategy': 'Country playlists, traditional focus',
                'demographic': 'Country music fans, rural + suburban markets',
                'signing_priority': 'Medium-High - stable market'
            },
            'electronic': {
                'market_segment': 'Electronic/Dance market',
                'radio_formats': ['Dance', 'Electronic', 'Club'],
                'playlist_strategy': 'Electronic playlists, festival circuit',
                'demographic': 'Dance music fans, festival audience',
                'signing_priority': 'Medium - niche but loyal market'
            },
            'r&b': {
                'market_segment': 'R&B/Soul market',
                'radio_formats': ['R&B', 'Urban AC', 'Soul'],
                'playlist_strategy': 'R&B playlists, soul focus',
                'demographic': 'R&B fans, urban demographic',
                'signing_priority': 'Medium-High - consistent market'
            },
            'latin': {
                'market_segment': 'Latin music market',
                'radio_formats': ['Latin', 'Spanish', 'Regional Mexican'],
                'playlist_strategy': 'Latin playlists, bilingual focus',
                'demographic': 'Hispanic/Latino audience',
                'signing_priority': 'High - fastest growing market'
            },
            'folk': {
                'market_segment': 'Folk/Americana market',
                'radio_formats': ['AAA', 'Folk', 'Americana'],
                'playlist_strategy': 'Folk playlists, acoustic focus',
                'demographic': 'Folk music fans, older demographic',
                'signing_priority': 'Low-Medium - niche market'
            },
            'jazz': {
                'market_segment': 'Jazz/Contemporary market',
                'radio_formats': ['Jazz', 'Smooth Jazz', 'Contemporary Jazz'],
                'playlist_strategy': 'Jazz playlists, sophisticated audience',
                'demographic': 'Jazz enthusiasts, older demographic',
                'signing_priority': 'Low - very niche market'
            },
            'other': {
                'market_segment': 'Specialty/Experimental market',
                'radio_formats': ['Specialty', 'College Radio'],
                'playlist_strategy': 'Niche playlists, experimental focus',
                'demographic': 'Music enthusiasts, early adopters',
                'signing_priority': 'Low - experimental market'
            }
        }
        
        # Enhanced genre crossover indicators
        self.crossover_keywords = {
            'pop': ['pop', 'crossover', 'mainstream', 'radio', 'top 40'],
            'country': ['country pop', 'new country', 'country crossover', 'country radio'],
            'rap': ['pop rap', 'melodic rap', 'trap pop', 'hip-hop pop', 'rap crossover'],
            'rock': ['pop rock', 'alternative rock', 'indie rock', 'rock crossover'],
            'electronic': ['electropop', 'dance pop', 'edm pop', 'synth pop'],
            'indie': ['indie pop', 'indie rock', 'indie crossover', 'alternative'],
            'acoustic': ['acoustic pop', 'singer-songwriter', 'acoustic rock']
        }
    
    def classify_artist(self, artist_name: str, include_audio_analysis: bool = True) -> ArtistGenreProfile:
        """
        Perform comprehensive genre classification for an artist
        across all available data sources
        """
        
        profile = ArtistGenreProfile(artist_name=artist_name)
        
        print(f"🎵 MULTI-SOURCE GENRE CLASSIFICATION: {artist_name}")
        print("=" * 60)
        
        # 1. Chartmetric Classification
        print("   📊 Source 1: Chartmetric (Industry Standard)")
        chartmetric_data = self._extract_chartmetric_genres(artist_name)
        if chartmetric_data:
            profile.classifications.extend(chartmetric_data)
            profile.artist_id = chartmetric_data[0].metadata.get('artist_id')
            profile.source_data['chartmetric'] = True
        else:
            profile.source_data['chartmetric'] = False
        
        # 2. Spotify Classification
        print("   🎵 Source 2: Spotify (Algorithmic + Audio Features)")
        if self.spotify_available:
            spotify_data = self._extract_spotify_genres(artist_name, include_audio_analysis)
            if spotify_data:
                profile.classifications.extend(spotify_data)
                profile.source_data['spotify'] = True
            else:
                profile.source_data['spotify'] = False
        else:
            print("   ⚠️  Spotify API not available")
            profile.source_data['spotify'] = False
        
        # 3. Last.fm Classification
        print("   🏷️  Source 3: Last.fm (Community Consensus)")
        if self.lastfm_available:
            lastfm_data = self._extract_lastfm_genres(artist_name)
            if lastfm_data:
                profile.classifications.extend(lastfm_data)
                profile.source_data['lastfm'] = True
            else:
                profile.source_data['lastfm'] = False
        else:
            print("   ⚠️  Last.fm API not available")
            profile.source_data['lastfm'] = False
        
        # 4. Multi-Source Reasoning Engine
        print("   🧠 Applying multi-source reasoning...")
        self._apply_reasoning_engine(profile)
        
        return profile
    
    def _extract_chartmetric_genres(self, artist_name: str) -> List[GenreClassification]:
        """Extract genre classifications from Chartmetric"""
        
        classifications = []
        
        try:
            # Search for artist
            artists = self.chartmetric_client.search_artist(artist_name, limit=1)
            if not artists:
                print(f"   ❌ No Chartmetric results for {artist_name}")
                return classifications
            
            artist = artists[0]
            artist_id = artist['id']
            
            # Rate limiting
            time.sleep(2)
            
            # Get metadata
            metadata = self.chartmetric_client.get_artist_metadata(artist_id)
            if not metadata or not metadata.get('obj'):
                print(f"   ❌ No metadata for {artist_name}")
                return classifications
            
            genres = metadata['obj'].get('genres', {})
            
            # Primary genre
            primary = genres.get('primary', {})
            if primary:
                classifications.append(GenreClassification(
                    name=primary.get('name', ''),
                    confidence=self.source_weights['chartmetric_primary'],
                    source='chartmetric',
                    source_id=str(primary.get('id', '')),
                    category='primary',
                    metadata={'artist_id': artist_id, 'type': primary.get('type', '')}
                ))
            
            # Secondary genres
            secondary = genres.get('secondary', [])
            for genre in secondary:
                classifications.append(GenreClassification(
                    name=genre.get('name', ''),
                    confidence=self.source_weights['chartmetric_secondary'],
                    source='chartmetric',
                    source_id=str(genre.get('id', '')),
                    category='secondary',
                    metadata={'artist_id': artist_id, 'type': genre.get('type', '')}
                ))
            
            # Sub-genres
            sub = genres.get('sub', [])
            for genre in sub:
                source_weight = 'chartmetric_sub' if genre.get('source') == 'cm' else 'chartmetric_spotify'
                classifications.append(GenreClassification(
                    name=genre.get('name', ''),
                    confidence=self.source_weights[source_weight],
                    source=f"chartmetric_{genre.get('source', 'unknown')}",
                    source_id=str(genre.get('id', '')),
                    category='sub',
                    metadata={'artist_id': artist_id, 'type': genre.get('type', '')}
                ))
            
            print(f"   ✅ Found {len(classifications)} Chartmetric classifications")
            
        except Exception as e:
            print(f"   ❌ Error extracting Chartmetric genres: {e}")
        
        return classifications
    
    def _extract_spotify_genres(self, artist_name: str, include_audio_analysis: bool = True) -> List[GenreClassification]:
        """Extract genre classifications from Spotify"""
        
        classifications = []
        
        try:
            spotify_data = self.spotify_client.extract_comprehensive_genre_data(artist_name)
            
            if not spotify_data:
                print(f"   ❌ No Spotify data for {artist_name}")
                return classifications
            
            # Direct Spotify genres
            for genre in spotify_data.get('spotify_genres', []):
                classifications.append(GenreClassification(
                    name=genre,
                    confidence=self.source_weights['spotify_direct'],
                    source='spotify_direct',
                    category='direct',
                    metadata={
                        'artist_id': spotify_data.get('artist_id'),
                        'popularity': spotify_data.get('popularity', 0)
                    }
                ))
            
            # Audio feature inferred genres
            if include_audio_analysis and spotify_data.get('audio_profile'):
                audio_profile = spotify_data['audio_profile']
                for inferred_genre in audio_profile.get('inferred_genres', []):
                    classifications.append(GenreClassification(
                        name=inferred_genre['genre'],
                        confidence=self.source_weights['spotify_audio_features'] * inferred_genre['confidence'],
                        source='spotify_audio_features',
                        category='inferred',
                        metadata={
                            'audio_confidence': inferred_genre['confidence'],
                            'matching_features': inferred_genre['matching_features']
                        }
                    ))
            
            print(f"   ✅ Found {len(classifications)} Spotify classifications")
            
        except Exception as e:
            print(f"   ❌ Error extracting Spotify genres: {e}")
        
        return classifications
    
    def _extract_lastfm_genres(self, artist_name: str) -> List[GenreClassification]:
        """Extract genre classifications from Last.fm"""
        
        classifications = []
        
        try:
            lastfm_data = self.lastfm_client.extract_comprehensive_genre_data(artist_name)
            
            if not lastfm_data:
                print(f"   ❌ No Last.fm data for {artist_name}")
                return classifications
            
            # Community genre tags
            for genre_tag in lastfm_data.get('top_genres', []):
                # Adjust confidence based on community support
                community_confidence = min(genre_tag['confidence'], 1.0)
                
                classifications.append(GenreClassification(
                    name=genre_tag['name'],
                    confidence=self.source_weights['lastfm_community'] * community_confidence,
                    source='lastfm_community',
                    category='community',
                    metadata={
                        'community_support': genre_tag['community_support'],
                        'listeners': lastfm_data.get('listeners', 0)
                    }
                ))
            
            print(f"   ✅ Found {len(classifications)} Last.fm classifications")
            
        except Exception as e:
            print(f"   ❌ Error extracting Last.fm genres: {e}")
        
        return classifications
    
    def _apply_reasoning_engine(self, profile: ArtistGenreProfile):
        """Apply hierarchical reasoning to determine primary genre and secondary tags"""
        
        if not profile.classifications:
            return
        
        # STEP 1: Map detailed genres to primary genres and extract secondary tags
        primary_genre_votes = {}  # primary_genre -> total_weighted_score
        secondary_tag_scores = {}  # tag -> score
        
        for classification in profile.classifications:
            genre_name = classification.name.lower().strip()
            
            # Skip empty genres
            if not genre_name:
                continue
                
            # Calculate weighted score for this classification
            source_weight = self.source_weights.get(classification.source, 0.5)
            weighted_score = classification.confidence * source_weight
            
            # Check if this genre maps to a primary genre
            if genre_name in self.primary_genre_mapping:
                primary_genre = self.primary_genre_mapping[genre_name]
                
                # Add to primary genre votes
                if primary_genre not in primary_genre_votes:
                    primary_genre_votes[primary_genre] = 0.0
                primary_genre_votes[primary_genre] += weighted_score
                
            else:
                # This is a secondary tag (descriptive genre not in primary mapping)
                # Clean up the tag name
                clean_tag = self._clean_secondary_tag(genre_name)
                if clean_tag:
                    if clean_tag not in secondary_tag_scores:
                        secondary_tag_scores[clean_tag] = 0.0
                    secondary_tag_scores[clean_tag] += weighted_score
        
        # STEP 2: Determine primary genre (highest weighted score)
        if primary_genre_votes:
            # Sort by weighted score, then by genre name for consistency
            sorted_primary = sorted(primary_genre_votes.items(), 
                                  key=lambda x: (x[1], x[0]), reverse=True)
            
            profile.primary_genre = sorted_primary[0][0]
            
            # Calculate confidence as percentage of top primary genre vs total
            total_primary_score = sum(primary_genre_votes.values())
            profile.confidence_score = min(1.0, sorted_primary[0][1] / total_primary_score)
            
        else:
            # No primary genre found - classify as 'other'
            profile.primary_genre = 'other'
            profile.confidence_score = 0.5
        
        # STEP 3: Select top secondary tags (independent of primary genre)
        if secondary_tag_scores:
            # Sort by score, take top 8 tags
            sorted_tags = sorted(secondary_tag_scores.items(), 
                               key=lambda x: x[1], reverse=True)
            profile.secondary_tags = [tag for tag, score in sorted_tags[:8]]
        
        # STEP 4: Enhanced crossover detection based on secondary tags
        profile.crossover_indicators = self._detect_crossover_potential(
            profile.primary_genre, profile.secondary_tags, profile.classifications
        )
        
        # STEP 5: Generate A&R insights
        profile.a_and_r_insights = self._generate_ar_insights(
            profile.primary_genre, profile.secondary_tags, profile.confidence_score
        )
    
    def _clean_secondary_tag(self, tag: str) -> Optional[str]:
        """Clean and standardize secondary tag names"""
        
        # Remove common prefixes/suffixes that don't add value
        tag = tag.strip()
        
        # Skip very short tags
        if len(tag) < 3:
            return None
            
        # Skip overly generic tags
        generic_tags = {'music', 'songs', 'artist', 'band', 'group', 'singer', 'vocals'}
        if tag in generic_tags:
            return None
            
        # Skip country/language tags unless they're genre-relevant
        country_tags = {'american', 'british', 'english', 'canadian', 'australian'}
        if tag in country_tags:
            return None
            
        # Normalize some common variations
        tag_normalizations = {
            'r&b': 'rnb',
            'rhythm and blues': 'rnb',
            'hip hop': 'hip-hop',
            'drum and bass': 'drum-bass',
            'singer-songwriter': 'singer-songwriter',
            'alt-rock': 'alt-rock',
            'alt-pop': 'alt-pop',
            'art-pop': 'art-pop',
            'dream-pop': 'dream-pop',
            'synth-pop': 'synth-pop',
            'indie-rock': 'indie-rock',
            'indie-pop': 'indie-pop',
            'post-rock': 'post-rock',
            'post-punk': 'post-punk',
            'neo-soul': 'neo-soul',
            'new-wave': 'new-wave',
        }
        
        return tag_normalizations.get(tag, tag)
    
    def _detect_crossover_potential(self, primary_genre: str, secondary_tags: List[str], 
                                   classifications: List[GenreClassification]) -> List[str]:
        """Detect crossover potential based on secondary tags and classifications"""
        
        crossover_indicators = []
        
        # Check for crossover secondary tags
        crossover_patterns = {
            'pop-crossover': ['pop', 'mainstream', 'radio', 'crossover', 'commercial'],
            'alternative-crossover': ['indie', 'alternative', 'alt', 'underground'],
            'electronic-crossover': ['electronic', 'synth', 'digital', 'edm', 'dance'],
            'rock-crossover': ['rock', 'guitar', 'band', 'live'],
            'acoustic-crossover': ['acoustic', 'stripped', 'unplugged', 'folk'],
            'hip-hop-crossover': ['trap', 'beats', 'rap', 'urban'],
            'experimental': ['experimental', 'avant-garde', 'abstract', 'ambient'],
            'nostalgic': ['retro', 'vintage', 'classic', 'throwback', '80s', '90s'],
            'melodic': ['melodic', 'catchy', 'hooks', 'singalong'],
            'atmospheric': ['atmospheric', 'moody', 'cinematic', 'emotional']
        }
        
        # Check secondary tags against crossover patterns
        for crossover_type, keywords in crossover_patterns.items():
            if any(keyword in ' '.join(secondary_tags).lower() for keyword in keywords):
                crossover_indicators.append(crossover_type)
        
        # Check for genre diversity in classifications
        unique_sources = set(c.source for c in classifications)
        if len(unique_sources) >= 3:
            crossover_indicators.append('multi-source-validation')
        
        return crossover_indicators[:5]  # Limit to top 5 crossover indicators
    
    def _generate_ar_insights(self, primary_genre: str, secondary_tags: List[str], 
                             confidence_score: float) -> Dict[str, Any]:
        """Generate A&R insights based on primary genre and secondary tags"""
        
        # Get base insights from primary genre
        base_insights = self.ar_significance.get(primary_genre, self.ar_significance['other'])
        
        insights = {
            'primary_market_segment': base_insights['market_segment'],
            'radio_potential': base_insights['radio_formats'],
            'playlist_strategy': base_insights['playlist_strategy'],
            'target_demographic': base_insights['demographic'],
            'signing_considerations': []
        }
        
        # Add signing priority based on primary genre
        insights['signing_considerations'].append(base_insights['signing_priority'])
        
        # Enhance insights based on secondary tags
        if 'pop' in secondary_tags and primary_genre != 'pop':
            insights['signing_considerations'].append('Mainstream crossover potential')
            insights['radio_potential'].append('Pop')
            
        if 'indie' in secondary_tags or 'alternative' in secondary_tags:
            insights['signing_considerations'].append('Alternative/indie credibility')
            insights['radio_potential'].append('Alternative')
            
        if 'electronic' in secondary_tags or 'synth' in secondary_tags:
            insights['signing_considerations'].append('Electronic/digital appeal')
            insights['radio_potential'].append('Dance')
            
        if 'acoustic' in secondary_tags or 'folk' in secondary_tags:
            insights['signing_considerations'].append('Acoustic/intimate appeal')
            insights['radio_potential'].append('AAA')
            
        if 'experimental' in secondary_tags or 'avant-garde' in secondary_tags:
            insights['signing_considerations'].append('Experimental/artistic approach')
            
        # Add confidence-based insights
        if confidence_score >= 0.9:
            insights['signing_considerations'].append('High genre classification confidence')
        elif confidence_score <= 0.6:
            insights['signing_considerations'].append('Genre classification uncertainty - needs A&R review')
            
        if len(secondary_tags) > 5:
            insights['signing_considerations'].append('Versatile artist - multiple genre influences')
            
        # Remove duplicates and limit considerations
        insights['signing_considerations'] = list(set(insights['signing_considerations']))[:6]
        insights['radio_potential'] = list(set(insights['radio_potential']))[:5]
        
        return insights
    
    def display_profile(self, profile: ArtistGenreProfile):
        """Display comprehensive A&R-focused artist profile"""
        
        print(f"\n🎤 {profile.artist_name.upper()} - GENRE PROFILE")
        print("=" * 60)
        
        # Core Genre Classification
        print(f"🎯 PRIMARY GENRE: {profile.primary_genre.upper() if profile.primary_genre else 'UNKNOWN'}")
        print(f"📊 CONFIDENCE: {profile.confidence_score:.1%}")
        
        # Secondary Tags
        if profile.secondary_tags:
            print(f"🏷️  SECONDARY TAGS: {', '.join(profile.secondary_tags)}")
        
        # Crossover Indicators
        if profile.crossover_indicators:
            print(f"🔄 CROSSOVER POTENTIAL: {', '.join(profile.crossover_indicators)}")
        
        # A&R Insights
        insights = profile.a_and_r_insights
        if insights:
            print(f"\n💼 A&R INSIGHTS:")
            print(f"   🎯 Market Segment: {insights.get('primary_market_segment', 'Unknown')}")
            print(f"   📻 Radio Formats: {', '.join(insights.get('radio_potential', ['Unknown']))}")
            print(f"   🎧 Playlist Strategy: {insights.get('playlist_strategy', 'Unknown')}")
            print(f"   👥 Demographic: {insights.get('target_demographic', 'Unknown')}")
            print(f"   ⚡ Signing Considerations: {', '.join(insights.get('signing_considerations', ['Unknown']))}")
        
        # Source Data Summary
        active_sources = sum(1 for available in profile.source_data.values() if available)
        total_sources = len(profile.source_data)
        print(f"\n📊 DATA SOURCES: {active_sources}/{total_sources} active")
        
        # Classifications breakdown
        if profile.classifications:
            print(f"📋 CLASSIFICATIONS: {len(profile.classifications)} total")
            source_breakdown = {}
            for c in profile.classifications:
                if c.source not in source_breakdown:
                    source_breakdown[c.source] = 0
                source_breakdown[c.source] += 1
            
            for source, count in sorted(source_breakdown.items()):
                print(f"   - {source}: {count} classifications")
        
        print("-" * 60)

def test_multi_source_genre_classification():
    """Test the comprehensive multi-source genre classification system"""
    
    system = GenreClassificationSystem()
    
    # Test artists
    test_artists = [
        "Wunderhorse",  # Emerging artist from New Noise playlist
        # "Morgan Wallen",  # Country crossover
        # "Lil Tecca",     # Hip-hop crossover 
        # "Benson Boone"   # Pop/rock
    ]
    
    for artist_name in test_artists:
        profile = system.classify_artist(artist_name, include_audio_analysis=True)
        system.display_profile(profile)
        
        # Add delay between artists
        time.sleep(5)

if __name__ == "__main__":
    test_multi_source_genre_classification() 
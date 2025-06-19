import os
import requests
import musicbrainzngs
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_genius_api():
    """Test Genius API connection"""
    print("🎤 Testing Genius API...")
    
    token = os.getenv('GENIUS_ACCESS_TOKEN')
    if not token:
        print("❌ No Genius token found in .env file")
        return False
    
    try:
        url = "https://api.genius.com/search?q=test"
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✅ Genius API working!")
            return True
        else:
            print(f"❌ Genius API error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Genius API exception: {e}")
        return False

def test_musicbrainz_api():
    """Test MusicBrainz API connection"""
    print("\n🎵 Testing MusicBrainz API...")
    
    try:
        # Configure MusicBrainz
        musicbrainzngs.set_useragent("TestApp", "1.0", "test@example.com")
        musicbrainzngs.set_rate_limit(limit_or_interval=1.0, new_requests=1)
        
        # Simple test search
        result = musicbrainzngs.search_recordings(
            query='recording:"test" AND artist:"test"',
            limit=1
        )
        
        print("✅ MusicBrainz API working!")
        return True
    except Exception as e:
        print(f"❌ MusicBrainz API exception: {e}")
        return False

def test_spotify_api():
    """Test Spotify API connection"""
    print("\n🎧 Testing Spotify API...")
    
    client_id = os.getenv('SPOTIFY_CLIENT_ID')
    client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
    
    if not all([client_id, client_secret]):
        print("❌ Missing Spotify credentials")
        return False
    
    try:
        import spotipy
        from spotipy.oauth2 import SpotifyClientCredentials
        
        sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
            client_id=client_id, 
            client_secret=client_secret
        ))
        
        # Test with a simple search
        results = sp.search(q='test', type='track', limit=1)
        print("✅ Spotify API working!")
        return True
    except Exception as e:
        print(f"❌ Spotify API exception: {e}")
        return False

def main():
    print("🧪 API Connection Test")
    print("=" * 30)
    
    spotify_ok = test_spotify_api()
    genius_ok = test_genius_api()
    musicbrainz_ok = test_musicbrainz_api()
    
    print(f"\n📊 Results:")
    print(f"Spotify: {'✅' if spotify_ok else '❌'}")
    print(f"Genius: {'✅' if genius_ok else '❌'}")
    print(f"MusicBrainz: {'✅' if musicbrainz_ok else '❌'}")
    
    if not genius_ok:
        print(f"\n💡 Genius API Fix:")
        print(f"1. Check your .env file has: GENIUS_ACCESS_TOKEN=your_token_here")
        print(f"2. Get a new token from: https://genius.com/api-clients")
    
    if spotify_ok and musicbrainz_ok:
        print(f"\n🎯 Good news: Spotify + MusicBrainz should work fine!")
        print(f"   We can run the scraper with just these two sources.")

if __name__ == "__main__":
    main() 
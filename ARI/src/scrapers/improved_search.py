import os
import requests
from dotenv import load_dotenv
import re
import time

load_dotenv()
GENIUS_ACCESS_TOKEN = os.getenv('GENIUS_ACCESS_TOKEN')

def clean_title_for_search(title):
    """Clean song title for better searching"""
    # Remove common additions that might not match
    patterns_to_remove = [
        r'\s*-\s*Remastered.*$',
        r'\s*-\s*featured in.*$',
        r'\s*\(.*Version.*\)$',
        r'\s*\(.*Mix.*\)$',
    ]
    
    cleaned = title
    for pattern in patterns_to_remove:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
    
    return cleaned.strip()

def generate_search_queries(title, artists):
    """Generate multiple search query variations"""
    main_artist = artists[0] if artists else ''
    all_artists = ', '.join(artists)
    
    # Clean the title
    clean_title = clean_title_for_search(title)
    
    queries = []
    
    # Original approach
    queries.append(f"{title} {main_artist}")
    
    # Try with cleaned title
    if clean_title != title:
        queries.append(f"{clean_title} {main_artist}")
    
    # Try different artist combinations
    if len(artists) > 1:
        # Replace "feat." with "&"
        title_with_and = title.replace('(feat.', '&').replace(')', '').replace('(ft.', '&')
        queries.append(f"{title_with_and}")
        
        # Try just the clean title with first artist
        queries.append(f"{clean_title} {main_artist}")
        
        # Try with all artists
        queries.append(f"{clean_title} {all_artists}")
        
        # Try artist first
        queries.append(f"{main_artist} {clean_title}")
    
    # Remove duplicates while preserving order
    unique_queries = []
    for q in queries:
        if q not in unique_queries:
            unique_queries.append(q)
    
    return unique_queries

def improved_genius_search(song_title, artists, max_retries=3):
    """Improved Genius search with multiple query attempts"""
    headers = {"Authorization": f"Bearer {GENIUS_ACCESS_TOKEN}"}
    
    # Generate multiple search queries
    search_queries = generate_search_queries(song_title, artists)
    
    print(f"🔍 Searching for: {song_title} by {', '.join(artists)}")
    print(f"📝 Trying {len(search_queries)} different queries...")
    
    for i, query in enumerate(search_queries, 1):
        print(f"   Query {i}: '{query}'")
        
        try:
            url = f"https://api.genius.com/search?q={query}"
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data['response']['hits']:
                for hit in data['response']['hits'][:3]:  # Check top 3 results
                    result = hit['result']
                    result_title = result['title'].lower()
                    result_artist = result['primary_artist']['name'].lower()
                    
                    # Check if this looks like a good match
                    title_words = set(song_title.lower().split())
                    result_title_words = set(result_title.split())
                    artist_name = artists[0].lower()
                    
                    # Simple matching logic
                    title_match = len(title_words & result_title_words) > 0
                    artist_match = artist_name in result_artist or result_artist in artist_name
                    
                    if title_match and artist_match:
                        print(f"   ✅ Found match: '{result['title']}' by {result['primary_artist']['name']}")
                        
                        # Get detailed info
                        song_id = result['id']
                        song_details_response = requests.get(
                            f"https://api.genius.com/songs/{song_id}", 
                            headers=headers, 
                            timeout=10
                        )
                        song_details_response.raise_for_status()
                        song_details = song_details_response.json()['response']['song']
                        
                        # Extract credits
                        producers = song_details.get('producer_artists', [])
                        producer_names = [p['name'] for p in producers]
                        
                        writers = song_details.get('writer_artists', [])
                        writer_names = [w['name'] for w in writers]
                        
                        # Check custom performances
                        custom_performances = song_details.get('custom_performances', [])
                        for performance in custom_performances:
                            if 'writer' in performance['label'].lower():
                                writer_names.extend([a['name'] for a in performance['artists']])
                        
                        credits = {
                            'producers': ', '.join(set(producer_names)) if producer_names else 'Information not available',
                            'writers': ', '.join(set(writer_names)) if writer_names else 'Information not available',
                            'source': 'genius_improved',
                            'matched_query': query,
                            'matched_title': result['title'],
                            'matched_artist': result['primary_artist']['name']
                        }
                        
                        print(f"   📊 Found {len(set(writer_names))} writers, {len(set(producer_names))} producers")
                        return credits
            
            print(f"   ❌ No good matches for this query")
            time.sleep(0.5)  # Small delay between queries
            
        except Exception as e:
            print(f"   ⚠️ Error with query: {e}")
            continue
    
    print(f"   ❌ No matches found with any query variation")
    return None

def test_improved_search():
    """Test the improved search on known problematic songs"""
    test_cases = [
        {
            'title': 'All The Way (feat. Bailey Zimmerman)',
            'artists': ['BigXthaPlug', 'Bailey Zimmerman']
        },
        {
            'title': "Father Figure - Remastered - featured in 'Babygirl'",
            'artists': ['George Michael']
        },
        {
            'title': 'OWA OWA',
            'artists': ['Lil Tecca']
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"TEST {i}: {test['title']} by {', '.join(test['artists'])}")
        print('='*60)
        
        result = improved_genius_search(test['title'], test['artists'])
        
        if result:
            print(f"✅ SUCCESS!")
            print(f"   Writers: {result['writers']}")
            print(f"   Producers: {result['producers']}")
            print(f"   Matched: '{result['matched_title']}' by {result['matched_artist']}")
        else:
            print(f"❌ FAILED - No credits found")
        
        time.sleep(2)  # Be nice to the API

if __name__ == "__main__":
    test_improved_search() 
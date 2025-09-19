#!/usr/bin/env python3
"""
Music Industry Database API
Flask backend for the React dashboard
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime, date
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), '../../data/music_industry.db')

def get_db_connection():
    """Create database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enable column access by name
    return conn

def serialize_row(row):
    """Convert sqlite3.Row to dictionary, handling dates"""
    if row is None:
        return None
    
    result = {}
    for key in row.keys():
        value = row[key]
        if isinstance(value, (date, datetime)):
            result[key] = value.isoformat()
        else:
            result[key] = value
    return result

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': 'connected' if os.path.exists(DB_PATH) else 'not found'
    })

@app.route('/api/stats', methods=['GET'])
def get_database_stats():
    """Get overall database statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    try:
        # Get table counts
        tables = ['songs', 'songwriters', 'song_credits', 'playlists', 'playlist_songs']
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            stats[f'{table}_count'] = cursor.fetchone()[0]
        
        # Get unique artists
        cursor.execute("SELECT COUNT(DISTINCT artist_name) FROM songs")
        stats['unique_artists'] = cursor.fetchone()[0]
        
        # Get credit type breakdown
        cursor.execute("""
            SELECT credit_type, COUNT(*) as count 
            FROM song_credits 
            GROUP BY credit_type
        """)
        stats['credit_types'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Get playlist stats
        cursor.execute("SELECT name, track_count FROM playlists ORDER BY track_count DESC LIMIT 5")
        stats['top_playlists'] = [serialize_row(row) for row in cursor.fetchall()]
        
        # Get recent songs
        cursor.execute("""
            SELECT title, artist_name, created_at 
            FROM songs 
            ORDER BY created_at DESC 
            LIMIT 10
        """)
        stats['recent_songs'] = [serialize_row(row) for row in cursor.fetchall()]
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()
    
    return jsonify(stats)

@app.route('/api/songs', methods=['GET'])
def get_songs():
    """Get songs with pagination and filtering"""
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 50, type=int)
    search = request.args.get('search', '')
    artist_filter = request.args.get('artist', '')
    playlist_filter = request.args.get('playlist', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Build query with filters
        query = """
            SELECT DISTINCT s.*, 
                   GROUP_CONCAT(DISTINCT sw.name) as songwriters,
                   GROUP_CONCAT(DISTINCT sc.credit_type) as credit_types,
                   p.name as current_playlist
            FROM songs s
            LEFT JOIN song_credits sc ON s.id = sc.song_id
            LEFT JOIN songwriters sw ON sc.songwriter_id = sw.id
            LEFT JOIN playlist_songs ps ON s.id = ps.song_id
            LEFT JOIN playlists p ON ps.playlist_id = p.id
            WHERE 1=1
        """
        
        params = []
        
        if search:
            query += " AND (s.title LIKE ? OR s.artist_name LIKE ?)"
            params.extend([f'%{search}%', f'%{search}%'])
        
        if artist_filter:
            query += " AND s.artist_name LIKE ?"
            params.append(f'%{artist_filter}%')
        
        if playlist_filter:
            query += " AND p.name LIKE ?"
            params.append(f'%{playlist_filter}%')
        
        query += " GROUP BY s.id ORDER BY s.created_at DESC"
        
        # Get total count
        count_query = f"SELECT COUNT(*) FROM ({query})"
        cursor.execute(count_query, params)
        total = cursor.fetchone()[0]
        
        # Add pagination
        query += " LIMIT ? OFFSET ?"
        params.extend([limit, (page - 1) * limit])
        
        cursor.execute(query, params)
        songs = [serialize_row(row) for row in cursor.fetchall()]
        
        # Process songwriters and credit types into arrays
        for song in songs:
            if song['songwriters']:
                song['songwriters'] = song['songwriters'].split(',')
            else:
                song['songwriters'] = []
                
            if song['credit_types']:
                song['credit_types'] = list(set(song['credit_types'].split(',')))
            else:
                song['credit_types'] = []
        
        return jsonify({
            'songs': songs,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': (total + limit - 1) // limit
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/songwriters', methods=['GET'])
def get_songwriters():
    """Get songwriters with their song counts and credits"""
    search = request.args.get('search', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT sw.*, 
                   COUNT(DISTINCT sc.song_id) as song_count,
                   GROUP_CONCAT(DISTINCT sc.credit_type) as credit_types,
                   GROUP_CONCAT(DISTINCT s.title) as song_titles
            FROM songwriters sw
            LEFT JOIN song_credits sc ON sw.id = sc.songwriter_id
            LEFT JOIN songs s ON sc.song_id = s.id
            WHERE 1=1
        """
        
        params = []
        
        if search:
            query += " AND sw.name LIKE ?"
            params.append(f'%{search}%')
        
        query += " GROUP BY sw.id ORDER BY song_count DESC"
        
        cursor.execute(query, params)
        songwriters = [serialize_row(row) for row in cursor.fetchall()]
        
        # Process credit types and song titles into arrays
        for songwriter in songwriters:
            if songwriter['credit_types']:
                songwriter['credit_types'] = list(set(songwriter['credit_types'].split(',')))
            else:
                songwriter['credit_types'] = []
                
            if songwriter['song_titles']:
                songwriter['song_titles'] = songwriter['song_titles'].split(',')[:10]  # Limit to 10
            else:
                songwriter['song_titles'] = []
        
        return jsonify(songwriters)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/playlists', methods=['GET'])
def get_playlists():
    """Get playlists with their current songs"""
    include_songs = request.args.get('include_songs', 'false').lower() == 'true'
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = """
            SELECT p.*, COUNT(ps.song_id) as current_song_count
            FROM playlists p
            LEFT JOIN playlist_songs ps ON p.id = ps.playlist_id
            GROUP BY p.id
            ORDER BY current_song_count DESC
        """
        
        cursor.execute(query)
        playlists = [serialize_row(row) for row in cursor.fetchall()]
        
        if include_songs:
            for playlist in playlists:
                cursor.execute("""
                    SELECT s.title, s.artist_name, ps.position
                    FROM songs s
                    JOIN playlist_songs ps ON s.id = ps.song_id
                    WHERE ps.playlist_id = ?
                    ORDER BY ps.position
                """, (playlist['id'],))
                playlist['songs'] = [serialize_row(row) for row in cursor.fetchall()]
        
        return jsonify(playlists)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/playlist-timeline/<int:playlist_id>', methods=['GET'])
def get_playlist_timeline(playlist_id):
    """Get historical timeline for a specific playlist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Get playlist info
        cursor.execute("SELECT * FROM playlists WHERE id = ?", (playlist_id,))
        playlist = serialize_row(cursor.fetchone())
        
        if not playlist:
            return jsonify({'error': 'Playlist not found'}), 404
        
        # Get historical snapshots
        cursor.execute("""
            SELECT ps.snapshot_date, ps.track_count, ps.follower_count,
                   ss.session_name
            FROM playlist_snapshots ps
            JOIN scrape_sessions ss ON ps.scrape_session_id = ss.id
            WHERE ps.playlist_id = ?
            ORDER BY ps.snapshot_date
        """, (playlist_id,))
        
        timeline = [serialize_row(row) for row in cursor.fetchall()]
        
        return jsonify({
            'playlist': playlist,
            'timeline': timeline
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/search', methods=['GET'])
def search():
    """Universal search across songs, artists, and songwriters"""
    query = request.args.get('q', '')
    if not query:
        return jsonify({'error': 'Query parameter required'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        results = {}
        
        # Search songs
        cursor.execute("""
            SELECT title, artist_name, 'song' as type
            FROM songs 
            WHERE title LIKE ? OR artist_name LIKE ?
            LIMIT 10
        """, (f'%{query}%', f'%{query}%'))
        results['songs'] = [serialize_row(row) for row in cursor.fetchall()]
        
        # Search songwriters
        cursor.execute("""
            SELECT name, 'songwriter' as type,
                   COUNT(sc.song_id) as song_count
            FROM songwriters sw
            LEFT JOIN song_credits sc ON sw.id = sc.songwriter_id
            WHERE sw.name LIKE ?
            GROUP BY sw.id
            LIMIT 10
        """, (f'%{query}%',))
        results['songwriters'] = [serialize_row(row) for row in cursor.fetchall()]
        
        # Search playlists
        cursor.execute("""
            SELECT name, track_count, 'playlist' as type
            FROM playlists 
            WHERE name LIKE ?
            LIMIT 5
        """, (f'%{query}%',))
        results['playlists'] = [serialize_row(row) for row in cursor.fetchall()]
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/analytics/trends', methods=['GET'])
def get_trends():
    """Get trending data and analytics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        analytics = {}
        
        # Top artists by song count
        cursor.execute("""
            SELECT artist_name, COUNT(*) as song_count
            FROM songs
            GROUP BY artist_name
            ORDER BY song_count DESC
            LIMIT 10
        """)
        analytics['top_artists'] = [serialize_row(row) for row in cursor.fetchall()]
        
        # Top songwriters by credit count
        cursor.execute("""
            SELECT sw.name, COUNT(sc.id) as credit_count,
                   GROUP_CONCAT(DISTINCT sc.credit_type) as credit_types
            FROM songwriters sw
            JOIN song_credits sc ON sw.id = sc.songwriter_id
            GROUP BY sw.id
            ORDER BY credit_count DESC
            LIMIT 10
        """)
        analytics['top_songwriters'] = [serialize_row(row) for row in cursor.fetchall()]
        
        # Songs per month
        cursor.execute("""
            SELECT strftime('%Y-%m', created_at) as month,
                   COUNT(*) as song_count
            FROM songs
            WHERE created_at IS NOT NULL
            GROUP BY month
            ORDER BY month
        """)
        analytics['songs_per_month'] = [serialize_row(row) for row in cursor.fetchall()]
        
        return jsonify(analytics)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/admin-data', methods=['GET'])
def get_admin_data():
    """Get data for admin table view from music_industry.db"""
    
    # Use the same database path as the main DB_PATH
    MUSIC_DB_PATH = os.path.join(os.path.dirname(__file__), '../../data/music_industry.db')
    
    try:
        conn = sqlite3.connect(MUSIC_DB_PATH)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        cursor = conn.cursor()
        
        # Complex query to get all the data we need
        query = """
        SELECT 
            sw.name as songwriter_name,
            s.title as song_title,
            s.artist_name as artist_name,
            sc.credit_type as credit_type,
            p.name as playlist_name,
            ps.position as playlist_position,
            s.popularity as popularity,
            s.spotify_id as spotify_id,
            sc.confirmed as confirmed,
            sc.source as credit_source
        FROM songs s
        JOIN song_credits sc ON s.id = sc.song_id
        JOIN songwriters sw ON sc.songwriter_id = sw.id
        JOIN playlist_songs ps ON s.id = ps.song_id
        JOIN playlists p ON ps.playlist_id = p.id
        ORDER BY p.name ASC, ps.position ASC
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        # Convert rows to dictionaries
        data = []
        for row in rows:
            data.append({
                'songwriter_name': row['songwriter_name'],
                'song_title': row['song_title'],
                'artist_name': row['artist_name'],
                'credit_type': row['credit_type'],
                'playlist_name': row['playlist_name'],
                'playlist_position': row['playlist_position'],
                'popularity': row['popularity'] or 0,
                'spotify_id': row['spotify_id'],
                'confirmed': bool(row['confirmed']),
                'credit_source': row['credit_source']
            })
        
        return jsonify(data)
        
    except Exception as e:
        print(f"Database error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/admin-data/summary', methods=['GET'])
def get_admin_summary():
    """Get summary statistics for the admin view"""
    
    MUSIC_DB_PATH = os.path.join(os.path.dirname(__file__), '../../data/music_industry.db')
    
    try:
        conn = sqlite3.connect(MUSIC_DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        summary = {}
        
        # Get total counts
        cursor.execute("SELECT COUNT(*) FROM songs")
        summary['total_songs'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM songwriters")
        summary['total_songwriters'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM playlists")
        summary['total_playlists'] = cursor.fetchone()[0]
        
        # Get credit type breakdown
        cursor.execute("""
            SELECT credit_type, COUNT(*) as count
            FROM song_credits
            GROUP BY credit_type
            ORDER BY count DESC
        """)
        summary['credit_types'] = [serialize_row(row) for row in cursor.fetchall()]
        
        # Get unique playlist names
        cursor.execute("SELECT DISTINCT name FROM playlists ORDER BY name")
        summary['playlist_names'] = [row[0] for row in cursor.fetchall()]
        
        return jsonify(summary)
        
    except Exception as e:
        print(f"Database error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    print(f"🎵 Music Industry API starting...")
    print(f"📊 Database: {DB_PATH}")
    print(f"🌐 CORS enabled for React frontend")
    
    # Check if database exists
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
    else:
        print(f"✅ Database connected")
    
    app.run(debug=True, host='0.0.0.0', port=5001) 
#!/usr/bin/env python3

"""
Music Industry Database Dashboard
A Streamlit-based web interface for exploring your music database
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), '../data/music_industry.db')

@st.cache_data
def get_database_stats():
    """Get overview statistics from the database"""
    conn = sqlite3.connect(DB_PATH)
    
    # Get table counts
    stats = {}
    
    # Songs count
    stats['songs'] = pd.read_sql("SELECT COUNT(*) as count FROM songs", conn).iloc[0]['count']
    
    # Songwriters count  
    stats['songwriters'] = pd.read_sql("SELECT COUNT(*) as count FROM songwriters", conn).iloc[0]['count']
    
    # Playlists count
    stats['playlists'] = pd.read_sql("SELECT COUNT(*) as count FROM playlists", conn).iloc[0]['count']
    
    # Unique artists
    stats['artists'] = pd.read_sql("SELECT COUNT(DISTINCT artist_name) as count FROM songs", conn).iloc[0]['count']
    
    # Credit types
    credit_types = pd.read_sql("""
        SELECT credit_type, COUNT(*) as count 
        FROM song_credits 
        GROUP BY credit_type
    """, conn)
    
    stats['credit_types'] = credit_types.set_index('credit_type')['count'].to_dict()
    
    conn.close()
    return stats

@st.cache_data
def get_songs_data(search_term="", artist_filter="", limit=100, offset=0):
    """Get songs data with optional filtering"""
    conn = sqlite3.connect(DB_PATH)
    
    query = """
    SELECT 
        s.id,
        s.title,
        s.artist_name,
        s.album_name,
        s.duration_ms,
        s.popularity,
        s.spotify_url,
        s.created_at,
        GROUP_CONCAT(DISTINCT sw.name) as songwriters,
        GROUP_CONCAT(DISTINCT sc.credit_type) as credit_types
    FROM songs s
    LEFT JOIN song_credits sc ON s.id = sc.song_id
    LEFT JOIN songwriters sw ON sc.songwriter_id = sw.id
    WHERE 1=1
    """
    
    params = []
    
    if search_term:
        query += " AND (s.title LIKE ? OR s.artist_name LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])
    
    if artist_filter:
        query += " AND s.artist_name LIKE ?"
        params.append(f"%{artist_filter}%")
    
    query += " GROUP BY s.id ORDER BY s.created_at DESC"
    
    if limit:
        query += f" LIMIT {limit}"
        if offset:
            query += f" OFFSET {offset}"
    
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    
    return df

@st.cache_data  
def get_playlist_data():
    """Get playlist information"""
    conn = sqlite3.connect(DB_PATH)
    
    query = """
    SELECT 
        p.name,
        p.description,
        COUNT(ps.song_id) as current_songs,
        MAX(psh.snapshot_date) as last_updated
    FROM playlists p
    LEFT JOIN playlist_songs ps ON p.id = ps.playlist_id
    LEFT JOIN playlist_song_history psh ON p.id = psh.playlist_id
    GROUP BY p.id, p.name, p.description
    ORDER BY current_songs DESC
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def format_duration(ms):
    """Convert milliseconds to mm:ss format"""
    if pd.isna(ms) or ms == 0:
        return "-"
    
    minutes = int(ms // 60000)
    seconds = int((ms % 60000) // 1000)
    return f"{minutes}:{seconds:02d}"

def main():
    st.set_page_config(
        page_title="Music Industry Dashboard",
        page_icon="🎵",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for dark theme
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1DB954;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        margin: 0.5rem 0;
    }
    
    .stDataFrame {
        background-color: #0E1117;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Sidebar Navigation
    st.sidebar.title("🎵 Music Industry DB")
    page = st.sidebar.selectbox(
        "Choose a view:",
        ["📊 Dashboard", "🎵 Songs Explorer", "👥 Songwriters", "📋 Playlists", "📈 Analytics"]
    )
    
    if page == "📊 Dashboard":
        dashboard_page()
    elif page == "🎵 Songs Explorer":
        songs_explorer_page()
    elif page == "👥 Songwriters":
        songwriters_page()
    elif page == "📋 Playlists":
        playlists_page()
    elif page == "📈 Analytics":
        analytics_page()

def dashboard_page():
    """Main dashboard overview"""
    st.markdown('<div class="main-header">🎵 Music Industry Dashboard</div>', unsafe_allow_html=True)
    
    # Get stats
    stats = get_database_stats()
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Songs", f"{stats['songs']:,}")
    
    with col2:
        st.metric("Songwriters", f"{stats['songwriters']:,}")
    
    with col3:
        st.metric("Playlists", f"{stats['playlists']:,}")
    
    with col4:
        st.metric("Unique Artists", f"{stats['artists']:,}")
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Credit Types Distribution")
        if stats['credit_types']:
            fig = px.pie(
                values=list(stats['credit_types'].values()),
                names=list(stats['credit_types'].keys()),
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Recent Activity")
        recent_songs = get_songs_data(limit=10)
        if not recent_songs.empty:
            for _, song in recent_songs.iterrows():
                st.write(f"🎵 **{song['title']}** by {song['artist_name']}")
        else:
            st.write("No recent songs found")

def songs_explorer_page():
    """Advanced songs browser"""
    st.title("🎵 Songs Explorer")
    
    # Search and filters
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        search_term = st.text_input("🔍 Search songs or artists", placeholder="Enter song title or artist name...")
    
    with col2:
        artist_filter = st.text_input("👤 Filter by artist", placeholder="Enter artist name...")
    
    with col3:
        limit = st.selectbox("Results per page", [50, 100, 200, 500], index=1)
    
    # Get filtered data
    songs_df = get_songs_data(search_term, artist_filter, limit)
    
    if songs_df.empty:
        st.warning("No songs found matching your criteria.")
        return
    
    st.write(f"**Found {len(songs_df)} songs**")
    
    # Process data for display
    display_df = songs_df.copy()
    display_df['Duration'] = display_df['duration_ms'].apply(format_duration)
    display_df['Popularity'] = display_df['popularity'].fillna(0).astype(int)
    display_df['Songwriters'] = display_df['songwriters'].fillna('Unknown')
    display_df['Credit Types'] = display_df['credit_types'].fillna('None')
    display_df['Album'] = display_df['album_name'].fillna('Single')
    
    # Select columns for display
    display_columns = ['title', 'artist_name', 'Album', 'Duration', 'Popularity', 'Songwriters', 'Credit Types']
    final_df = display_df[display_columns].rename(columns={
        'title': 'Song Title',
        'artist_name': 'Artist',
        'Album': 'Album',
        'Duration': 'Duration',
        'Popularity': 'Popularity',
        'Songwriters': 'Songwriters',
        'Credit Types': 'Credits'
    })
    
    # Display the table
    st.dataframe(
        final_df,
        use_container_width=True,
        height=600
    )
    
    # Song details section
    if st.checkbox("Show detailed song information"):
        selected_indices = st.multiselect(
            "Select songs for detailed view:",
            range(len(final_df)),
            format_func=lambda x: f"{final_df.iloc[x]['Song Title']} - {final_df.iloc[x]['Artist']}"
        )
        
        for idx in selected_indices:
            song = songs_df.iloc[idx]
            with st.expander(f"🎵 {song['title']} - {song['artist_name']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Album:** {song['album_name'] or 'Single'}")
                    st.write(f"**Duration:** {format_duration(song['duration_ms'])}")
                    st.write(f"**Popularity:** {song['popularity'] or 'Unknown'}")
                
                with col2:
                    st.write(f"**Songwriters:** {song['songwriters'] or 'Unknown'}")
                    st.write(f"**Credit Types:** {song['credit_types'] or 'None'}")
                    if song['spotify_url']:
                        st.markdown(f"[🎧 Listen on Spotify]({song['spotify_url']})")

def songwriters_page():
    """Songwriters analysis page"""
    st.title("👥 Songwriters")
    
    conn = sqlite3.connect(DB_PATH)
    
    # Top songwriters by number of credits
    query = """
    SELECT 
        sw.name,
        COUNT(sc.song_id) as song_count,
        GROUP_CONCAT(DISTINCT sc.credit_type) as credit_types,
        COUNT(DISTINCT s.artist_name) as artists_worked_with
    FROM songwriters sw
    JOIN song_credits sc ON sw.id = sc.songwriter_id
    JOIN songs s ON sc.song_id = s.id
    GROUP BY sw.id, sw.name
    ORDER BY song_count DESC
    LIMIT 50
    """
    
    songwriters_df = pd.read_sql(query, conn)
    conn.close()
    
    if songwriters_df.empty:
        st.warning("No songwriter data found.")
        return
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Songwriters", len(songwriters_df))
    
    with col2:
        avg_songs = songwriters_df['song_count'].mean()
        st.metric("Avg Songs per Writer", f"{avg_songs:.1f}")
    
    with col3:
        max_songs = songwriters_df['song_count'].max()
        st.metric("Most Prolific Writer", f"{max_songs} songs")
    
    # Top songwriters chart
    st.subheader("Top Songwriters by Song Count")
    
    top_20 = songwriters_df.head(20)
    fig = px.bar(
        top_20,
        x='song_count',
        y='name',
        orientation='h',
        color='song_count',
        color_continuous_scale='viridis',
        title="Top 20 Most Prolific Songwriters"
    )
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        yaxis={'categoryorder': 'total ascending'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed table
    st.subheader("Songwriter Details")
    
    display_df = songwriters_df.rename(columns={
        'name': 'Songwriter',
        'song_count': 'Songs',
        'credit_types': 'Credit Types',
        'artists_worked_with': 'Artists Collaborated'
    })
    
    st.dataframe(display_df, use_container_width=True, height=400)

def playlists_page():
    """Playlists analysis page"""
    st.title("📋 Playlists")
    
    playlist_df = get_playlist_data()
    
    if playlist_df.empty:
        st.warning("No playlist data found.")
        return
    
    # Metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Playlists", len(playlist_df))
    
    with col2:
        total_songs = playlist_df['current_songs'].sum()
        st.metric("Total Playlist Songs", f"{total_songs:,}")
    
    with col3:
        avg_songs = playlist_df['current_songs'].mean()
        st.metric("Avg Songs per Playlist", f"{avg_songs:.1f}")
    
    # Playlist sizes chart
    st.subheader("Playlist Sizes")
    
    fig = px.bar(
        playlist_df,
        x='name',
        y='current_songs',
        color='current_songs',
        color_continuous_scale='plasma',
        title="Songs per Playlist"
    )
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='white',
        xaxis_tickangle=45
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed table
    st.subheader("Playlist Details")
    
    display_df = playlist_df.rename(columns={
        'name': 'Playlist Name',
        'description': 'Description',
        'current_songs': 'Current Songs',
        'last_updated': 'Last Updated'
    })
    
    st.dataframe(display_df, use_container_width=True)

def analytics_page():
    """Analytics and insights page"""
    st.title("📈 Analytics & Insights")
    
    conn = sqlite3.connect(DB_PATH)
    
    # Artist distribution
    st.subheader("Artist Song Distribution")
    
    artist_query = """
    SELECT artist_name, COUNT(*) as song_count
    FROM songs
    GROUP BY artist_name
    ORDER BY song_count DESC
    LIMIT 20
    """
    
    artist_df = pd.read_sql(artist_query, conn)
    
    if not artist_df.empty:
        fig = px.bar(
            artist_df,
            x='artist_name',
            y='song_count',
            color='song_count',
            color_continuous_scale='blues',
            title="Top 20 Artists by Song Count"
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis_tickangle=45
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Timeline analysis (if we have date data)
    st.subheader("Database Growth Over Time")
    
    timeline_query = """
    SELECT 
        DATE(created_at) as date,
        COUNT(*) as songs_added
    FROM songs
    WHERE created_at IS NOT NULL
    GROUP BY DATE(created_at)
    ORDER BY date
    """
    
    timeline_df = pd.read_sql(timeline_query, conn)
    
    if not timeline_df.empty:
        timeline_df['date'] = pd.to_datetime(timeline_df['date'])
        timeline_df['cumulative_songs'] = timeline_df['songs_added'].cumsum()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=timeline_df['date'],
            y=timeline_df['cumulative_songs'],
            mode='lines+markers',
            name='Cumulative Songs',
            line=dict(color='#1DB954', width=3)
        ))
        
        fig.update_layout(
            title="Database Growth Timeline",
            xaxis_title="Date",
            yaxis_title="Total Songs",
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='white'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    conn.close()

if __name__ == "__main__":
    main() 
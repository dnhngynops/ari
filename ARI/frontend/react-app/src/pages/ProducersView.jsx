import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { MoreHorizontal, Headphones } from 'lucide-react';

// Helper functions
const getCreditColor = (credit) => {
  const colors = {
    'writer': 'bg-blue-600/20 text-blue-400 border border-blue-500/30',
    'composer': 'bg-green-600/20 text-green-400 border border-green-500/30',
    'producer': 'bg-amber-600/20 text-amber-400 border border-amber-500/30',
    'lyricist': 'bg-purple-600/20 text-purple-400 border border-purple-500/30'
  };
  return colors[credit?.toLowerCase()] || 'bg-gray-600/20 text-gray-400 border border-gray-500/30';
};

const getCreditPriority = (credit) => {
  const priorities = { 'producer': 1, 'writer': 2, 'composer': 3, 'lyricist': 4 };
  return priorities[credit?.toLowerCase()] || 5;
};

export default function ProducersView() {
  // State management
  const [rawData, setRawData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch data from Flask backend
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await fetch('/api/admin-data');
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        
        // Filter to only show producers
        const producerData = data.filter(item => 
          item.credit_type && item.credit_type.toLowerCase() === 'producer'
        );
        
        setRawData(producerData);
        
      } catch (error) {
        console.error('Error fetching data:', error);
        setError(error.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // Process and sort data by popularity (hottest first)
  const processedData = useMemo(() => {
    if (!rawData?.length) return [];

    // Group by producer name to combine their credits and calculate total popularity
    const groupedData = rawData.reduce((acc, row) => {
      const producerName = row.songwriter_name;
      
      if (!acc.has(producerName)) {
        acc.set(producerName, {
          producer_name: producerName,
          songs: new Set(),
          credits: new Set(),
          total_popularity: 0,
          song_count: 0,
          playlists: new Set(),
          confirmed: row.confirmed || false
        });
      }

      const entry = acc.get(producerName);
      
      // Add song and calculate popularity
      const songKey = `${row.song_title}-${row.artist_name}`;
      if (!entry.songs.has(songKey)) {
        entry.songs.add(songKey);
        entry.total_popularity += (row.popularity || 0);
        entry.song_count += 1;
      }
      
      // Add credits and playlists
      entry.credits.add(row.credit_type);
      entry.playlists.add(row.playlist_name);

      return acc;
    }, new Map());

    // Convert to array and sort by total popularity
    const result = Array.from(groupedData.values()).map(entry => ({
      ...entry,
      credits: Array.from(entry.credits).sort((a, b) => getCreditPriority(a) - getCreditPriority(b)),
      songs: Array.from(entry.songs),
      playlists: Array.from(entry.playlists),
      average_popularity: entry.song_count > 0 ? Math.round(entry.total_popularity / entry.song_count) : 0
    }));

    // Sort by total popularity (hottest first)
    result.sort((a, b) => {
      if (a.total_popularity !== b.total_popularity) {
        return b.total_popularity - a.total_popularity;
      }
      // Secondary sort by song count
      if (a.song_count !== b.song_count) {
        return b.song_count - a.song_count;
      }
      // Tertiary sort alphabetically
      return a.producer_name.localeCompare(b.producer_name);
    });

    return result;
  }, [rawData]);

  // Render table row
  const renderTableRow = useCallback((producer, index) => (
    <tr key={`producer-${index}-${producer.producer_name}`} 
        className="border-b border-gray-800 hover:bg-gray-800/50">
      
      {/* Producer Name */}
      <td className="p-4">
        <div>
          <span className="font-medium text-lg">{producer.producer_name}</span>
          {producer.confirmed && (
            <span className="ml-2 text-xs text-green-400">✓</span>
          )}
        </div>
      </td>

      {/* Song Count */}
      <td className="p-4">
        <div className="text-center">
          <span className="text-xl font-bold text-white">{producer.song_count}</span>
          <div className="text-xs text-gray-400">songs</div>
        </div>
      </td>

      {/* Total Popularity */}
      <td className="p-4">
        <div className="text-center">
          <span className="text-xl font-bold text-amber-400">{producer.total_popularity}</span>
          <div className="text-xs text-gray-400">total pop</div>
        </div>
      </td>

      {/* Average Popularity */}
      <td className="p-4">
        <div className="text-center">
          <span className="text-lg font-medium text-amber-300">{producer.average_popularity}</span>
          <div className="text-xs text-gray-400">avg pop</div>
        </div>
      </td>

      {/* Credits */}
      <td className="p-4">
        <div className="flex flex-wrap gap-1">
          {producer.credits.map((credit, creditIndex) => (
            <span
              key={`credit-${creditIndex}-${credit}`}
              className={`px-2 py-1 rounded-sm text-xs font-medium ${getCreditColor(credit)}`}
            >
              {credit}
            </span>
          ))}
        </div>
      </td>

      {/* Playlists */}
      <td className="p-4">
        <div className="text-sm text-gray-300">
          {producer.playlists.length} playlist{producer.playlists.length !== 1 ? 's' : ''}
        </div>
      </td>

      {/* Actions */}
      <td className="p-4">
        <button className="p-2 text-gray-400 hover:text-white hover:bg-gray-700 rounded-md">
          <MoreHorizontal className="w-4 h-4" />
        </button>
      </td>
    </tr>
  ), []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 bg-gray-900 text-white">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-amber-400 mx-auto mb-4"></div>
          <p>Loading hottest producers...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64 bg-gray-900 text-white">
        <div className="text-center">
          <p className="text-red-400 mb-4">Error loading data: {error}</p>
          <button 
            onClick={() => window.location.reload()} 
            className="px-4 py-2 bg-amber-600 hover:bg-amber-700 rounded"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col w-full h-full bg-gray-900 text-white min-h-screen">
      
      {/* Header */}
      <div className="flex items-center justify-between p-6 border-b border-gray-800">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-3">
            <Headphones className="w-8 h-8 text-amber-400" />
            <div>
              <h1 className="text-2xl font-bold">Hottest Producers</h1>
              <p className="text-gray-400">Ranked by total popularity across all songs</p>
            </div>
          </div>
          <span className="text-sm text-gray-400">
            ({processedData.length} producer{processedData.length !== 1 ? 's' : ''})
          </span>
        </div>
      </div>

      {/* Table */}
      <div className="flex-1 overflow-auto">
        <table className="w-full border-collapse">
          
          {/* Table Header */}
          <thead>
            <tr className="border-b border-gray-800 bg-gray-800/50">
              <th className="p-4 text-left text-gray-400 font-medium">Producer Name</th>
              <th className="p-4 text-center text-gray-400 font-medium">Song Count</th>
              <th className="p-4 text-center text-gray-400 font-medium">Total Popularity</th>
              <th className="p-4 text-center text-gray-400 font-medium">Avg Popularity</th>
              <th className="p-4 text-left text-gray-400 font-medium">Credits</th>
              <th className="p-4 text-left text-gray-400 font-medium">Playlists</th>
              <th className="p-4 text-left text-gray-400 font-medium">Actions</th>
            </tr>
          </thead>
          
          {/* Table Body */}
          <tbody>
            {processedData.length > 0 ? (
              processedData.map((producer, index) => renderTableRow(producer, index))
            ) : (
              <tr>
                <td colSpan="7" className="p-8 text-center text-gray-400">
                  No producers found in database
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { Filter, ArrowDownUp, MoreHorizontal, ChevronDown, RotateCcw } from 'lucide-react';

// Constants
const VIEW_TYPES = {
  CREATOR: 'creator',
  SONG: 'song'
};

const ORDER_TYPES = {
  PLAYLIST: 'playlist',
  HOTTEST: 'hottest'
};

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
  const priorities = { 'writer': 1, 'composer': 2, 'lyricist': 3, 'producer': 4 };
  return priorities[credit?.toLowerCase()] || 5;
};

// Filter dropdown component
const FilterDropdown = ({ label, options, selected, onSelect, isOpen, onToggle }) => (
  <div className="relative">
    <button
      className="flex items-center gap-2 px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 rounded"
      onClick={onToggle}
    >
      <span>{label}</span>
      <ChevronDown className={`w-4 h-4 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      <Filter className="w-4 h-4" />
    </button>
    {isOpen && (
      <div className="absolute top-full left-0 mt-1 bg-gray-800 border border-gray-700 rounded-md shadow-lg z-50 min-w-40">
        <div className="p-2 max-h-60 overflow-y-auto">
          {options.map((option) => (
            <button
              key={option}
              className="w-full flex items-center justify-between px-2 py-1.5 text-sm hover:bg-gray-700 rounded"
              onClick={() => {
                const newSelection = option === 'all' 
                  ? ['all']
                  : selected.includes(option)
                  ? selected.filter(r => r !== option)
                  : [...selected.filter(s => s !== 'all'), option];
                onSelect(newSelection.length ? newSelection : ['all']);
              }}
            >
              <span className="flex-grow text-left">{option}</span>
              {selected.includes(option) && (
                <span className="text-blue-400">✓</span>
              )}
            </button>
          ))}
        </div>
      </div>
    )}
  </div>
);

export default function AdminTableView() {
  // State management
  const [rawData, setRawData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // View and ordering state
  const [currentView, setCurrentView] = useState(VIEW_TYPES.CREATOR);
  const [currentOrder, setCurrentOrder] = useState(ORDER_TYPES.PLAYLIST);
  
  // Filter state
  const [selectedCredits, setSelectedCredits] = useState(['all']);
  const [selectedPlaylists, setSelectedPlaylists] = useState(['all']);
  const [availableCredits, setAvailableCredits] = useState([]);
  const [availablePlaylists, setAvailablePlaylists] = useState([]);
  
  // UI state
  const [showCreditFilter, setShowCreditFilter] = useState(false);
  const [showPlaylistFilter, setShowPlaylistFilter] = useState(false);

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
        setRawData(data);
        
        // Extract unique credit types and playlists
        const credits = [...new Set(data.map(item => item.credit_type))].filter(Boolean);
        const playlists = [...new Set(data.map(item => item.playlist_name))].filter(Boolean);
        
        setAvailableCredits(['all', ...credits.sort()]);
        setAvailablePlaylists(['all', ...playlists.sort()]);
        
      } catch (error) {
        console.error('Error fetching data:', error);
        setError(error.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // Process data based on current view
  const processedData = useMemo(() => {
    if (!rawData?.length) return [];

    const isCreatorView = currentView === VIEW_TYPES.CREATOR;
    
    // Group data by the appropriate key
    const groupedData = rawData.reduce((acc, row) => {
      const key = isCreatorView
        ? `${row.songwriter_name}-${row.song_title}-${row.playlist_name}`
        : `${row.song_title}-${row.playlist_name}`;

      if (!acc.has(key)) {
        acc.set(key, {
          songwriter_name: isCreatorView ? row.songwriter_name : [],
          song_title: row.song_title,
          artist_name: row.artist_name,
          credits: new Set(),
          playlist_name: row.playlist_name,
          playlist_position: parseInt(row.playlist_position, 10) || 0,
          popularity: row.popularity || 0,
          spotify_id: row.spotify_id,
          confirmed: row.confirmed || false
        });
      }

      const entry = acc.get(key);
      
      if (!isCreatorView) {
        // Song View: Handle multiple songwriters
        const existingSongwriter = entry.songwriter_name.find(s => s.name === row.songwriter_name);
        if (existingSongwriter) {
          existingSongwriter.credits.add(row.credit_type);
        } else {
          entry.songwriter_name.push({
            name: row.songwriter_name,
            credits: new Set([row.credit_type])
          });
        }
      }

      // Add credit to the set
      entry.credits.add(row.credit_type);

      return acc;
    }, new Map());

    return Array.from(groupedData.values()).map(entry => ({
      ...entry,
      credits: Array.from(entry.credits).sort((a, b) => getCreditPriority(a) - getCreditPriority(b)),
      songwriter_name: Array.isArray(entry.songwriter_name) 
        ? entry.songwriter_name.map(sw => ({
            ...sw,
            credits: Array.from(sw.credits)
          }))
        : entry.songwriter_name
    }));
  }, [rawData, currentView]);

  // Apply filters and sorting
  const filteredAndSortedData = useMemo(() => {
    let data = [...processedData];

    // Apply credit filtering
    if (!selectedCredits.includes('all')) {
      if (currentView === VIEW_TYPES.SONG) {
        data = data.map(item => ({
          ...item,
          songwriter_name: item.songwriter_name.filter(songwriter => 
            songwriter.credits.some(credit => selectedCredits.includes(credit))
          )
        })).filter(item => item.songwriter_name.length > 0);
      } else {
        data = data.filter(item => 
          item.credits.some(credit => selectedCredits.includes(credit))
        );
      }
    }

    // Apply playlist filtering
    if (!selectedPlaylists.includes('all')) {
      data = data.filter(item => selectedPlaylists.includes(item.playlist_name));
    }

    // Apply sorting
    if (currentOrder === ORDER_TYPES.PLAYLIST) {
      // Sort by playlist position
      data.sort((a, b) => {
        if (a.playlist_name !== b.playlist_name) {
          return a.playlist_name.localeCompare(b.playlist_name);
        }
        return a.playlist_position - b.playlist_position;
      });
    } else {
      // Hottest order: Sort by popularity, then by number of credits
      data.sort((a, b) => {
        if (a.popularity !== b.popularity) {
          return b.popularity - a.popularity; // Higher popularity first
        }
        const aCreditsCount = a.credits.length;
        const bCreditsCount = b.credits.length;
        if (aCreditsCount !== bCreditsCount) {
          return bCreditsCount - aCreditsCount; // More credits first
        }
        // Then alphabetically
        const aName = currentView === VIEW_TYPES.CREATOR ? a.songwriter_name : a.song_title;
        const bName = currentView === VIEW_TYPES.CREATOR ? b.songwriter_name : b.song_title;
        return aName.localeCompare(bName);
      });
    }

    return data;
  }, [processedData, selectedCredits, selectedPlaylists, currentView, currentOrder]);

  // Get current layout description
  const getLayoutDescription = () => {
    const view = currentView === VIEW_TYPES.CREATOR ? 'Creator View' : 'Song View';
    const order = currentOrder === ORDER_TYPES.PLAYLIST ? 'Playlist Order' : 'Hottest Order';
    return `${view} + ${order}`;
  };

  // Get layout number (1-4)
  const getLayoutNumber = () => {
    if (currentView === VIEW_TYPES.CREATOR && currentOrder === ORDER_TYPES.PLAYLIST) return 1;
    if (currentView === VIEW_TYPES.SONG && currentOrder === ORDER_TYPES.PLAYLIST) return 2;
    if (currentView === VIEW_TYPES.CREATOR && currentOrder === ORDER_TYPES.HOTTEST) return 3;
    if (currentView === VIEW_TYPES.SONG && currentOrder === ORDER_TYPES.HOTTEST) return 4;
    return 1;
  };

  // Reset all filters
  const resetFilters = () => {
    setSelectedCredits(['all']);
    setSelectedPlaylists(['all']);
  };

  // Click outside handler to close dropdowns
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (!event.target.closest('.filter-dropdown')) {
        setShowCreditFilter(false);
        setShowPlaylistFilter(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Render songwriter with credits
  const renderSongwriterWithCredits = (songwriter, index) => (
    <div key={index} className="flex items-center gap-2 mb-1">
      <span className="text-blue-400">{songwriter.name}</span>
      <div className="flex gap-1">
        {songwriter.credits.map((credit, idx) => (
          <span
            key={idx}
            className={`px-1.5 py-0.5 rounded-sm text-xs ${getCreditColor(credit)}`}
          >
            {credit}
          </span>
        ))}
      </div>
    </div>
  );

  // Render table row
  const renderTableRow = useCallback((row, index) => (
    <tr key={`row-${index}-${row.song_title}-${row.playlist_name}`} 
        className="border-b border-gray-800 hover:bg-gray-800/50">
      
      {/* First column - either Creator or Song based on view */}
      <td className="p-3">
        {currentView === VIEW_TYPES.CREATOR ? (
          <div>
            <span className="font-medium">{row.songwriter_name}</span>
            {row.confirmed && (
              <span className="ml-2 text-xs text-green-400">✓</span>
            )}
          </div>
        ) : (
          <div>
            <span className="font-medium">{row.song_title}</span>
            <div className="text-sm text-gray-400">{row.artist_name}</div>
            {row.popularity > 0 && (
              <div className="text-xs text-gray-500">Pop: {row.popularity}</div>
            )}
          </div>
        )}
      </td>

      {/* Second column - the other one */}
      <td className="p-3">
        {currentView === VIEW_TYPES.CREATOR ? (
          <div>
            <span>{row.song_title}</span>
            <div className="text-sm text-gray-400">{row.artist_name}</div>
            {row.popularity > 0 && (
              <div className="text-xs text-gray-500">Pop: {row.popularity}</div>
            )}
          </div>
        ) : (
          <div>
            {Array.isArray(row.songwriter_name) ? (
              row.songwriter_name.map((songwriter, idx) => 
                renderSongwriterWithCredits(songwriter, idx)
              )
            ) : (
              <span>{row.songwriter_name}</span>
            )}
          </div>
        )}
      </td>

      {/* Credits column */}
      <td className="p-3">
        <div className="flex flex-wrap gap-1">
          {row.credits && row.credits.length > 0 ? (
            row.credits.map((credit, creditIndex) => (
              <span
                key={`credit-${creditIndex}-${credit}`}
                className={`px-2 py-0.5 rounded-sm text-xs font-medium ${getCreditColor(credit)}`}
              >
                {credit}
              </span>
            ))
          ) : (
            <span className="text-gray-400">-</span>
          )}
        </div>
      </td>

      {/* Playlist column */}
      <td className="p-3">
        <div className="flex items-center justify-between">
          <span>{row.playlist_name}</span>
          <span className="text-gray-400 text-sm ml-2">#{row.playlist_position}</span>
        </div>
      </td>

      {/* Actions column */}
      <td className="p-3">
        <button className="p-1 text-gray-400 hover:text-white hover:bg-gray-700 rounded-md">
          <MoreHorizontal className="w-4 h-4" />
        </button>
      </td>
    </tr>
  ), [currentView]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 bg-gray-900 text-white">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-400 mx-auto mb-4"></div>
          <p>Loading data...</p>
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
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded"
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
      <div className="flex items-center justify-between p-4 border-b border-gray-800">
        <div className="flex flex-col gap-2">
          <div className="flex items-center gap-4">
            <span className="text-lg font-semibold">
              Layout {getLayoutNumber()}: {getLayoutDescription()}
            </span>
            <span className="text-sm text-gray-400">
              ({filteredAndSortedData.length} {filteredAndSortedData.length === 1 ? 'entry' : 'entries'})
            </span>
          </div>
          
          {/* Controls */}
          <div className="flex items-center gap-4 flex-wrap">
            {/* View Toggle */}
            <button
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 rounded"
              onClick={() => setCurrentView(
                currentView === VIEW_TYPES.CREATOR ? VIEW_TYPES.SONG : VIEW_TYPES.CREATOR
              )}
            >
              {currentView === VIEW_TYPES.CREATOR ? 'Switch to Song View' : 'Switch to Creator View'}
            </button>

            {/* Order Toggle */}
            <button
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 rounded"
              onClick={() => setCurrentOrder(
                currentOrder === ORDER_TYPES.PLAYLIST ? ORDER_TYPES.HOTTEST : ORDER_TYPES.PLAYLIST
              )}
            >
              <ArrowDownUp className="w-4 h-4" />
              {currentOrder === ORDER_TYPES.PLAYLIST ? 'Playlist Order' : 'Hottest Order'}
            </button>

            {/* Credit Filter */}
            <div className="filter-dropdown">
              <FilterDropdown
                label="Credit Filter"
                options={availableCredits}
                selected={selectedCredits}
                onSelect={setSelectedCredits}
                isOpen={showCreditFilter}
                onToggle={() => setShowCreditFilter(!showCreditFilter)}
              />
            </div>

            {/* Playlist Filter */}
            <div className="filter-dropdown">
              <FilterDropdown
                label="Playlist Filter"
                options={availablePlaylists}
                selected={selectedPlaylists}
                onSelect={setSelectedPlaylists}
                isOpen={showPlaylistFilter}
                onToggle={() => setShowPlaylistFilter(!showPlaylistFilter)}
              />
            </div>

            {/* Reset Filters */}
            <button
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 rounded"
              onClick={resetFilters}
            >
              <RotateCcw className="w-4 h-4" />
              Reset Filters
            </button>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="flex-1 overflow-auto">
        <table className="w-full border-collapse">
          
          {/* Table Header */}
          <thead>
            <tr className="border-b border-gray-800 bg-gray-800/50">
              <th className="p-3 text-left text-gray-400 font-medium">
                {currentView === VIEW_TYPES.CREATOR ? 'Creator Name' : 'Song Title'}
              </th>
              <th className="p-3 text-left text-gray-400 font-medium">
                {currentView === VIEW_TYPES.CREATOR ? 'Song Title' : 'Creator Name'}
              </th>
              <th className="p-3 text-left text-gray-400 font-medium">Credits</th>
              <th className="p-3 text-left text-gray-400 font-medium">Playlist</th>
              <th className="p-3 text-left text-gray-400 font-medium">Actions</th>
            </tr>
          </thead>
          
          {/* Table Body */}
          <tbody>
            {filteredAndSortedData.length > 0 ? (
              filteredAndSortedData.map((row, index) => renderTableRow(row, index))
            ) : (
              <tr>
                <td colSpan="5" className="p-8 text-center text-gray-400">
                  No data matches the current filters
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
} 
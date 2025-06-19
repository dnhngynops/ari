import React, { useState, useEffect } from 'react';
import { Search, Filter, ExternalLink, Music, Users as UsersIcon } from 'lucide-react';

interface Song {
  id: number;
  title: string;
  artist_name: string;
  album_name?: string;
  duration_ms?: number;
  popularity?: number;
  spotify_url?: string;
  songwriters: string[];
  credit_types: string[];
  current_playlist?: string;
  created_at: string;
}

interface PaginationInfo {
  page: number;
  limit: number;
  total: number;
  pages: number;
}

export const SongsExplorer: React.FC = () => {
  const [songs, setSongs] = useState<Song[]>([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState<PaginationInfo>({
    page: 1,
    limit: 50,
    total: 0,
    pages: 0
  });
  const [search, setSearch] = useState('');
  const [artistFilter, setArtistFilter] = useState('');

  const fetchSongs = async (page = 1, searchTerm = search, artist = artistFilter) => {
    setLoading(true);
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        limit: pagination.limit.toString(),
        ...(searchTerm && { search: searchTerm }),
        ...(artist && { artist: artist })
      });

      const response = await fetch(`/api/songs?${params}`);
      const data = await response.json();
      
      setSongs(data.songs);
      setPagination(data.pagination);
    } catch (error) {
      console.error('Error fetching songs:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSongs();
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchSongs(1, search, artistFilter);
  };

  const formatDuration = (ms?: number) => {
    if (!ms) return '-';
    const minutes = Math.floor(ms / 60000);
    const seconds = Math.floor((ms % 60000) / 1000);
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  const getCreditTypeColor = (type: string) => {
    const colors = {
      'writer': 'bg-blue-600/20 text-blue-300 border-blue-500/30',
      'producer': 'bg-green-600/20 text-green-300 border-green-500/30'
    };
    return colors[type as keyof typeof colors] || 'bg-gray-600/20 text-gray-300 border-gray-500/30';
  };

  if (loading && songs.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-400"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white">Songs Explorer</h1>
        <p className="text-gray-400 mt-2">
          Browse and search through {pagination.total.toLocaleString()} songs in your database
        </p>
      </div>

      {/* Search and Filters */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <form onSubmit={handleSearch} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Search songs or artists..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
              />
            </div>
            <div className="relative">
              <UsersIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Filter by artist..."
                value={artistFilter}
                onChange={(e) => setArtistFilter(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
              />
            </div>
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition-colors flex items-center gap-2"
            >
              <Filter className="w-4 h-4" />
              Search
            </button>
          </div>
        </form>
      </div>

      {/* Results Table */}
      <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-700">
              <tr>
                <th className="text-left p-4 text-gray-300 font-medium">Song</th>
                <th className="text-left p-4 text-gray-300 font-medium">Artist</th>
                <th className="text-left p-4 text-gray-300 font-medium">Album</th>
                <th className="text-left p-4 text-gray-300 font-medium">Duration</th>
                <th className="text-left p-4 text-gray-300 font-medium">Credits</th>
                <th className="text-left p-4 text-gray-300 font-medium">Songwriters</th>
                <th className="text-left p-4 text-gray-300 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {songs.map((song) => (
                <tr key={song.id} className="border-t border-gray-700 hover:bg-gray-700/50">
                  <td className="p-4">
                    <div className="flex items-center gap-2">
                      <Music className="w-4 h-4 text-gray-400" />
                      <span className="text-white font-medium">{song.title}</span>
                    </div>
                  </td>
                  <td className="p-4 text-gray-300">{song.artist_name}</td>
                  <td className="p-4 text-gray-300">{song.album_name || '-'}</td>
                  <td className="p-4 text-gray-300">{formatDuration(song.duration_ms)}</td>
                  <td className="p-4">
                    <div className="flex flex-wrap gap-1">
                      {song.credit_types.map((type, idx) => (
                        <span
                          key={idx}
                          className={`px-2 py-1 rounded text-xs border ${getCreditTypeColor(type)}`}
                        >
                          {type}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td className="p-4">
                    <div className="text-gray-300 text-sm">
                      {song.songwriters.length > 0 ? (
                        <span>{song.songwriters.slice(0, 2).join(', ')}</span>
                      ) : (
                        <span>-</span>
                      )}
                      {song.songwriters.length > 2 && (
                        <span className="text-gray-500"> +{song.songwriters.length - 2} more</span>
                      )}
                    </div>
                  </td>
                  <td className="p-4">
                    {song.spotify_url && (
                      <a
                        href={song.spotify_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-green-400 hover:text-green-300 transition-colors"
                      >
                        <ExternalLink className="w-4 h-4" />
                      </a>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="bg-gray-700 px-6 py-4 flex items-center justify-between border-t border-gray-600">
          <div className="text-gray-400 text-sm">
            Showing {((pagination.page - 1) * pagination.limit) + 1} to{' '}
            {Math.min(pagination.page * pagination.limit, pagination.total)} of{' '}
            {pagination.total.toLocaleString()} results
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => fetchSongs(pagination.page - 1)}
              disabled={pagination.page <= 1}
              className="px-4 py-2 bg-gray-600 text-white rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-500 transition-colors"
            >
              Previous
            </button>
            <span className="text-gray-300">
              Page {pagination.page} of {pagination.pages}
            </span>
            <button
              onClick={() => fetchSongs(pagination.page + 1)}
              disabled={pagination.page >= pagination.pages}
              className="px-4 py-2 bg-gray-600 text-white rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-500 transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}; 
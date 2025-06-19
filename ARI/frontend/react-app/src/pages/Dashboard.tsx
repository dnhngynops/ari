import React, { useState, useEffect } from 'react';
import { Music, Users, ListMusic, TrendingUp } from 'lucide-react';

interface Stats {
  songs_count: number;
  songwriters_count: number;
  playlists_count: number;
  unique_artists: number;
  credit_types: { [key: string]: number };
  recent_songs: Array<{
    title: string;
    artist_name: string;
    created_at: string;
  }>;
}

const StatCard: React.FC<{ 
  title: string; 
  value: number; 
  icon: React.ElementType; 
  color: string;
}> = ({ title, value, icon: Icon, color }) => (
  <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-gray-400 text-sm">{title}</p>
        <p className="text-2xl font-bold text-white">{value.toLocaleString()}</p>
      </div>
      <div className={`p-3 rounded-lg ${color}`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
    </div>
  </div>
);

export const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        setStats(data);
      } catch (error) {
        console.error('Error fetching stats:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-400"></div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="text-center text-gray-400 py-8">
        Failed to load dashboard statistics
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white">Music Industry Dashboard</h1>
        <p className="text-gray-400 mt-2">
          Overview of your music database and analytics
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Songs"
          value={stats.songs_count}
          icon={Music}
          color="bg-blue-600"
        />
        <StatCard
          title="Songwriters"
          value={stats.songwriters_count}
          icon={Users}
          color="bg-green-600"
        />
        <StatCard
          title="Playlists"
          value={stats.playlists_count}
          icon={ListMusic}
          color="bg-purple-600"
        />
        <StatCard
          title="Unique Artists"
          value={stats.unique_artists}
          icon={TrendingUp}
          color="bg-amber-600"
        />
      </div>

      {/* Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Credit Types */}
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h2 className="text-xl font-semibold text-white mb-4">Credit Types</h2>
          <div className="space-y-3">
            {Object.entries(stats.credit_types).map(([type, count]) => (
              <div key={type} className="flex items-center justify-between">
                <span className="text-gray-300 capitalize">{type}</span>
                <span className="text-white font-medium">{count.toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Recent Songs */}
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h2 className="text-xl font-semibold text-white mb-4">Recent Songs</h2>
          <div className="space-y-3">
            {stats.recent_songs.slice(0, 8).map((song, index) => (
              <div key={index} className="flex items-start justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-white font-medium truncate">{song.title}</p>
                  <p className="text-gray-400 text-sm truncate">{song.artist_name}</p>
                </div>
                <span className="text-gray-500 text-xs ml-2 whitespace-nowrap">
                  {new Date(song.created_at).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h2 className="text-xl font-semibold text-white mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-3 rounded-lg transition-colors">
            View All Songs
          </button>
          <button className="bg-green-600 hover:bg-green-700 text-white px-4 py-3 rounded-lg transition-colors">
            Explore Songwriters
          </button>
          <button className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-3 rounded-lg transition-colors">
            Analyze Trends
          </button>
        </div>
      </div>
    </div>
  );
}; 
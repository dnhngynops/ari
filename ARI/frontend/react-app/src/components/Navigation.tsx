import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, 
  Music, 
  Users, 
  ListMusic, 
  BarChart3, 
  Database 
} from 'lucide-react';

const navigationItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/songs', label: 'Songs Explorer', icon: Music },
  { path: '/songwriters', label: 'Songwriters', icon: Users },
  { path: '/playlists', label: 'Playlists', icon: ListMusic },
  { path: '/analytics', label: 'Analytics', icon: BarChart3 },
];

export const Navigation: React.FC = () => {
  const location = useLocation();

  return (
    <nav className="fixed left-0 top-0 h-full w-64 bg-gray-800 border-r border-gray-700 flex flex-col">
      {/* Header */}
      <div className="p-6 border-b border-gray-700">
        <div className="flex items-center gap-3">
          <Database className="w-8 h-8 text-blue-400" />
          <div>
            <h1 className="text-xl font-bold text-white">Music Industry</h1>
            <p className="text-sm text-gray-400">Database Explorer</p>
          </div>
        </div>
      </div>

      {/* Navigation Items */}
      <div className="flex-1 p-4">
        <ul className="space-y-2">
          {navigationItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            
            return (
              <li key={item.path}>
                <Link
                  to={item.path}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  <span>{item.label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-700">
        <div className="text-xs text-gray-500">
          <p>Music Industry DB</p>
          <p>v1.0.0</p>
        </div>
      </div>
    </nav>
  );
}; 
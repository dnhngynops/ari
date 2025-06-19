import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Navigation } from './components/Navigation';
import { Dashboard } from './pages/Dashboard';
import { SongsExplorer } from './pages/SongsExplorer';
import { SongwritersView } from './pages/SongwritersView';
import { PlaylistsView } from './pages/PlaylistsView';
import { AnalyticsView } from './pages/AnalyticsView';
import './App.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-900 text-white">
        <Navigation />
        <main className="ml-64 p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/songs" element={<SongsExplorer />} />
            <Route path="/songwriters" element={<SongwritersView />} />
            <Route path="/playlists" element={<PlaylistsView />} />
            <Route path="/analytics" element={<AnalyticsView />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App; 
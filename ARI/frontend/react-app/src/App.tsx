import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Navigation } from './components/Navigation';
import { Dashboard } from './pages/Dashboard';
import ProducersView from './pages/ProducersView.jsx';
import SongwritersView from './pages/SongwritersView.jsx';
import ArtistsView from './pages/ArtistsView.jsx';
import AdminTableView from './pages/AdminTableView';
import './App.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-900 text-white">
        <Navigation />
        <main className="ml-64 p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/producers" element={<ProducersView />} />
            <Route path="/songwriters" element={<SongwritersView />} />
            <Route path="/artists" element={<ArtistsView />} />
            <Route path="/admin" element={<AdminTableView />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App; 
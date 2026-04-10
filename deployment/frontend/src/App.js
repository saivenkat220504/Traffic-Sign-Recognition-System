import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Predict from './pages/Predict';
import LiveCam from './pages/LiveCam';
import History from './pages/History';
import Dashboard from './pages/Dashboard';
import './App.css';

export default function App() {
  return (
    <div className="app">
      <Navbar />
      <main className="main">
        <Routes>
          <Route path="/"          element={<Home />} />
          <Route path="/predict"   element={<Predict />} />
          <Route path="/webcam"    element={<LiveCam />} />
          <Route path="/history"   element={<History />} />
          <Route path="/dashboard" element={<Dashboard />} />
        </Routes>
      </main>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { Routes, Route, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Toaster } from 'react-hot-toast';

// Components
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import VoiceControl from './components/VoiceControl';

// Pages
import ChatPage from './pages/ChatPage';
import ImagesPage from './pages/ImagesPage';
import FilesPage from './pages/FilesPage';
import ResearchPage from './pages/ResearchPage';
import SecurityPage from './pages/SecurityPage';
import SettingsPage from './pages/SettingsPage';

// Store
import { useAppStore } from './store/appStore';

// API
import { checkServices } from './api/services';

function App() {
  const [isLoading, setIsLoading] = useState(true);
  const location = useLocation();
  
  const { isSidebarOpen, toggleSidebar, serviceStatus, updateServiceStatus } = useAppStore();

  useEffect(() => {
    const initializeApp = async () => {
      try {
        // Check all services status
        const status = await checkServices();
        updateServiceStatus(status);
        
        // Simulate loading time for smooth experience
        setTimeout(() => {
          setIsLoading(false);
        }, 1500);
      } catch (error) {
        console.error('Failed to initialize app:', error);
        setIsLoading(false);
      }
    };

    initializeApp();
  }, [updateServiceStatus]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-dark-950 flex items-center justify-center">
        <div className="text-center">
          <div className="jarvis-logo text-6xl font-display font-bold mb-8">
            JARVIS 2.0
          </div>
          <div className="loading-spinner mx-auto mb-4"></div>
          <p className="text-slate-400 text-lg">Initializing AI Systems...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-dark-950 text-slate-100">
      {/* Background Effects */}
      <div className="fixed inset-0 bg-gradient-radial pointer-events-none"></div>
      
      {/* Main Layout */}
      <div className="flex h-screen">
        {/* Sidebar */}
        <Sidebar />
        
        {/* Main Content */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Header */}
          <Header 
            servicesStatus={serviceStatus}
            onMenuClick={toggleSidebar}
          />
          
          {/* Page Content */}
          <main className="flex-1 overflow-hidden">
            <AnimatePresence mode="wait">
              <motion.div
                key={location.pathname}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ duration: 0.3 }}
                className="h-full"
              >
                <Routes>
                  <Route path="/" element={<ChatPage />} />
                  <Route path="/chat" element={<ChatPage />} />
                  <Route path="/images" element={<ImagesPage />} />
                  <Route path="/files" element={<FilesPage />} />
                  <Route path="/research" element={<ResearchPage />} />
                  <Route path="/security" element={<SecurityPage />} />
                  <Route path="/settings" element={<SettingsPage />} />
                </Routes>
              </motion.div>
            </AnimatePresence>
          </main>
        </div>
      </div>
      
      {/* Voice Control */}
      <VoiceControl />
      
      {/* Toast Notifications */}
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#1e293b',
            color: '#f8fafc',
            border: '1px solid #00d4ff',
            borderRadius: '8px',
          },
          success: {
            iconTheme: {
              primary: '#00ff41',
              secondary: '#1e293b',
            },
          },
          error: {
            iconTheme: {
              primary: '#ff0080',
              secondary: '#1e293b',
            },
          },
        }}
      />
    </div>
  );
}

export default App;

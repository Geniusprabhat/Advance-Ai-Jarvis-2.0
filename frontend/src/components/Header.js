import React from 'react';
import { motion } from 'framer-motion';
import { Menu, Bell, User, Wifi, WifiOff } from 'lucide-react';
import { useAppStore } from '../store/appStore';

const Header = ({ servicesStatus, onMenuClick }) => {
  const { isDarkMode, toggleDarkMode } = useAppStore();

  const getOverallStatus = () => {
    if (!servicesStatus || Object.keys(servicesStatus).length === 0) {
      return 'unknown';
    }
    
    const onlineServices = Object.values(servicesStatus).filter(
      service => service.online
    ).length;
    const totalServices = Object.keys(servicesStatus).length;
    
    if (onlineServices === totalServices) return 'all-online';
    if (onlineServices > 0) return 'partial';
    return 'offline';
  };

  const overallStatus = getOverallStatus();

  const getStatusColor = (status) => {
    switch (status) {
      case 'all-online':
        return 'text-green-400';
      case 'partial':
        return 'text-yellow-400';
      case 'offline':
        return 'text-red-400';
      default:
        return 'text-slate-400';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'all-online':
        return <Wifi className="w-4 h-4" />;
      case 'partial':
        return <Wifi className="w-4 h-4" />;
      case 'offline':
        return <WifiOff className="w-4 h-4" />;
      default:
        return <WifiOff className="w-4 h-4" />;
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'all-online':
        return 'All Systems Online';
      case 'partial':
        return 'Partial Connectivity';
      case 'offline':
        return 'Systems Offline';
      default:
        return 'Checking Status...';
    }
  };

  return (
    <motion.header
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      className="bg-dark-900/80 backdrop-blur-xl border-b border-slate-700/50 px-6 py-4"
    >
      <div className="flex items-center justify-between">
        {/* Left Section */}
        <div className="flex items-center space-x-4">
          <button
            onClick={onMenuClick}
            className="lg:hidden p-2 hover:bg-slate-700/50 rounded-lg transition-colors"
          >
            <Menu className="w-5 h-5 text-slate-400" />
          </button>
          
          <div className="hidden lg:flex items-center space-x-2">
            <div className={`p-2 rounded-lg ${getStatusColor(overallStatus)}`}>
              {getStatusIcon(overallStatus)}
            </div>
            <div>
              <p className="text-sm font-medium text-slate-200">
                {getStatusText(overallStatus)}
              </p>
              <p className="text-xs text-slate-400">
                Jarvis AI Assistant
              </p>
            </div>
          </div>
        </div>

        {/* Center Section - Page Title */}
        <div className="flex-1 flex justify-center lg:hidden">
          <h1 className="text-lg font-bold text-gradient">Jarvis 2.0</h1>
        </div>

        {/* Right Section */}
        <div className="flex items-center space-x-3">
          {/* Status Indicator for Mobile */}
          <div className="lg:hidden flex items-center space-x-2">
            <div className={`p-1 rounded ${getStatusColor(overallStatus)}`}>
              {getStatusIcon(overallStatus)}
            </div>
          </div>

          {/* Notifications */}
          <button className="p-2 hover:bg-slate-700/50 rounded-lg transition-colors relative">
            <Bell className="w-5 h-5 text-slate-400" />
            <span className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full"></span>
          </button>

          {/* Theme Toggle */}
          <button
            onClick={toggleDarkMode}
            className="p-2 hover:bg-slate-700/50 rounded-lg transition-colors"
          >
            <div className="w-5 h-5 text-slate-400">
              {isDarkMode ? (
                <svg fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z"
                    clipRule="evenodd"
                  />
                </svg>
              ) : (
                <svg fill="currentColor" viewBox="0 0 20 20">
                  <path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z" />
                </svg>
              )}
            </div>
          </button>

          {/* User Profile */}
          <button className="p-2 hover:bg-slate-700/50 rounded-lg transition-colors">
            <User className="w-5 h-5 text-slate-400" />
          </button>
        </div>
      </div>

      {/* Service Status Bar for Desktop */}
      <div className="hidden lg:flex items-center justify-center mt-4 space-x-6">
        {Object.entries(servicesStatus).map(([service, status]) => (
          <div key={service} className="flex items-center space-x-2">
            <div className={`w-2 h-2 rounded-full ${
              status.online ? 'bg-green-400' : 'bg-red-400'
            }`}></div>
            <span className="text-xs text-slate-400 capitalize">{service}</span>
          </div>
        ))}
      </div>
    </motion.header>
  );
};

export default Header;

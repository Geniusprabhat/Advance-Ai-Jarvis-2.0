import React, { useEffect } from 'react';
import { NavLink } from 'react-router-dom';
import { motion } from 'framer-motion';
import { 
  MessageSquare, 
  Image, 
  FolderOpen, 
  Search, 
  Shield, 
  Settings,
  Menu,
  X,
  Wifi,
  WifiOff
} from 'lucide-react';
import { useAppStore } from '../store/appStore';
import { checkServices } from '../api/services';

const Sidebar = () => {
  const { isSidebarOpen, toggleSidebar, serviceStatus, updateServiceStatus } = useAppStore();

  // Check service status on component mount
  useEffect(() => {
    const checkServiceStatus = async () => {
      try {
        const status = await checkServices();
        updateServiceStatus(status);
      } catch (error) {
        console.error('Failed to check service status:', error);
      }
    };

    checkServiceStatus();
    
    // Check status every 30 seconds
    const interval = setInterval(checkServiceStatus, 30000);
    
    return () => clearInterval(interval);
  }, [updateServiceStatus]);

  const navigationItems = [
    {
      path: '/chat',
      name: 'Chat',
      icon: MessageSquare,
      description: 'AI Conversation'
    },
    {
      path: '/images',
      name: 'Images',
      icon: Image,
      description: 'Image Generation'
    },
    {
      path: '/files',
      name: 'Files',
      icon: FolderOpen,
      description: 'File Management'
    },
    {
      path: '/research',
      name: 'Research',
      icon: Search,
      description: 'Document Analysis'
    },
    {
      path: '/security',
      name: 'Security Lab',
      icon: Shield,
      description: 'Pentesting Tools'
    },
    {
      path: '/settings',
      name: 'Settings',
      icon: Settings,
      description: 'Configuration'
    }
  ];

  const getServiceStatus = (service) => {
    if (!serviceStatus[service]) return 'unknown';
    return serviceStatus[service].online ? 'online' : 'offline';
  };

  const ServiceStatusIndicator = ({ service }) => {
    const status = getServiceStatus(service);
    
    return (
      <div className="flex items-center space-x-2">
        {status === 'online' ? (
          <Wifi className="w-4 h-4 text-green-400" />
        ) : (
          <WifiOff className="w-4 h-4 text-red-400" />
        )}
        <span className={`text-xs ${
          status === 'online' ? 'text-green-400' : 'text-red-400'
        }`}>
          {service}
        </span>
      </div>
    );
  };

  return (
    <>
      {/* Mobile overlay */}
      {isSidebarOpen && (
        <div 
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={toggleSidebar}
        />
      )}

      {/* Sidebar */}
      <motion.aside
        initial={{ x: -300 }}
        animate={{ x: isSidebarOpen ? 0 : -300 }}
        transition={{ type: "spring", stiffness: 300, damping: 30 }}
        className={`fixed left-0 top-0 z-50 h-full w-80 bg-dark-900/95 backdrop-blur-xl border-r border-slate-700/50 shadow-2xl lg:relative lg:translate-x-0`}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-700/50">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-jarvis-400 to-cyan-400 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-lg">J</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-gradient">Jarvis 2.0</h1>
              <p className="text-xs text-slate-400">AI Assistant</p>
            </div>
          </div>
          <button
            onClick={toggleSidebar}
            className="lg:hidden p-2 hover:bg-slate-700/50 rounded-lg transition-colors"
          >
            <X className="w-5 h-5 text-slate-400" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="p-4 space-y-2">
          {navigationItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 group ${
                  isActive
                    ? 'bg-jarvis-600/20 text-jarvis-400 border border-jarvis-500/50'
                    : 'text-slate-300 hover:bg-slate-700/50 hover:text-white'
                }`
              }
            >
              <item.icon className="w-5 h-5" />
              <div className="flex-1">
                <div className="font-medium">{item.name}</div>
                <div className="text-xs text-slate-400 group-hover:text-slate-300">
                  {item.description}
                </div>
              </div>
            </NavLink>
          ))}
        </nav>

        {/* Service Status */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-slate-700/50 bg-dark-900/50">
          <h3 className="text-sm font-medium text-slate-300 mb-3">Service Status</h3>
          <div className="space-y-2">
            <ServiceStatusIndicator service="llm" />
            <ServiceStatusIndicator service="sd" />
            <ServiceStatusIndicator service="voice" />
            <ServiceStatusIndicator service="files" />
            <ServiceStatusIndicator service="research" />
            <ServiceStatusIndicator service="security" />
          </div>
        </div>
      </motion.aside>
    </>
  );
};

export default Sidebar;

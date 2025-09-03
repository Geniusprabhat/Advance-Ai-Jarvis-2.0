import React from 'react';
import { motion } from 'framer-motion';
import { Settings } from 'lucide-react';

const SettingsPage = () => {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-6 border-b border-slate-700/50">
        <div>
          <h1 className="text-2xl font-bold text-gradient">Settings</h1>
          <p className="text-slate-400">Configure Jarvis AI Assistant</p>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="text-center"
        >
          <div className="w-24 h-24 bg-gradient-to-br from-jarvis-400 to-cyan-400 rounded-full flex items-center justify-center mx-auto mb-6">
            <Settings className="w-12 h-12 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-slate-200 mb-2">
            Settings Coming Soon
          </h2>
          <p className="text-slate-400 max-w-md">
            This page will allow you to configure all aspects of Jarvis AI Assistant.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default SettingsPage;

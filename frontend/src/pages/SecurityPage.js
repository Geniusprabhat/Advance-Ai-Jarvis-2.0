import React from 'react';
import { motion } from 'framer-motion';
import { Shield, Settings } from 'lucide-react';

const SecurityPage = () => {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-6 border-b border-slate-700/50">
        <div>
          <h1 className="text-2xl font-bold text-gradient">Security Lab</h1>
          <p className="text-slate-400">Pentesting tools and network analysis</p>
        </div>
        
        <div className="flex items-center space-x-2">
          <button className="jarvis-button-secondary">
            <Settings className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          className="text-center"
        >
          <div className="w-24 h-24 bg-gradient-to-br from-jarvis-400 to-cyan-400 rounded-full flex items-center justify-center mx-auto mb-6">
            <Shield className="w-12 h-12 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-slate-200 mb-2">
            Security Lab Coming Soon
          </h2>
          <p className="text-slate-400 max-w-md">
            This page will feature pentesting tools, network scanning, and security analysis capabilities.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default SecurityPage;

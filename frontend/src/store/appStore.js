import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useAppStore = create(
  persist(
    (set, get) => ({
      // UI State
      isSidebarOpen: true,
      isDarkMode: true,
      currentPage: 'chat',
      
      // Voice State
      isListening: false,
      isSpeaking: false,
      wakeWordDetected: false,
      
      // Chat State
      messages: [],
      currentConversation: null,
      isLoadingResponse: false,
      
      // Image Generation State
      generatedImages: [],
      isGeneratingImage: false,
      
      // File Management State
      files: [],
      currentFile: null,
      
      // Research State
      documents: [],
      searchResults: [],
      
      // Security State
      scanResults: [],
      activeScans: [],
      
      // Service Status
      serviceStatus: {
        llm: { online: false, message: 'Offline' },
        sd: { online: false, message: 'Offline' },
        voice: { online: false, message: 'Offline' },
        files: { online: false, message: 'Offline' },
        research: { online: false, message: 'Offline' },
        security: { online: false, message: 'Offline' },
      },
      
      // Settings
      settings: {
        llm: {
          model: 'llama3:8b',
          temperature: 0.7,
          maxTokens: 2048,
        },
        sd: {
          model: 'realistic-vision-v5.1',
          steps: 20,
          cfgScale: 7.5,
        },
        voice: {
          wakeWord: 'jarvis',
          voiceSpeed: 1.0,
        },
        ui: {
          theme: 'dark',
          animations: true,
          soundEffects: true,
        },
      },
      
      // Actions
      toggleSidebar: () => set((state) => ({ isSidebarOpen: !state.isSidebarOpen })),
      
      setCurrentPage: (page) => set({ currentPage: page }),
      
      toggleDarkMode: () => set((state) => ({ 
        isDarkMode: !state.isDarkMode,
        settings: {
          ...state.settings,
          ui: {
            ...state.settings.ui,
            theme: !state.isDarkMode ? 'dark' : 'light',
          },
        },
      })),
      
      // Voice Actions
      setListening: (isListening) => set({ isListening }),
      setSpeaking: (isSpeaking) => set({ isSpeaking }),
      setWakeWordDetected: (detected) => set({ wakeWordDetected: detected }),
      
      // Chat Actions
      addMessage: (message) => set((state) => ({
        messages: [...state.messages, message],
      })),
      
      updateLastMessage: (content) => set((state) => ({
        messages: state.messages.map((msg, index) => 
          index === state.messages.length - 1 
            ? { ...msg, content: content }
            : msg
        ),
      })),
      
      setLoadingResponse: (loading) => set({ isLoadingResponse: loading }),
      
      clearMessages: () => set({ messages: [] }),
      
      // Image Actions
      addGeneratedImage: (image) => set((state) => ({
        generatedImages: [...state.generatedImages, image],
      })),
      
      setGeneratingImage: (generating) => set({ isGeneratingImage: generating }),
      
      // File Actions
      setFiles: (files) => set({ files }),
      setCurrentFile: (file) => set({ currentFile: file }),
      
      // Research Actions
      setDocuments: (documents) => set({ documents }),
      setSearchResults: (results) => set({ searchResults: results }),
      
      // Security Actions
      addScanResult: (result) => set((state) => ({
        scanResults: [...state.scanResults, result],
      })),
      
      setActiveScans: (scans) => set({ activeScans: scans }),
      
      // Service Status Actions
      updateServiceStatus: (status) => set({ serviceStatus: status }),
      updateSingleServiceStatus: (service, status) => set((state) => ({
        serviceStatus: {
          ...state.serviceStatus,
          [service]: status,
        },
      })),
      
      // Settings Actions
      updateSettings: (section, settings) => set((state) => ({
        settings: {
          ...state.settings,
          [section]: {
            ...state.settings[section],
            ...settings,
          },
        },
      })),
      
      // Utility Actions
      resetState: () => set({
        messages: [],
        generatedImages: [],
        files: [],
        documents: [],
        searchResults: [],
        scanResults: [],
        activeScans: [],
      }),
    }),
    {
      name: 'jarvis-store',
      partialize: (state) => ({
        isDarkMode: state.isDarkMode,
        settings: state.settings,
        messages: state.messages.slice(-50), // Keep last 50 messages
        generatedImages: state.generatedImages.slice(-20), // Keep last 20 images
      }),
    }
  )
);

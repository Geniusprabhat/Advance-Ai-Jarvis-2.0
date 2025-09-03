import axios from 'axios';

// API Base URLs
const API_BASE_URLS = {
  llm: 'http://localhost:8001',
  sd: 'http://localhost:8002',
  voice: 'http://localhost:8003',
  files: 'http://localhost:8004',
  research: 'http://localhost:8005',
  security: 'http://localhost:8006',
};

// Create axios instances for each service
const createApiClient = (baseURL) => {
  return axios.create({
    baseURL,
    timeout: 30000,
    headers: {
      'Content-Type': 'application/json',
    },
  });
};

const apiClients = {
  llm: createApiClient(API_BASE_URLS.llm),
  sd: createApiClient(API_BASE_URLS.sd),
  voice: createApiClient(API_BASE_URLS.voice),
  files: createApiClient(API_BASE_URLS.files),
  research: createApiClient(API_BASE_URLS.research),
  security: createApiClient(API_BASE_URLS.security),
};

// Service Status Check
export const checkServices = async () => {
  const status = {};
  
  for (const [service, client] of Object.entries(apiClients)) {
    try {
      const response = await client.get('/');
      status[service] = {
        online: true,
        message: response.data.message || 'Online',
      };
    } catch (error) {
      status[service] = {
        online: false,
        message: error.message || 'Offline',
      };
    }
  }
  
  return status;
};

// LLM API
export const llmApi = {
  // Get available models
  getModels: async () => {
    const response = await apiClients.llm.get('/models');
    return response.data;
  },
  
  // Send chat message
  chat: async (message, options = {}) => {
    const response = await apiClients.llm.post('/chat', {
      message,
      model: options.model || 'llama3:8b',
      temperature: options.temperature || 0.7,
      max_tokens: options.maxTokens || 2048,
      stream: options.stream || false,
    });
    return response.data;
  },
  
  // Stream chat response
  chatStream: async (message, options = {}, onChunk) => {
    const ws = new WebSocket(`ws://localhost:8001/chat/stream`);
    
    return new Promise((resolve, reject) => {
      ws.onopen = () => {
        ws.send(JSON.stringify({
          message,
          model: options.model || 'llama3:8b',
          temperature: options.temperature || 0.7,
          max_tokens: options.maxTokens || 2048,
        }));
      };
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (onChunk) onChunk(data);
        if (data.done) {
          ws.close();
          resolve(data);
        }
      };
      
      ws.onerror = (error) => {
        reject(error);
      };
    });
  },
};

// Stable Diffusion API
export const sdApi = {
  // Get available models
  getModels: async () => {
    const response = await apiClients.sd.get('/models');
    return response.data;
  },
  
  // Get available samplers
  getSamplers: async () => {
    const response = await apiClients.sd.get('/samplers');
    return response.data;
  },
  
  // Generate image
  generateImage: async (prompt, options = {}) => {
    const response = await apiClients.sd.post('/generate', {
      prompt,
      negative_prompt: options.negativePrompt || '',
      steps: options.steps || 20,
      cfg_scale: options.cfgScale || 7.5,
      width: options.width || 512,
      height: options.height || 512,
      seed: options.seed || -1,
      model: options.model || 'realistic-vision-v5.1',
      sampler: options.sampler || 'DPM++ 2M Karras',
    });
    return response.data;
  },
  
  // Edit image (inpainting)
  editImage: async (image, mask, prompt, options = {}) => {
    const response = await apiClients.sd.post('/edit', {
      image,
      mask,
      prompt,
      negative_prompt: options.negativePrompt || '',
      steps: options.steps || 20,
      cfg_scale: options.cfgScale || 7.5,
      denoising_strength: options.denoisingStrength || 0.75,
    });
    return response.data;
  },
  
  // Upscale image
  upscaleImage: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await apiClients.sd.post('/upscale', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

// Voice API
export const voiceApi = {
  // Get available voices
  getVoices: async () => {
    const response = await apiClients.voice.get('/voices');
    return response.data;
  },
  
  // Text to speech
  textToSpeech: async (text, options = {}) => {
    const response = await apiClients.voice.post('/tts', {
      text,
      voice: options.voice || 'default',
      speed: options.speed || 1.0,
    });
    return response.data;
  },
  
  // Speech to text
  speechToText: async (audioData) => {
    const response = await apiClients.voice.post('/stt', audioData);
    return response.data;
  },
  
  // Stream voice processing
  streamVoice: async (onMessage) => {
    const ws = new WebSocket(`ws://localhost:8003/voice/stream`);
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (onMessage) onMessage(data);
    };
    
    return ws;
  },
};

// File Management API
export const filesApi = {
  // List files
  listFiles: async (path = '') => {
    const response = await apiClients.files.get(`/list?path=${path}`);
    return response.data;
  },
  
  // Read file
  readFile: async (filePath) => {
    const response = await apiClients.files.get(`/read/${filePath}`);
    return response.data;
  },
  
  // Create file
  createFile: async (path, content, fileType = 'text') => {
    const response = await apiClients.files.post('/create', {
      path,
      content,
      file_type: fileType,
    });
    return response.data;
  },
  
  // Edit file
  editFile: async (path, instructions, content = null) => {
    const response = await apiClients.files.post('/edit', {
      path,
      instructions,
      content,
    });
    return response.data;
  },
  
  // Delete file
  deleteFile: async (filePath) => {
    const response = await apiClients.files.delete(`/delete/${filePath}`);
    return response.data;
  },
  
  // Upload file
  uploadFile: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await apiClients.files.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
  
  // Search files
  searchFiles: async (query, fileTypes = [], maxResults = 10) => {
    const response = await apiClients.files.post('/search', {
      query,
      file_types: fileTypes,
      max_results: maxResults,
    });
    return response.data;
  },
};

// Research API
export const researchApi = {
  // Ingest documents
  ingestDocuments: async (folderPath, options = {}) => {
    const response = await apiClients.research.post('/ingest', {
      folder_path: folderPath,
      chunk_size: options.chunkSize || 1000,
      overlap: options.overlap || 200,
    });
    return response.data;
  },
  
  // Query documents
  queryDocuments: async (query, options = {}) => {
    const response = await apiClients.research.post('/query', {
      query,
      top_k: options.topK || 5,
      include_metadata: options.includeMetadata !== false,
    });
    return response.data;
  },
  
  // List documents
  listDocuments: async () => {
    const response = await apiClients.research.get('/documents');
    return response.data;
  },
  
  // Delete document
  deleteDocument: async (docId) => {
    const response = await apiClients.research.delete(`/documents/${docId}`);
    return response.data;
  },
  
  // Upload document
  uploadDocument: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await apiClients.research.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
  
  // Get statistics
  getStats: async () => {
    const response = await apiClients.research.get('/stats');
    return response.data;
  },
};

// Security API
export const securityApi = {
  // Get available tools
  getTools: async () => {
    const response = await apiClients.security.get('/tools');
    return response.data;
  },
  
  // Network scan
  scanNetwork: async (target, options = {}) => {
    const response = await apiClients.security.post('/scan/network', {
      target,
      scan_type: options.scanType || 'basic',
      ports: options.ports || '1-1000',
    });
    return response.data;
  },
  
  // Vulnerability scan
  scanVulnerability: async (target, options = {}) => {
    const response = await apiClients.security.post('/scan/vulnerability', {
      target,
      scan_type: options.scanType || 'default',
      options: options.scanOptions || {},
    });
    return response.data;
  },
  
  // Execute command
  executeCommand: async (command, tool = 'custom', args = []) => {
    const response = await apiClients.security.post('/execute', {
      command,
      tool,
      arguments: args,
    });
    return response.data;
  },
  
  // Get scan status
  getScanStatus: async (scanId) => {
    const response = await apiClients.security.get(`/status/${scanId}`);
    return response.data;
  },
  
  // Get scan results
  getScanResults: async () => {
    const response = await apiClients.security.get('/results');
    return response.data;
  },
};

// Utility functions
export const apiUtils = {
  // Check if service is online
  isServiceOnline: async (service) => {
    try {
      await apiClients[service].get('/');
      return true;
    } catch {
      return false;
    }
  },
  
  // Get service URL
  getServiceUrl: (service) => API_BASE_URLS[service],
  
  // Handle API errors
  handleError: (error) => {
    if (error.response) {
      return {
        error: true,
        message: error.response.data?.detail || error.response.data?.message || 'API Error',
        status: error.response.status,
      };
    } else if (error.request) {
      return {
        error: true,
        message: 'Service unavailable',
        status: 0,
      };
    } else {
      return {
        error: true,
        message: error.message || 'Unknown error',
        status: 0,
      };
    }
  },
};

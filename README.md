# 🚀 Jarvis 2.0 - Advanced AI Assistant

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Node.js](https://img.shields.io/badge/Node.js-18+-green.svg)](https://nodejs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Under%20Development-orange.svg)](https://github.com/Geniusprabhat/jarvis-2.0)

> **Jarvis 2.0** - A cutting-edge, offline AI assistant inspired by Tony Stark's Jarvis, running entirely on your local machine with advanced AI capabilities.

## 🌟 Features

### 🤖 **Core AI Brain**
- **Local LLM Integration**: LLaMA-3, Mistral 7B/13B via Ollama
- **No Content Filters**: Complete freedom - you control it privately
- **Streaming Responses**: Real-time AI conversation with context awareness
- **Multi-Model Support**: Switch between different AI models seamlessly

### 🎨 **Advanced Image Generation**
- **Stable Diffusion**: AUTOMATIC1111 WebUI integration
- **Full Creative Control**: Generate any type of image without restrictions
- **Advanced Editing**: Inpainting, outpainting, upscaling, and more
- **Batch Processing**: Generate multiple images simultaneously

### 🎤 **Voice Interface**
- **Speech Recognition**: Whisper.cpp offline STT
- **Voice Synthesis**: Coqui TTS local models
- **Wake Word Detection**: "Jarvis" activation system
- **Full Duplex Communication**: Continuous conversation mode

### 📁 **Intelligent File Management**
- **AI File Creation**: Generate and edit any file type
- **Code Assistance**: Intelligent code generation and debugging
- **File Browser**: Modern UI for managing AI-created files
- **Document Processing**: Support for multiple file formats

### 🔬 **Research & Knowledge Engine**
- **Local RAG System**: ChromaDB vector storage
- **Document Analysis**: Auto-learn from your document folders
- **Knowledge Synthesis**: Intelligent document processing and summarization
- **Research Automation**: AI-powered research assistance

### 🛡️ **Security Lab (Research Edition)**
- **Pentesting Tools**: Nmap, Metasploit, SQLMap integration
- **Local Network Analysis**: Safe execution in isolated environment
- **Command Automation**: AI-suggested security commands
- **Vulnerability Assessment**: Comprehensive security testing tools

### 🎭 **Cinematic User Interface**
- **Holographic Design**: Dark theme with neon blue accents
- **Animated Panels**: Smooth Framer Motion animations
- **Voice Radar**: Real-time listening visualization
- **Multi-tab Interface**: Chat, Images, Files, Research, Security

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11 (64-bit)
- **RAM**: 16GB+ (32GB recommended)
- **GPU**: NVIDIA GPU with 8GB+ VRAM (for Stable Diffusion)
- **Storage**: 50GB+ free disk space
- **Python**: 3.10 or higher

### Required Software
- [Python 3.10+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/)
- [Git](https://git-scm.com/)
- [Ollama](https://ollama.ai/) (for LLM)
- [AUTOMATIC1111 WebUI](https://github.com/AUTOMATIC1111/stable-diffusion-webui)

## 🛠️ Installation

### 1. Clone Repository
```bash
git clone https://github.com/Geniusprabhat/jarvis-2.0.git
cd jarvis-2.0
```

### 2. Install Python Dependencies
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Install Node.js Dependencies
```bash
cd frontend
npm install
cd ..
```

### 4. Download AI Models

#### LLM Models (via Ollama)
```bash
# Install Ollama first, then:
ollama pull llama3:8b
ollama pull mistral:7b
ollama pull codellama:7b
```

#### Stable Diffusion Models
- Download models to `ai_models/stable_diffusion/`
- Recommended: Realistic Vision, Deliberate, DreamShaper

#### Voice Models
- Download Whisper models to `ai_models/whisper/`
- Download Coqui TTS models to `ai_models/tts/`

### 5. Configure Services

#### Ollama Setup
```bash
# Start Ollama service
ollama serve
```

#### AUTOMATIC1111 Setup
```bash
# Navigate to your AUTOMATIC1111 installation
cd path/to/stable-diffusion-webui
# Start with API enabled
python launch.py --api --listen --port 7860
```

## 🚀 Quick Start

### Option 1: All-in-One Script (Windows)
```bash
start_all.bat
```

### Option 2: Manual Start
```bash
# Terminal 1: Start LLM backend
python backend/llm_server.py

# Terminal 2: Start Stable Diffusion
python backend/sd_server.py

# Terminal 3: Start Voice services
python backend/voice_server.py

# Terminal 4: Start Frontend
cd frontend
npm start
```

## 📁 Project Structure

```
Jarvis 2.0/
├── backend/                 # Python backend services
│   ├── llm_server.py       # LLM integration
│   ├── sd_server.py        # Stable Diffusion API
│   ├── voice_server.py     # STT/TTS services
│   ├── file_manager.py     # File operations
│   ├── research_engine.py  # RAG system
│   └── security_lab.py     # Pentesting tools
├── frontend/               # React Electron UI
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/         # UI pages
│   │   └── store/         # State management
│   └── public/            # Static assets
├── ai_models/             # Downloaded AI models
├── scripts/               # Utility scripts
├── data/                  # Application data
├── config/               # Configuration files
└── logs/                 # Application logs
```

## 🔧 Configuration

### Environment Variables
Create `.env` file in root directory:
```env
OLLAMA_HOST=http://localhost:11434
SD_HOST=http://localhost:7860
VOICE_DEVICE=default
WAKE_WORD=jarvis
RESEARCH_MODE=true
```

### Model Configuration
Edit `config/models.json`:
```json
{
  "llm": {
    "model": "llama3:8b",
    "temperature": 0.7,
    "max_tokens": 2048
  },
  "sd": {
    "model": "realistic-vision-v5.1",
    "steps": 20,
    "cfg_scale": 7.5
  }
}
```

## 🎯 Usage Examples

### Python API Usage
```python
from backend.llm_client import LLMClient
from backend.sd_client import SDClient

# Initialize clients
llm = LLMClient()
sd = SDClient()

# Chat with AI
response = llm.chat("Hello Jarvis, how are you today?")
print(response)

# Generate image
image = sd.generate_image("a beautiful sunset over mountains")
```

### Security Lab Usage
```python
from backend.security_lab import SecurityLab

lab = SecurityLab()

# Scan local network
results = lab.scan_network("192.168.1.0/24")

# Run vulnerability scan
vulns = lab.vulnerability_scan("192.168.1.100")
```

## 🔒 Security & Privacy

- **100% Offline**: No data leaves your computer
- **No Telemetry**: Zero tracking or analytics
- **Local Storage**: All data stored locally
- **Private Control**: You have complete authority over the AI

## ⚠️ Legal Notice

This software is for **PRIVATE USE ONLY**. The security lab features are intended for:
- Your own networks and systems
- Educational purposes
- Authorized penetration testing
- Security research

**NEVER** use these tools against systems you don't own or have explicit permission to test.

## 🐛 Troubleshooting

### Common Issues

1. **Ollama Connection Error**
   - Ensure Ollama is running: `ollama serve`
   - Check port 11434 is available

2. **Stable Diffusion API Error**
   - Verify AUTOMATIC1111 is running with `--api` flag
   - Check port 7860 is accessible

3. **Voice Recognition Issues**
   - Check microphone permissions
   - Verify audio drivers are working

### Performance Optimization

- **RAM**: Close unnecessary applications
- **GPU**: Use smaller models for faster inference
- **Storage**: Use SSD for model loading speed

## 🤝 Contributing

We welcome contributions! Please read our [Contributing Guidelines](CONTRIBUTING.md) before submitting pull requests.

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Format code
black .
flake8 .
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Ollama Team** for local LLM capabilities
- **AUTOMATIC1111** for Stable Diffusion integration
- **OpenAI** for Whisper speech recognition
- **Coqui AI** for text-to-speech models

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/Geniusprabhat/jarvis-2.0/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Geniusprabhat/jarvis-2.0/discussions)
- **Wiki**: [Project Wiki](https://github.com/Geniusprabhat/jarvis-2.0/wiki)

---

**Built with ❤️ by [Geniusprabhat](https://github.com/Geniusprabhat) for the ultimate AI assistant experience**

⭐ **Star this repository if you find it helpful!**

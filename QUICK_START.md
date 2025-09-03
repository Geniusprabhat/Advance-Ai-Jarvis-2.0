# Jarvis 2.0 Quick Start Guide

## 🚀 Getting Started

### Step 1: Install Ollama (if not already installed)
1. Download Ollama from: https://ollama.ai/download
2. Install and restart your computer
3. Open a new terminal and run: `ollama serve`

### Step 2: Download LLM Models
```bash
# Download Llama 3 8B (recommended)
ollama pull llama3:8b

# Or download Mistral 7B
ollama pull mistral:7b
```

### Step 3: Start Backend Services
```bash
# In the Jarvis 2.0 directory
.\start_backend.bat
```

### Step 4: Start Frontend
```bash
# In a new terminal, go to frontend directory
cd frontend
npm start
```

### Step 5: Access Jarvis
Open your browser and go to: `http://localhost:3000`

## 🔧 Troubleshooting

### If services show as "Offline":
1. **Check if Ollama is running**: Open terminal and run `ollama list`
2. **Check if models are downloaded**: Run `ollama list` to see available models
3. **Restart backend services**: Close all command windows and run `.\start_backend.bat` again

### If frontend doesn't load:
1. **Check if React server is running**: Look for "Local: http://localhost:3000" in the terminal
2. **Check for errors**: Look at the terminal output for any error messages
3. **Restart frontend**: Press Ctrl+C and run `npm start` again

### Common Issues:
- **Port already in use**: Close other applications using ports 8001-8006 or 3000
- **Python not found**: Make sure you're in the virtual environment (`venv\Scripts\activate`)
- **Node.js not found**: Install Node.js from https://nodejs.org/

## 📋 Service Status

When everything is working correctly, you should see:
- ✅ **LLM Server**: Online (green)
- ✅ **SD Server**: Online (green) 
- ✅ **Voice Server**: Online (green)
- ✅ **Files Server**: Online (green)
- ✅ **Research Server**: Online (green)
- ✅ **Security Server**: Online (green)

## 🎯 Next Steps

1. **Test Chat**: Try asking Jarvis a question in the chat interface
2. **Voice Commands**: Click the microphone and say "Jarvis" to activate voice
3. **Image Generation**: Go to the Images tab to generate images
4. **File Management**: Use the Files tab to create and manage documents
5. **Research**: Upload documents in the Research tab for AI analysis

## 🆘 Need Help?

If you encounter any issues:
1. Check the terminal windows for error messages
2. Make sure all prerequisites are installed
3. Restart the services using the batch files
4. Check the README.md for detailed documentation

---

**Enjoy your Jarvis 2.0 AI Assistant!** 🤖✨

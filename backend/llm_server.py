"""
Jarvis LLM Server - Local LLM Integration via Ollama

Provides streaming chat interface with local LLaMA/Mistral models
"""

import asyncio
import json
import logging
from typing import AsyncGenerator, Dict, Any
import websockets
import requests
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from loguru import logger

# Configure logging
logger.add("logs/llm_server.log", rotation="10 MB", level="INFO")

class ChatMessage(BaseModel):
    message: str
    model: str = "llama3:8b"
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = True

class LLMServer:
    def __init__(self, ollama_host: str = "http://localhost:11434"):
        self.ollama_host = ollama_host
        self.app = FastAPI(title="Jarvis LLM Server", version="2.0.0")
        self.setup_routes()
        self.setup_cors()
        
    def setup_cors(self):
        """Setup CORS for frontend integration"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    def setup_routes(self):
        """Setup API routes"""
        
        @self.app.get("/")
        async def root():
            return {"message": "Jarvis LLM Server", "status": "online"}
        
        @self.app.get("/models")
        async def get_models():
            """Get available Ollama models"""
            try:
                response = requests.get(f"{self.ollama_host}/api/tags")
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": "Failed to fetch models"}
            except Exception as e:
                logger.error(f"Error fetching models: {e}")
                return {"error": str(e)}
        
        @self.app.post("/chat")
        async def chat_endpoint(chat_msg: ChatMessage):
            """Non-streaming chat endpoint"""
            try:
                response = await self.chat_with_llm(chat_msg)
                return {"response": response}
            except Exception as e:
                logger.error(f"Chat error: {e}")
                return {"error": str(e)}
        
        @self.app.websocket("/chat/stream")
        async def chat_stream(websocket: WebSocket):
            """Streaming chat endpoint"""
            await websocket.accept()
            try:
                while True:
                    # Receive message from client
                    data = await websocket.receive_text()
                    chat_data = json.loads(data)
                    
                    # Stream response back
                    async for chunk in self.stream_chat(chat_data):
                        await websocket.send_text(json.dumps(chunk))
                        
            except WebSocketDisconnect:
                logger.info("WebSocket disconnected")
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                await websocket.send_text(json.dumps({"error": str(e)}))
    
    async def chat_with_llm(self, chat_msg: ChatMessage) -> str:
        """Chat with LLM using Ollama API"""
        try:
            payload = {
                "model": chat_msg.model,
                "prompt": chat_msg.message,
                "stream": False,
                "options": {
                    "temperature": chat_msg.temperature,
                    "num_predict": chat_msg.max_tokens
                }
            }
            
            response = requests.post(
                f"{self.ollama_host}/api/generate",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "No response generated")
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"LLM chat error: {e}")
            raise
    
    async def stream_chat(self, chat_data: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream chat response from LLM"""
        try:
            payload = {
                "model": chat_data.get("model", "llama3:8b"),
                "prompt": chat_data.get("message", ""),
                "stream": True,
                "options": {
                    "temperature": chat_data.get("temperature", 0.7),
                    "num_predict": chat_data.get("max_tokens", 2048)
                }
            }
            
            # Use websockets for streaming
            uri = f"ws://{self.ollama_host.replace('http://', '')}/api/generate"
            
            async with websockets.connect(uri) as websocket:
                await websocket.send(json.dumps(payload))
                
                while True:
                    try:
                        response = await websocket.recv()
                        data = json.loads(response)
                        
                        # Send chunk to client
                        yield {
                            "type": "chunk",
                            "content": data.get("response", ""),
                            "done": data.get("done", False)
                        }
                        
                        if data.get("done", False):
                            break
                            
                    except websockets.exceptions.ConnectionClosed:
                        break
                        
        except Exception as e:
            logger.error(f"Stream chat error: {e}")
            yield {"type": "error", "content": str(e)}
    
    def run(self, host: str = "0.0.0.0", port: int = 8001):
        """Run the LLM server"""
        logger.info(f"Starting Jarvis LLM Server on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port, log_level="info")

def main():
    """Main entry point"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    server = LLMServer(ollama_host)
    server.run()

if __name__ == "__main__":
    main()

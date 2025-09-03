#!/usr/bin/env python3
"""
Example: Using Jarvis LLM API

This script demonstrates how to interact with the Jarvis LLM server
for text generation and conversation.
"""

import requests
import json
import websockets
import asyncio
from typing import Dict, Any

class JarvisLLMClient:
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url
        
    def chat(self, message: str, model: str = "llama3:8b", temperature: float = 0.7, max_tokens: int = 2048) -> Dict[str, Any]:
        """Send a chat message and get response"""
        try:
            response = requests.post(f"{self.base_url}/chat", json={
                "message": message,
                "model": model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False
            })
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error in chat: {e}")
            return {"error": str(e)}
    
    async def chat_stream(self, message: str, model: str = "llama3:8b", temperature: float = 0.7, max_tokens: int = 2048):
        """Stream chat response"""
        try:
            uri = f"ws://localhost:8001/chat/stream"
            async with websockets.connect(uri) as websocket:
                # Send message
                await websocket.send(json.dumps({
                    "message": message,
                    "model": model,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }))
                
                # Receive streaming response
                full_response = ""
                print("AI Response: ", end="", flush=True)
                
                while True:
                    response = await websocket.recv()
                    data = json.loads(response)
                    
                    if data.get("type") == "chunk":
                        content = data.get("content", "")
                        print(content, end="", flush=True)
                        full_response += content
                        
                        if data.get("done", False):
                            break
                    elif data.get("type") == "error":
                        print(f"\nError: {data.get('content')}")
                        break
                
                print("\n" + "="*50)
                return full_response
                
        except Exception as e:
            print(f"Error in stream chat: {e}")
            return None
    
    def get_models(self) -> Dict[str, Any]:
        """Get available models"""
        try:
            response = requests.get(f"{self.base_url}/models")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting models: {e}")
            return {"error": str(e)}

def main():
    """Main example function"""
    client = JarvisLLMClient()
    
    print("🤖 Jarvis LLM API Example")
    print("=" * 50)
    
    # Check available models
    print("\n📋 Available Models:")
    models = client.get_models()
    if "models" in models:
        for model in models["models"]:
            print(f"  - {model['name']}")
    else:
        print("  No models available or error occurred")
    
    print("\n" + "=" * 50)
    
    # Example 1: Simple chat
    print("\n💬 Example 1: Simple Chat")
    print("-" * 30)
    
    response = client.chat(
        "Hello Jarvis! Can you explain what artificial intelligence is in simple terms?",
        model="llama3:8b",
        temperature=0.7
    )
    
    if "response" in response:
        print(f"AI: {response['response']}")
    else:
        print(f"Error: {response.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 50)
    
    # Example 2: Code generation
    print("\n💻 Example 2: Code Generation")
    print("-" * 30)
    
    response = client.chat(
        "Write a Python function to calculate the factorial of a number",
        model="llama3:8b",
        temperature=0.3  # Lower temperature for more focused code generation
    )
    
    if "response" in response:
        print(f"AI: {response['response']}")
    else:
        print(f"Error: {response.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 50)
    
    # Example 3: Creative writing
    print("\n✍️ Example 3: Creative Writing")
    print("-" * 30)
    
    response = client.chat(
        "Write a short science fiction story about a robot discovering emotions",
        model="llama3:8b",
        temperature=0.9  # Higher temperature for more creativity
    )
    
    if "response" in response:
        print(f"AI: {response['response']}")
    else:
        print(f"Error: {response.get('error', 'Unknown error')}")

async def stream_example():
    """Example of streaming chat"""
    client = JarvisLLMClient()
    
    print("\n🌊 Example 4: Streaming Chat")
    print("-" * 30)
    print("User: Tell me a joke about programming")
    
    await client.chat_stream(
        "Tell me a joke about programming",
        model="llama3:8b",
        temperature=0.8
    )

if __name__ == "__main__":
    # Run synchronous examples
    main()
    
    # Run streaming example
    print("\n" + "=" * 50)
    asyncio.run(stream_example())
    
    print("\n✅ Examples completed!")
    print("\nTo use this script:")
    print("1. Make sure Jarvis LLM server is running on localhost:8001")
    print("2. Install required packages: pip install requests websockets")
    print("3. Run: python scripts/example_llm_usage.py")

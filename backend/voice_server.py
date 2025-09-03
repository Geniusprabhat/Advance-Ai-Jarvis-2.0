"""
Jarvis Voice Server - Offline STT/TTS Integration

Provides speech recognition and text-to-speech using Whisper and Coqui TTS
"""

import asyncio
import base64
import json
import os
import tempfile
from typing import Dict, Any, Optional
import wave
import numpy as np
import whisper
from TTS.api import TTS
import sounddevice as sd
import soundfile as sf
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from loguru import logger

# Configure logging
logger.add("logs/voice_server.log", rotation="10 MB", level="INFO")

class TTSRequest(BaseModel):
    text: str
    voice: str = "default"
    speed: float = 1.0

class VoiceServer:
    def __init__(self):
        self.app = FastAPI(title="Jarvis Voice Server", version="2.0.0")
        self.setup_routes()
        self.setup_cors()
        
        # Initialize models
        self.whisper_model = None
        self.tts_model = None
        self.wake_word = "jarvis"
        
        # Audio settings
        self.sample_rate = 16000
        self.chunk_duration = 0.5  # seconds
        self.chunk_size = int(self.sample_rate * self.chunk_duration)
        
        # Create output directory
        os.makedirs("data/voice_output", exist_ok=True)
        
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
            return {"message": "Jarvis Voice Server", "status": "online"}
        
        @self.app.post("/tts")
        async def text_to_speech(request: TTSRequest):
            """Convert text to speech"""
            try:
                result = await self.generate_speech(request)
                return result
            except Exception as e:
                logger.error(f"TTS error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/stt")
        async def speech_to_text(audio_data: str):
            """Convert speech to text"""
            try:
                result = await self.transcribe_audio(audio_data)
                return result
            except Exception as e:
                logger.error(f"STT error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.websocket("/voice/stream")
        async def voice_stream(websocket: WebSocket):
            """Real-time voice streaming"""
            await websocket.accept()
            try:
                while True:
                    # Receive audio chunk
                    data = await websocket.receive_text()
                    audio_data = json.loads(data)
                    
                    # Process audio
                    if audio_data.get("type") == "audio":
                        result = await self.process_audio_chunk(audio_data["data"])
                        await websocket.send_text(json.dumps(result))
                        
            except WebSocketDisconnect:
                logger.info("Voice WebSocket disconnected")
            except Exception as e:
                logger.error(f"Voice WebSocket error: {e}")
                await websocket.send_text(json.dumps({"error": str(e)}))
        
        @self.app.get("/voices")
        async def get_voices():
            """Get available TTS voices"""
            try:
                voices = await self.get_available_voices()
                return {"voices": voices}
            except Exception as e:
                logger.error(f"Error getting voices: {e}")
                return {"error": str(e)}
    
    async def load_whisper_model(self):
        """Load Whisper model for speech recognition"""
        if self.whisper_model is None:
            try:
                logger.info("Loading Whisper model...")
                # Use base model for faster inference
                self.whisper_model = whisper.load_model("base")
                logger.info("Whisper model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading Whisper model: {e}")
                raise
    
    async def load_tts_model(self):
        """Load TTS model for speech synthesis"""
        if self.tts_model is None:
            try:
                logger.info("Loading TTS model...")
                # Use local TTS model
                self.tts_model = TTS("tts_models/en/ljspeech/tacotron2-DDC")
                logger.info("TTS model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading TTS model: {e}")
                raise
    
    async def generate_speech(self, request: TTSRequest) -> Dict[str, Any]:
        """Generate speech from text"""
        try:
            await self.load_tts_model()
            
            # Generate speech
            audio_data = self.tts_model.tts(
                text=request.text,
                speaker_wav=None,  # Use default voice
                language="en"
            )
            
            # Save audio file
            filename = f"tts_{hash(request.text) % 1000000}.wav"
            filepath = f"data/voice_output/{filename}"
            
            sf.write(filepath, audio_data, self.tts_model.synthesizer.output_sample_rate)
            
            # Convert to base64 for transmission
            with open(filepath, "rb") as f:
                audio_base64 = base64.b64encode(f.read()).decode()
            
            return {
                "success": True,
                "filename": filename,
                "audio_data": audio_base64,
                "duration": len(audio_data) / self.tts_model.synthesizer.output_sample_rate
            }
            
        except Exception as e:
            logger.error(f"Speech generation error: {e}")
            raise
    
    async def transcribe_audio(self, audio_data: str) -> Dict[str, Any]:
        """Transcribe audio to text"""
        try:
            await self.load_whisper_model()
            
            # Decode base64 audio
            audio_bytes = base64.b64decode(audio_data)
            
            # Save temporary audio file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_path = temp_file.name
            
            try:
                # Transcribe with Whisper
                result = self.whisper_model.transcribe(temp_path)
                text = result["text"].strip()
                
                # Check for wake word
                is_wake_word = self.wake_word.lower() in text.lower()
                
                return {
                    "success": True,
                    "text": text,
                    "is_wake_word": is_wake_word,
                    "confidence": result.get("confidence", 0.0)
                }
                
            finally:
                # Clean up temporary file
                os.unlink(temp_path)
                
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise
    
    async def process_audio_chunk(self, audio_data: str) -> Dict[str, Any]:
        """Process real-time audio chunk"""
        try:
            # Transcribe chunk
            result = await self.transcribe_audio(audio_data)
            
            # Check for wake word
            if result["is_wake_word"]:
                return {
                    "type": "wake_word_detected",
                    "text": result["text"]
                }
            
            return {
                "type": "transcription",
                "text": result["text"],
                "confidence": result["confidence"]
            }
            
        except Exception as e:
            logger.error(f"Audio chunk processing error: {e}")
            return {"type": "error", "error": str(e)}
    
    async def get_available_voices(self) -> list:
        """Get available TTS voices"""
        try:
            # For now, return default voice
            # In a full implementation, you'd scan for available voice models
            return [
                {
                    "id": "default",
                    "name": "Default Voice",
                    "language": "en",
                    "gender": "neutral"
                }
            ]
        except Exception as e:
            logger.error(f"Error getting voices: {e}")
            return []
    
    async def start_listening(self):
        """Start continuous listening for wake word"""
        try:
            logger.info("Starting continuous listening...")
            
            def audio_callback(indata, frames, time, status):
                if status:
                    logger.warning(f"Audio callback status: {status}")
                
                # Convert to float32
                audio_data = indata[:, 0].astype(np.float32)
                
                # Check for wake word
                # This is a simplified implementation
                # In practice, you'd use a more sophisticated wake word detection
                
            with sd.InputStream(
                callback=audio_callback,
                channels=1,
                samplerate=self.sample_rate,
                blocksize=self.chunk_size
            ):
                logger.info("Listening for wake word...")
                while True:
                    await asyncio.sleep(0.1)
                    
        except Exception as e:
            logger.error(f"Listening error: {e}")
    
    def run(self, host: str = "0.0.0.0", port: int = 8003):
        """Run the voice server"""
        logger.info(f"Starting Jarvis Voice Server on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port, log_level="info")

def main():
    """Main entry point"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    server = VoiceServer()
    server.run()

if __name__ == "__main__":
    main()

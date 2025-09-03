"""
Jarvis Stable Diffusion Server - AUTOMATIC1111 Integration

Provides image generation, editing, and manipulation capabilities
"""

import base64
import io
import json
import os
from typing import Dict, Any, List, Optional
import requests
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
from PIL import Image
import numpy as np
from loguru import logger

# Configure logging
logger.add("logs/sd_server.log", rotation="10 MB", level="INFO")

class ImageGenerationRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    steps: int = 20
    cfg_scale: float = 7.5
    width: int = 512
    height: int = 512
    seed: int = -1
    model: str = "realistic-vision-v5.1"
    sampler: str = "DPM++ 2M Karras"

class ImageEditRequest(BaseModel):
    image: str  # Base64 encoded image
    mask: str   # Base64 encoded mask
    prompt: str
    negative_prompt: str = ""
    steps: int = 20
    cfg_scale: float = 7.5
    denoising_strength: float = 0.75

class SDServer:
    def __init__(self, sd_host: str = "http://localhost:7860"):
        self.sd_host = sd_host
        self.app = FastAPI(title="Jarvis SD Server", version="2.0.0")
        self.setup_routes()
        self.setup_cors()
        
        # Create output directory
        os.makedirs("data/generated_images", exist_ok=True)
        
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
            return {"message": "Jarvis SD Server", "status": "online"}
        
        @self.app.get("/models")
        async def get_models():
            """Get available SD models"""
            try:
                response = requests.get(f"{self.sd_host}/sdapi/v1/sd-models")
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": "Failed to fetch models"}
            except Exception as e:
                logger.error(f"Error fetching models: {e}")
                return {"error": str(e)}
        
        @self.app.get("/samplers")
        async def get_samplers():
            """Get available samplers"""
            try:
                response = requests.get(f"{self.sd_host}/sdapi/v1/samplers")
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": "Failed to fetch samplers"}
            except Exception as e:
                logger.error(f"Error fetching samplers: {e}")
                return {"error": str(e)}
        
        @self.app.post("/generate")
        async def generate_image(request: ImageGenerationRequest):
            """Generate image using Stable Diffusion"""
            try:
                result = await self.generate_sd_image(request)
                return result
            except Exception as e:
                logger.error(f"Image generation error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/edit")
        async def edit_image(request: ImageEditRequest):
            """Edit image using inpainting"""
            try:
                result = await self.edit_sd_image(request)
                return result
            except Exception as e:
                logger.error(f"Image editing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/upscale")
        async def upscale_image(file: UploadFile = File(...)):
            """Upscale image using SD upscaler"""
            try:
                result = await self.upscale_sd_image(file)
                return result
            except Exception as e:
                logger.error(f"Image upscaling error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/images/{filename}")
        async def get_image(filename: str):
            """Serve generated images"""
            image_path = f"data/generated_images/{filename}"
            if os.path.exists(image_path):
                return FileResponse(image_path)
            else:
                raise HTTPException(status_code=404, detail="Image not found")
    
    async def generate_sd_image(self, request: ImageGenerationRequest) -> Dict[str, Any]:
        """Generate image using AUTOMATIC1111 API"""
        try:
            payload = {
                "prompt": request.prompt,
                "negative_prompt": request.negative_prompt,
                "steps": request.steps,
                "cfg_scale": request.cfg_scale,
                "width": request.width,
                "height": request.height,
                "seed": request.seed,
                "sampler_name": request.sampler,
                "batch_size": 1
            }
            
            # Set model if specified
            if request.model:
                await self.set_model(request.model)
            
            response = requests.post(
                f"{self.sd_host}/sdapi/v1/txt2img",
                json=payload,
                timeout=300
            )
            
            if response.status_code == 200:
                result = response.json()
                images = result.get("images", [])
                
                if images:
                    # Save image
                    image_data = base64.b64decode(images[0])
                    filename = f"generated_{hash(request.prompt) % 1000000}.png"
                    filepath = f"data/generated_images/{filename}"
                    
                    with open(filepath, "wb") as f:
                        f.write(image_data)
                    
                    return {
                        "success": True,
                        "filename": filename,
                        "image_url": f"/images/{filename}",
                        "info": result.get("info", {})
                    }
                else:
                    raise Exception("No image generated")
            else:
                raise Exception(f"SD API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"SD generation error: {e}")
            raise
    
    async def edit_sd_image(self, request: ImageEditRequest) -> Dict[str, Any]:
        """Edit image using inpainting"""
        try:
            # Decode base64 images
            image_data = base64.b64decode(request.image)
            mask_data = base64.b64decode(request.mask)
            
            payload = {
                "init_images": [base64.b64encode(image_data).decode()],
                "mask": base64.b64encode(mask_data).decode(),
                "prompt": request.prompt,
                "negative_prompt": request.negative_prompt,
                "steps": request.steps,
                "cfg_scale": request.cfg_scale,
                "denoising_strength": request.denoising_strength,
                "sampler_name": "DPM++ 2M Karras"
            }
            
            response = requests.post(
                f"{self.sd_host}/sdapi/v1/img2img",
                json=payload,
                timeout=300
            )
            
            if response.status_code == 200:
                result = response.json()
                images = result.get("images", [])
                
                if images:
                    # Save edited image
                    image_data = base64.b64decode(images[0])
                    filename = f"edited_{hash(request.prompt) % 1000000}.png"
                    filepath = f"data/generated_images/{filename}"
                    
                    with open(filepath, "wb") as f:
                        f.write(image_data)
                    
                    return {
                        "success": True,
                        "filename": filename,
                        "image_url": f"/images/{filename}",
                        "info": result.get("info", {})
                    }
                else:
                    raise Exception("No image generated")
            else:
                raise Exception(f"SD API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"SD editing error: {e}")
            raise
    
    async def upscale_sd_image(self, file: UploadFile) -> Dict[str, Any]:
        """Upscale image using SD upscaler"""
        try:
            # Read uploaded image
            image_data = await file.read()
            
            payload = {
                "image": base64.b64encode(image_data).decode(),
                "upscaling_resize": 2.0,
                "upscaler_1": "ESRGAN_4x",
                "upscaler_2": "None",
                "extras_upscaler_2_visibility": 0.0
            }
            
            response = requests.post(
                f"{self.sd_host}/sdapi/v1/extra-single-image",
                json=payload,
                timeout=300
            )
            
            if response.status_code == 200:
                result = response.json()
                image_data = base64.b64decode(result.get("image", ""))
                
                if image_data:
                    filename = f"upscaled_{hash(str(image_data)) % 1000000}.png"
                    filepath = f"data/generated_images/{filename}"
                    
                    with open(filepath, "wb") as f:
                        f.write(image_data)
                    
                    return {
                        "success": True,
                        "filename": filename,
                        "image_url": f"/images/{filename}"
                    }
                else:
                    raise Exception("No upscaled image generated")
            else:
                raise Exception(f"SD API error: {response.status_code}")
                
        except Exception as e:
            logger.error(f"SD upscaling error: {e}")
            raise
    
    async def set_model(self, model_name: str):
        """Set the active SD model"""
        try:
            payload = {"sd_model_checkpoint": model_name}
            response = requests.post(
                f"{self.sd_host}/sdapi/v1/options",
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                logger.warning(f"Failed to set model {model_name}")
                
        except Exception as e:
            logger.error(f"Error setting model: {e}")
    
    def run(self, host: str = "0.0.0.0", port: int = 8002):
        """Run the SD server"""
        logger.info(f"Starting Jarvis SD Server on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port, log_level="info")

def main():
    """Main entry point"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    sd_host = os.getenv("SD_HOST", "http://localhost:7860")
    server = SDServer(sd_host)
    server.run()

if __name__ == "__main__":
    main()

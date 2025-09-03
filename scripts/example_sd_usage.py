#!/usr/bin/env python3
"""
Example: Using Jarvis Stable Diffusion API

This script demonstrates how to interact with the Jarvis SD server
for image generation and manipulation.
"""

import requests
import base64
import json
from typing import Dict, Any
from pathlib import Path

class JarvisSDClient:
    def __init__(self, base_url: str = "http://localhost:8002"):
        self.base_url = base_url
        
    def get_models(self) -> Dict[str, Any]:
        """Get available SD models"""
        try:
            response = requests.get(f"{self.base_url}/models")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting models: {e}")
            return {"error": str(e)}
    
    def get_samplers(self) -> Dict[str, Any]:
        """Get available samplers"""
        try:
            response = requests.get(f"{self.base_url}/samplers")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting samplers: {e}")
            return {"error": str(e)}
    
    def generate_image(self, prompt: str, negative_prompt: str = "", steps: int = 20, 
                      cfg_scale: float = 7.5, width: int = 512, height: int = 512, 
                      seed: int = -1, model: str = "realistic-vision-v5.1", 
                      sampler: str = "DPM++ 2M Karras") -> Dict[str, Any]:
        """Generate image using Stable Diffusion"""
        try:
            response = requests.post(f"{self.base_url}/generate", json={
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "steps": steps,
                "cfg_scale": cfg_scale,
                "width": width,
                "height": height,
                "seed": seed,
                "model": model,
                "sampler": sampler
            })
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error generating image: {e}")
            return {"error": str(e)}
    
    def edit_image(self, image_path: str, mask_path: str, prompt: str, 
                   negative_prompt: str = "", steps: int = 20, cfg_scale: float = 7.5,
                   denoising_strength: float = 0.75) -> Dict[str, Any]:
        """Edit image using inpainting"""
        try:
            # Read and encode images
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode()
            
            with open(mask_path, 'rb') as f:
                mask_data = base64.b64encode(f.read()).decode()
            
            response = requests.post(f"{self.base_url}/edit", json={
                "image": image_data,
                "mask": mask_data,
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "steps": steps,
                "cfg_scale": cfg_scale,
                "denoising_strength": denoising_strength
            })
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error editing image: {e}")
            return {"error": str(e)}
    
    def upscale_image(self, image_path: str) -> Dict[str, Any]:
        """Upscale image"""
        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(f"{self.base_url}/upscale", files=files)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error upscaling image: {e}")
            return {"error": str(e)}

def main():
    """Main example function"""
    client = JarvisSDClient()
    
    print("🎨 Jarvis Stable Diffusion API Example")
    print("=" * 50)
    
    # Check available models
    print("\n📋 Available Models:")
    models = client.get_models()
    if "models" in models:
        for model in models["models"]:
            print(f"  - {model['title']}")
    else:
        print("  No models available or error occurred")
    
    print("\n" + "=" * 50)
    
    # Check available samplers
    print("\n🎲 Available Samplers:")
    samplers = client.get_samplers()
    if "samplers" in samplers:
        for sampler in samplers["samplers"]:
            print(f"  - {sampler['name']}")
    else:
        print("  No samplers available or error occurred")
    
    print("\n" + "=" * 50)
    
    # Example 1: Generate a landscape
    print("\n🏔️ Example 1: Landscape Generation")
    print("-" * 30)
    
    result = client.generate_image(
        prompt="A beautiful mountain landscape at sunset, photorealistic, high quality",
        negative_prompt="blurry, low quality, distorted",
        steps=25,
        cfg_scale=7.5,
        width=512,
        height=512,
        model="realistic-vision-v5.1"
    )
    
    if "success" in result and result["success"]:
        print(f"✅ Image generated successfully!")
        print(f"📁 Saved as: {result['filename']}")
        print(f"🔗 URL: {result['image_url']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 50)
    
    # Example 2: Generate a portrait
    print("\n👤 Example 2: Portrait Generation")
    print("-" * 30)
    
    result = client.generate_image(
        prompt="A professional portrait of a confident business person, studio lighting, high quality",
        negative_prompt="blurry, low quality, distorted, ugly",
        steps=30,
        cfg_scale=8.0,
        width=512,
        height=768,  # Portrait aspect ratio
        model="realistic-vision-v5.1"
    )
    
    if "success" in result and result["success"]:
        print(f"✅ Portrait generated successfully!")
        print(f"📁 Saved as: {result['filename']}")
        print(f"🔗 URL: {result['image_url']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 50)
    
    # Example 3: Generate with different settings
    print("\n🎭 Example 3: Creative Generation")
    print("-" * 30)
    
    result = client.generate_image(
        prompt="A futuristic robot in a cyberpunk city, neon lights, detailed, sci-fi art",
        negative_prompt="blurry, low quality, realistic, photograph",
        steps=40,
        cfg_scale=9.0,
        width=768,
        height=512,
        model="realistic-vision-v5.1"
    )
    
    if "success" in result and result["success"]:
        print(f"✅ Creative image generated successfully!")
        print(f"📁 Saved as: {result['filename']}")
        print(f"🔗 URL: {result['image_url']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")

def batch_generation_example():
    """Example of batch image generation"""
    client = JarvisSDClient()
    
    print("\n🔄 Example 4: Batch Generation")
    print("-" * 30)
    
    prompts = [
        "A serene lake with mountains in the background, peaceful, nature",
        "A modern city skyline at night, urban, architecture",
        "A cozy coffee shop interior, warm lighting, inviting atmosphere"
    ]
    
    for i, prompt in enumerate(prompts, 1):
        print(f"\nGenerating image {i}/3: {prompt[:50]}...")
        
        result = client.generate_image(
            prompt=prompt,
            negative_prompt="blurry, low quality",
            steps=20,
            cfg_scale=7.5
        )
        
        if "success" in result and result["success"]:
            print(f"✅ Image {i} generated: {result['filename']}")
        else:
            print(f"❌ Failed to generate image {i}")

if __name__ == "__main__":
    # Run main examples
    main()
    
    # Run batch example
    print("\n" + "=" * 50)
    batch_generation_example()
    
    print("\n✅ Examples completed!")
    print("\nTo use this script:")
    print("1. Make sure Jarvis SD server is running on localhost:8002")
    print("2. Make sure AUTOMATIC1111 is running with API enabled")
    print("3. Install required packages: pip install requests")
    print("4. Run: python scripts/example_sd_usage.py")
    
    print("\n📝 Tips:")
    print("- Adjust steps (20-50) for quality vs speed")
    print("- Adjust cfg_scale (7-12) for prompt adherence")
    print("- Use negative prompts to avoid unwanted elements")
    print("- Try different models for different styles")

"""
Jarvis File Manager - AI File Creation and Editing

Provides intelligent file creation, editing, and management capabilities
"""

import os
import json
import shutil
from typing import Dict, Any, List, Optional
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
from loguru import logger

# Configure logging
logger.add("logs/file_manager.log", rotation="10 MB", level="INFO")

class FileCreateRequest(BaseModel):
    path: str
    content: str
    file_type: str = "text"

class FileEditRequest(BaseModel):
    path: str
    instructions: str
    content: Optional[str] = None

class FileSearchRequest(BaseModel):
    query: str
    file_types: List[str] = []
    max_results: int = 10

class FileManager:
    def __init__(self, base_path: str = "data/generated_files"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.app = FastAPI(title="Jarvis File Manager", version="2.0.0")
        self.setup_routes()
        self.setup_cors()
        
        # Supported file types and their extensions
        self.file_extensions = {
            "python": ".py",
            "javascript": ".js",
            "typescript": ".ts",
            "html": ".html",
            "css": ".css",
            "json": ".json",
            "markdown": ".md",
            "text": ".txt",
            "yaml": ".yml",
            "xml": ".xml",
            "sql": ".sql",
            "bash": ".sh",
            "batch": ".bat",
            "powershell": ".ps1"
        }
        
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
            return {"message": "Jarvis File Manager", "status": "online"}
        
        @self.app.post("/create")
        async def create_file(request: FileCreateRequest):
            """Create a new file"""
            try:
                result = await self.create_file_handler(request)
                return result
            except Exception as e:
                logger.error(f"File creation error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/edit")
        async def edit_file(request: FileEditRequest):
            """Edit an existing file"""
            try:
                result = await self.edit_file_handler(request)
                return result
            except Exception as e:
                logger.error(f"File editing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/list")
        async def list_files(path: str = ""):
            """List files in directory"""
            try:
                result = await self.list_files_handler(path)
                return result
            except Exception as e:
                logger.error(f"File listing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/read/{file_path:path}")
        async def read_file(file_path: str):
            """Read file content"""
            try:
                result = await self.read_file_handler(file_path)
                return result
            except Exception as e:
                logger.error(f"File reading error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/search")
        async def search_files(request: FileSearchRequest):
            """Search files by content"""
            try:
                result = await self.search_files_handler(request)
                return result
            except Exception as e:
                logger.error(f"File search error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.delete("/delete/{file_path:path}")
        async def delete_file(file_path: str):
            """Delete a file"""
            try:
                result = await self.delete_file_handler(file_path)
                return result
            except Exception as e:
                logger.error(f"File deletion error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/upload")
        async def upload_file(file: UploadFile = File(...)):
            """Upload a file"""
            try:
                result = await self.upload_file_handler(file)
                return result
            except Exception as e:
                logger.error(f"File upload error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/download/{file_path:path}")
        async def download_file(file_path: str):
            """Download a file"""
            try:
                full_path = self.base_path / file_path
                if full_path.exists():
                    return FileResponse(str(full_path))
                else:
                    raise HTTPException(status_code=404, detail="File not found")
            except Exception as e:
                logger.error(f"File download error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
    
    async def create_file_handler(self, request: FileCreateRequest) -> Dict[str, Any]:
        """Handle file creation"""
        try:
            # Determine file extension
            if request.file_type in self.file_extensions:
                extension = self.file_extensions[request.file_type]
            else:
                extension = ".txt"
            
            # Create file path
            file_path = Path(request.path)
            if not file_path.suffix:
                file_path = file_path.with_suffix(extension)
            
            full_path = self.base_path / file_path
            
            # Create parent directories if they don't exist
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file content
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(request.content)
            
            logger.info(f"Created file: {full_path}")
            
            return {
                "success": True,
                "path": str(file_path),
                "full_path": str(full_path),
                "size": full_path.stat().st_size,
                "message": f"File created successfully: {file_path}"
            }
            
        except Exception as e:
            logger.error(f"File creation error: {e}")
            raise
    
    async def edit_file_handler(self, request: FileEditRequest) -> Dict[str, Any]:
        """Handle file editing"""
        try:
            full_path = self.base_path / request.path
            
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {request.path}")
            
            # Read current content
            with open(full_path, 'r', encoding='utf-8') as f:
                current_content = f.read()
            
            # If content is provided directly, use it
            if request.content:
                new_content = request.content
            else:
                # Otherwise, use AI to edit based on instructions
                # This would integrate with the LLM to modify the content
                new_content = await self.ai_edit_content(current_content, request.instructions)
            
            # Write new content
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            logger.info(f"Edited file: {full_path}")
            
            return {
                "success": True,
                "path": request.path,
                "size": full_path.stat().st_size,
                "message": f"File edited successfully: {request.path}"
            }
            
        except Exception as e:
            logger.error(f"File editing error: {e}")
            raise
    
    async def list_files_handler(self, path: str) -> Dict[str, Any]:
        """Handle file listing"""
        try:
            target_path = self.base_path / path
            
            if not target_path.exists():
                raise FileNotFoundError(f"Path not found: {path}")
            
            files = []
            directories = []
            
            for item in target_path.iterdir():
                if item.is_file():
                    files.append({
                        "name": item.name,
                        "path": str(item.relative_to(self.base_path)),
                        "size": item.stat().st_size,
                        "modified": item.stat().st_mtime,
                        "type": "file"
                    })
                elif item.is_dir():
                    directories.append({
                        "name": item.name,
                        "path": str(item.relative_to(self.base_path)),
                        "type": "directory"
                    })
            
            return {
                "success": True,
                "path": path,
                "files": files,
                "directories": directories,
                "total_files": len(files),
                "total_directories": len(directories)
            }
            
        except Exception as e:
            logger.error(f"File listing error: {e}")
            raise
    
    async def read_file_handler(self, file_path: str) -> Dict[str, Any]:
        """Handle file reading"""
        try:
            full_path = self.base_path / file_path
            
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if not full_path.is_file():
                raise ValueError(f"Path is not a file: {file_path}")
            
            # Read file content
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                "success": True,
                "path": file_path,
                "content": content,
                "size": full_path.stat().st_size,
                "modified": full_path.stat().st_mtime
            }
            
        except Exception as e:
            logger.error(f"File reading error: {e}")
            raise
    
    async def search_files_handler(self, request: FileSearchRequest) -> Dict[str, Any]:
        """Handle file search"""
        try:
            results = []
            
            # Search through all files in the base directory
            for file_path in self.base_path.rglob("*"):
                if file_path.is_file():
                    # Check file type filter
                    if request.file_types and file_path.suffix[1:] not in request.file_types:
                        continue
                    
                    try:
                        # Read file content
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Simple text search (could be enhanced with more sophisticated search)
                        if request.query.lower() in content.lower():
                            results.append({
                                "path": str(file_path.relative_to(self.base_path)),
                                "name": file_path.name,
                                "size": file_path.stat().st_size,
                                "matches": content.lower().count(request.query.lower())
                            })
                            
                            if len(results) >= request.max_results:
                                break
                                
                    except Exception as e:
                        logger.warning(f"Error reading file {file_path}: {e}")
                        continue
            
            return {
                "success": True,
                "query": request.query,
                "results": results,
                "total_results": len(results)
            }
            
        except Exception as e:
            logger.error(f"File search error: {e}")
            raise
    
    async def delete_file_handler(self, file_path: str) -> Dict[str, Any]:
        """Handle file deletion"""
        try:
            full_path = self.base_path / file_path
            
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if full_path.is_file():
                full_path.unlink()
                message = f"File deleted: {file_path}"
            elif full_path.is_dir():
                shutil.rmtree(full_path)
                message = f"Directory deleted: {file_path}"
            else:
                raise ValueError(f"Path is neither file nor directory: {file_path}")
            
            logger.info(f"Deleted: {full_path}")
            
            return {
                "success": True,
                "path": file_path,
                "message": message
            }
            
        except Exception as e:
            logger.error(f"File deletion error: {e}")
            raise
    
    async def upload_file_handler(self, file: UploadFile) -> Dict[str, Any]:
        """Handle file upload"""
        try:
            # Create file path
            file_path = self.base_path / file.filename
            
            # Save uploaded file
            with open(file_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            
            logger.info(f"Uploaded file: {file_path}")
            
            return {
                "success": True,
                "filename": file.filename,
                "path": str(file_path.relative_to(self.base_path)),
                "size": file_path.stat().st_size,
                "message": f"File uploaded successfully: {file.filename}"
            }
            
        except Exception as e:
            logger.error(f"File upload error: {e}")
            raise
    
    async def ai_edit_content(self, current_content: str, instructions: str) -> str:
        """Use AI to edit content based on instructions"""
        # This would integrate with the LLM server
        # For now, return the current content
        # In a full implementation, you'd send the content and instructions to the LLM
        logger.info(f"AI edit requested: {instructions}")
        return current_content
    
    def run(self, host: str = "0.0.0.0", port: int = 8004):
        """Run the file manager server"""
        logger.info(f"Starting Jarvis File Manager on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port, log_level="info")

def main():
    """Main entry point"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    base_path = os.getenv("FILE_BASE_PATH", "data/generated_files")
    manager = FileManager(base_path)
    manager.run()

if __name__ == "__main__":
    main()

"""
Jarvis Research Engine - Local RAG System

Provides document analysis, knowledge storage, and intelligent retrieval
"""

import os
import json
import hashlib
from typing import Dict, Any, List, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from loguru import logger
import PyPDF2
from docx import Document
import re

# Configure logging
logger.add("logs/research_engine.log", rotation="10 MB", level="INFO")

class DocumentIngestRequest(BaseModel):
    folder_path: str
    chunk_size: int = 1000
    overlap: int = 200

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    include_metadata: bool = True

class ResearchEngine:
    def __init__(self, db_path: str = "data/research_db"):
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        self.app = FastAPI(title="Jarvis Research Engine", version="2.0.0")
        self.setup_routes()
        self.setup_cors()
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=str(self.db_path),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize embedding model
        self.embedding_model = None
        self.collection = None
        
        # Create or get collection
        self.setup_collection()
        
        # Supported file types
        self.supported_extensions = {
            '.txt', '.md', '.pdf', '.docx', '.doc', 
            '.py', '.js', '.ts', '.html', '.css', '.json',
            '.yml', '.yaml', '.xml', '.sql', '.sh', '.bat'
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
    
    def setup_collection(self):
        """Setup ChromaDB collection"""
        try:
            # Try to get existing collection
            self.collection = self.chroma_client.get_collection("jarvis_documents")
            logger.info("Loaded existing document collection")
        except:
            # Create new collection
            self.collection = self.chroma_client.create_collection(
                name="jarvis_documents",
                metadata={"description": "Jarvis AI Document Knowledge Base"}
            )
            logger.info("Created new document collection")
    
    def setup_routes(self):
        """Setup API routes"""
        
        @self.app.get("/")
        async def root():
            return {"message": "Jarvis Research Engine", "status": "online"}
        
        @self.app.post("/ingest")
        async def ingest_documents(request: DocumentIngestRequest):
            """Ingest documents from a folder"""
            try:
                result = await self.ingest_documents_handler(request)
                return result
            except Exception as e:
                logger.error(f"Document ingestion error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/query")
        async def query_documents(request: QueryRequest):
            """Query documents using RAG"""
            try:
                result = await self.query_documents_handler(request)
                return result
            except Exception as e:
                logger.error(f"Document query error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/documents")
        async def list_documents():
            """List all ingested documents"""
            try:
                result = await self.list_documents_handler()
                return result
            except Exception as e:
                logger.error(f"Document listing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.delete("/documents/{doc_id}")
        async def delete_document(doc_id: str):
            """Delete a document from the knowledge base"""
            try:
                result = await self.delete_document_handler(doc_id)
                return result
            except Exception as e:
                logger.error(f"Document deletion error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/upload")
        async def upload_document(file: UploadFile = File(...)):
            """Upload and ingest a single document"""
            try:
                result = await self.upload_document_handler(file)
                return result
            except Exception as e:
                logger.error(f"Document upload error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/stats")
        async def get_stats():
            """Get knowledge base statistics"""
            try:
                result = await self.get_stats_handler()
                return result
            except Exception as e:
                logger.error(f"Stats error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
    
    async def load_embedding_model(self):
        """Load sentence transformer model"""
        if self.embedding_model is None:
            try:
                logger.info("Loading embedding model...")
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Embedding model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading embedding model: {e}")
                raise
    
    async def ingest_documents_handler(self, request: DocumentIngestRequest) -> Dict[str, Any]:
        """Handle document ingestion"""
        try:
            folder_path = Path(request.folder_path)
            
            if not folder_path.exists():
                raise FileNotFoundError(f"Folder not found: {request.folder_path}")
            
            if not folder_path.is_dir():
                raise ValueError(f"Path is not a directory: {request.folder_path}")
            
            # Load embedding model
            await self.load_embedding_model()
            
            ingested_files = []
            total_chunks = 0
            
            # Process all supported files in the folder
            for file_path in folder_path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                    try:
                        file_chunks = await self.process_document(file_path, request.chunk_size, request.overlap)
                        ingested_files.append({
                            "path": str(file_path),
                            "name": file_path.name,
                            "chunks": len(file_chunks),
                            "size": file_path.stat().st_size
                        })
                        total_chunks += len(file_chunks)
                        
                    except Exception as e:
                        logger.warning(f"Error processing file {file_path}: {e}")
                        continue
            
            return {
                "success": True,
                "ingested_files": ingested_files,
                "total_files": len(ingested_files),
                "total_chunks": total_chunks,
                "message": f"Successfully ingested {len(ingested_files)} files with {total_chunks} chunks"
            }
            
        except Exception as e:
            logger.error(f"Document ingestion error: {e}")
            raise
    
    async def process_document(self, file_path: Path, chunk_size: int, overlap: int) -> List[Dict[str, Any]]:
        """Process a single document into chunks"""
        try:
            # Read document content based on file type
            content = await self.read_document_content(file_path)
            
            # Split into chunks
            chunks = self.create_chunks(content, chunk_size, overlap)
            
            # Generate document ID
            doc_id = hashlib.md5(str(file_path).encode()).hexdigest()
            
            # Prepare chunks for storage
            chunk_data = []
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc_id}_chunk_{i}"
                chunk_data.append({
                    "id": chunk_id,
                    "text": chunk,
                    "metadata": {
                        "file_path": str(file_path),
                        "file_name": file_path.name,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "file_size": file_path.stat().st_size,
                        "file_type": file_path.suffix.lower()
                    }
                })
            
            # Store in ChromaDB
            if chunk_data:
                texts = [chunk["text"] for chunk in chunk_data]
                metadatas = [chunk["metadata"] for chunk in chunk_data]
                ids = [chunk["id"] for chunk in chunk_data]
                
                self.collection.add(
                    documents=texts,
                    metadatas=metadatas,
                    ids=ids
                )
                
                logger.info(f"Stored {len(chunk_data)} chunks from {file_path.name}")
            
            return chunk_data
            
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {e}")
            raise
    
    async def read_document_content(self, file_path: Path) -> str:
        """Read content from different file types"""
        try:
            extension = file_path.suffix.lower()
            
            if extension == '.pdf':
                return await self.read_pdf(file_path)
            elif extension in ['.docx', '.doc']:
                return await self.read_docx(file_path)
            else:
                # Text files
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
                    
        except Exception as e:
            logger.error(f"Error reading document {file_path}: {e}")
            raise
    
    async def read_pdf(self, file_path: Path) -> str:
        """Read PDF content"""
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {e}")
            raise
    
    async def read_docx(self, file_path: Path) -> str:
        """Read DOCX content"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {e}")
            raise
    
    def create_chunks(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this isn't the last chunk, try to break at a sentence boundary
            if end < len(text):
                # Look for sentence endings
                for i in range(end, max(start, end - 100), -1):
                    if text[i] in '.!?':
                        end = i + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    async def query_documents_handler(self, request: QueryRequest) -> Dict[str, Any]:
        """Handle document queries"""
        try:
            # Load embedding model
            await self.load_embedding_model()
            
            # Query ChromaDB
            results = self.collection.query(
                query_texts=[request.query],
                n_results=request.top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results["documents"][0])):
                result = {
                    "text": results["documents"][0][i],
                    "distance": results["distances"][0][i],
                    "relevance_score": 1 - results["distances"][0][i]  # Convert distance to relevance
                }
                
                if request.include_metadata:
                    result["metadata"] = results["metadatas"][0][i]
                
                formatted_results.append(result)
            
            return {
                "success": True,
                "query": request.query,
                "results": formatted_results,
                "total_results": len(formatted_results)
            }
            
        except Exception as e:
            logger.error(f"Document query error: {e}")
            raise
    
    async def list_documents_handler(self) -> Dict[str, Any]:
        """Handle document listing"""
        try:
            # Get all documents from collection
            results = self.collection.get()
            
            # Group by file
            files = {}
            for i, metadata in enumerate(results["metadatas"]):
                file_path = metadata["file_path"]
                if file_path not in files:
                    files[file_path] = {
                        "path": file_path,
                        "name": metadata["file_name"],
                        "type": metadata["file_type"],
                        "size": metadata["file_size"],
                        "chunks": metadata["total_chunks"],
                        "chunk_ids": []
                    }
                files[file_path]["chunk_ids"].append(results["ids"][i])
            
            return {
                "success": True,
                "documents": list(files.values()),
                "total_documents": len(files),
                "total_chunks": len(results["ids"])
            }
            
        except Exception as e:
            logger.error(f"Document listing error: {e}")
            raise
    
    async def delete_document_handler(self, doc_id: str) -> Dict[str, Any]:
        """Handle document deletion"""
        try:
            # Get document metadata to find all chunks
            results = self.collection.get(where={"file_path": {"$contains": doc_id}})
            
            if results["ids"]:
                # Delete all chunks for this document
                self.collection.delete(ids=results["ids"])
                
                return {
                    "success": True,
                    "deleted_chunks": len(results["ids"]),
                    "message": f"Deleted document with {len(results['ids'])} chunks"
                }
            else:
                raise HTTPException(status_code=404, detail="Document not found")
                
        except Exception as e:
            logger.error(f"Document deletion error: {e}")
            raise
    
    async def upload_document_handler(self, file: UploadFile) -> Dict[str, Any]:
        """Handle single document upload"""
        try:
            # Save uploaded file temporarily
            temp_path = Path(f"temp_{file.filename}")
            with open(temp_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            try:
                # Process the document
                chunks = await self.process_document(temp_path, 1000, 200)
                
                return {
                    "success": True,
                    "filename": file.filename,
                    "chunks": len(chunks),
                    "size": len(content),
                    "message": f"Successfully ingested {file.filename} with {len(chunks)} chunks"
                }
                
            finally:
                # Clean up temporary file
                if temp_path.exists():
                    temp_path.unlink()
                    
        except Exception as e:
            logger.error(f"Document upload error: {e}")
            raise
    
    async def get_stats_handler(self) -> Dict[str, Any]:
        """Handle statistics request"""
        try:
            # Get collection stats
            results = self.collection.get()
            
            # Calculate statistics
            total_chunks = len(results["ids"])
            total_files = len(set(metadata["file_path"] for metadata in results["metadatas"]))
            
            # File type distribution
            file_types = {}
            for metadata in results["metadatas"]:
                file_type = metadata["file_type"]
                file_types[file_type] = file_types.get(file_type, 0) + 1
            
            return {
                "success": True,
                "total_chunks": total_chunks,
                "total_files": total_files,
                "file_types": file_types,
                "collection_name": self.collection.name
            }
            
        except Exception as e:
            logger.error(f"Stats error: {e}")
            raise
    
    def run(self, host: str = "0.0.0.0", port: int = 8005):
        """Run the research engine server"""
        logger.info(f"Starting Jarvis Research Engine on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port, log_level="info")

def main():
    """Main entry point"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    db_path = os.getenv("RESEARCH_DB_PATH", "data/research_db")
    engine = ResearchEngine(db_path)
    engine.run()

if __name__ == "__main__":
    main()

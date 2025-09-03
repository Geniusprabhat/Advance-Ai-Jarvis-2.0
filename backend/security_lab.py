"""
Jarvis Security Lab - Pentesting Tools Integration

PRIVATE USE ONLY - For authorized security testing and research
"""

import os
import json
import subprocess
import asyncio
from typing import Dict, Any, List, Optional
from pathlib import Path
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from loguru import logger
import nmap
import paramiko
import threading
import queue

# Configure logging
logger.add("logs/security_lab.log", rotation="10 MB", level="INFO")

class NetworkScanRequest(BaseModel):
    target: str
    scan_type: str = "basic"  # basic, full, stealth
    ports: str = "1-1000"

class VulnerabilityScanRequest(BaseModel):
    target: str
    scan_type: str = "default"
    options: Dict[str, Any] = {}

class CommandRequest(BaseModel):
    command: str
    tool: str = "custom"
    arguments: List[str] = []

class SecurityLab:
    def __init__(self, output_path: str = "data/security_output"):
        self.output_path = Path(output_path)
        self.output_path.mkdir(parents=True, exist_ok=True)
        
        self.app = FastAPI(title="Jarvis Security Lab", version="2.0.0")
        self.setup_routes()
        self.setup_cors()
        
        # Initialize tools
        self.nmap_scanner = nmap.PortScanner()
        self.active_scans = {}
        self.scan_queue = queue.Queue()
        
        # Security restrictions
        self.allowed_networks = [
            "127.0.0.1",
            "192.168.0.0/16",
            "10.0.0.0/8",
            "172.16.0.0/12"
        ]
        
        # Tool paths (update these based on your installation)
        self.tool_paths = {
            "nmap": "nmap",
            "sqlmap": "sqlmap",
            "metasploit": "msfconsole"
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
            return {"message": "Jarvis Security Lab", "status": "online"}
        
        @self.app.post("/scan/network")
        async def scan_network(request: NetworkScanRequest, background_tasks: BackgroundTasks):
            """Scan network for hosts and services"""
            try:
                # Validate target
                if not self.is_target_allowed(request.target):
                    raise HTTPException(status_code=403, detail="Target not allowed for security scanning")
                
                # Start scan in background
                scan_id = self.generate_scan_id()
                background_tasks.add_task(self.run_network_scan, scan_id, request)
                
                return {
                    "success": True,
                    "scan_id": scan_id,
                    "message": f"Network scan started for {request.target}"
                }
            except Exception as e:
                logger.error(f"Network scan error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/scan/vulnerability")
        async def scan_vulnerability(request: VulnerabilityScanRequest, background_tasks: BackgroundTasks):
            """Run vulnerability scan"""
            try:
                # Validate target
                if not self.is_target_allowed(request.target):
                    raise HTTPException(status_code=403, detail="Target not allowed for security scanning")
                
                # Start scan in background
                scan_id = self.generate_scan_id()
                background_tasks.add_task(self.run_vulnerability_scan, scan_id, request)
                
                return {
                    "success": True,
                    "scan_id": scan_id,
                    "message": f"Vulnerability scan started for {request.target}"
                }
            except Exception as e:
                logger.error(f"Vulnerability scan error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/execute")
        async def execute_command(request: CommandRequest, background_tasks: BackgroundTasks):
            """Execute security tool command"""
            try:
                # Validate command
                if not self.is_command_safe(request.command, request.tool):
                    raise HTTPException(status_code=403, detail="Command not allowed")
                
                # Execute in background
                task_id = self.generate_scan_id()
                background_tasks.add_task(self.execute_security_command, task_id, request)
                
                return {
                    "success": True,
                    "task_id": task_id,
                    "message": f"Command execution started: {request.command}"
                }
            except Exception as e:
                logger.error(f"Command execution error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/status/{scan_id}")
        async def get_scan_status(scan_id: str):
            """Get scan status and results"""
            try:
                status = self.get_scan_status_handler(scan_id)
                return status
            except Exception as e:
                logger.error(f"Status check error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/tools")
        async def get_available_tools():
            """Get available security tools"""
            try:
                tools = await self.get_available_tools_handler()
                return tools
            except Exception as e:
                logger.error(f"Tools listing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/results")
        async def get_scan_results():
            """Get all scan results"""
            try:
                results = await self.get_scan_results_handler()
                return results
            except Exception as e:
                logger.error(f"Results listing error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
    
    def is_target_allowed(self, target: str) -> bool:
        """Check if target is allowed for scanning"""
        try:
            # Simple validation - in production, implement more sophisticated checks
            for allowed_network in self.allowed_networks:
                if target.startswith(allowed_network.split('/')[0]):
                    return True
            return False
        except Exception as e:
            logger.error(f"Target validation error: {e}")
            return False
    
    def is_command_safe(self, command: str, tool: str) -> bool:
        """Check if command is safe to execute"""
        try:
            # Block dangerous commands
            dangerous_patterns = [
                "rm -rf",
                "format",
                "dd if=",
                "mkfs",
                "fdisk",
                "shutdown",
                "reboot"
            ]
            
            command_lower = command.lower()
            for pattern in dangerous_patterns:
                if pattern in command_lower:
                    return False
            
            # Only allow specific tools
            allowed_tools = ["nmap", "sqlmap", "custom"]
            if tool not in allowed_tools:
                return False
            
            return True
        except Exception as e:
            logger.error(f"Command validation error: {e}")
            return False
    
    def generate_scan_id(self) -> str:
        """Generate unique scan ID"""
        import uuid
        return str(uuid.uuid4())
    
    async def run_network_scan(self, scan_id: str, request: NetworkScanRequest):
        """Run network scan using Nmap"""
        try:
            logger.info(f"Starting network scan {scan_id} for {request.target}")
            
            # Initialize scan status
            self.active_scans[scan_id] = {
                "status": "running",
                "progress": 0,
                "results": None,
                "error": None
            }
            
            # Configure scan parameters
            scan_args = []
            if request.scan_type == "basic":
                scan_args = ["-sS", "-sV", "-O", "-p", request.ports]
            elif request.scan_type == "full":
                scan_args = ["-sS", "-sV", "-sC", "-A", "-O", "-p", request.ports]
            elif request.scan_type == "stealth":
                scan_args = ["-sS", "-sV", "-T2", "-p", request.ports]
            
            # Run scan
            scan_result = self.nmap_scanner.scan(
                hosts=request.target,
                arguments=" ".join(scan_args)
            )
            
            # Process results
            results = {
                "scan_info": scan_result.get("scan", {}),
                "hosts": [],
                "summary": {}
            }
            
            for host in scan_result.get("scan", {}):
                host_info = scan_result["scan"][host]
                results["hosts"].append({
                    "ip": host,
                    "hostname": host_info.get("hostnames", []),
                    "ports": host_info.get("tcp", {}),
                    "os": host_info.get("osmatch", []),
                    "status": host_info.get("status", {}).get("state", "unknown")
                })
            
            # Save results
            output_file = self.output_path / f"network_scan_{scan_id}.json"
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            # Update status
            self.active_scans[scan_id] = {
                "status": "completed",
                "progress": 100,
                "results": results,
                "output_file": str(output_file)
            }
            
            logger.info(f"Network scan {scan_id} completed")
            
        except Exception as e:
            logger.error(f"Network scan {scan_id} error: {e}")
            self.active_scans[scan_id] = {
                "status": "failed",
                "progress": 0,
                "results": None,
                "error": str(e)
            }
    
    async def run_vulnerability_scan(self, scan_id: str, request: VulnerabilityScanRequest):
        """Run vulnerability scan"""
        try:
            logger.info(f"Starting vulnerability scan {scan_id} for {request.target}")
            
            # Initialize scan status
            self.active_scans[scan_id] = {
                "status": "running",
                "progress": 0,
                "results": None,
                "error": None
            }
            
            # Run basic vulnerability scan using Nmap scripts
            scan_args = [
                "-sS", "-sV", "-sC", "--script=vuln",
                "-p", "1-1000"
            ]
            
            scan_result = self.nmap_scanner.scan(
                hosts=request.target,
                arguments=" ".join(scan_args)
            )
            
            # Process vulnerability results
            vuln_results = {
                "target": request.target,
                "vulnerabilities": [],
                "services": [],
                "recommendations": []
            }
            
            for host in scan_result.get("scan", {}):
                host_info = scan_result["scan"][host]
                for port, port_info in host_info.get("tcp", {}).items():
                    if "script" in port_info:
                        for script_name, script_output in port_info["script"].items():
                            if "vuln" in script_name.lower():
                                vuln_results["vulnerabilities"].append({
                                    "port": port,
                                    "service": port_info.get("name", "unknown"),
                                    "script": script_name,
                                    "output": script_output
                                })
            
            # Save results
            output_file = self.output_path / f"vuln_scan_{scan_id}.json"
            with open(output_file, 'w') as f:
                json.dump(vuln_results, f, indent=2)
            
            # Update status
            self.active_scans[scan_id] = {
                "status": "completed",
                "progress": 100,
                "results": vuln_results,
                "output_file": str(output_file)
            }
            
            logger.info(f"Vulnerability scan {scan_id} completed")
            
        except Exception as e:
            logger.error(f"Vulnerability scan {scan_id} error: {e}")
            self.active_scans[scan_id] = {
                "status": "failed",
                "progress": 0,
                "results": None,
                "error": str(e)
            }
    
    async def execute_security_command(self, task_id: str, request: CommandRequest):
        """Execute security tool command"""
        try:
            logger.info(f"Executing command {task_id}: {request.command}")
            
            # Initialize task status
            self.active_scans[task_id] = {
                "status": "running",
                "progress": 0,
                "results": None,
                "error": None
            }
            
            # Execute command
            if request.tool == "nmap":
                result = await self.execute_nmap_command(request.command, request.arguments)
            elif request.tool == "sqlmap":
                result = await self.execute_sqlmap_command(request.command, request.arguments)
            else:
                result = await self.execute_custom_command(request.command)
            
            # Save results
            output_file = self.output_path / f"command_{task_id}.json"
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2)
            
            # Update status
            self.active_scans[task_id] = {
                "status": "completed",
                "progress": 100,
                "results": result,
                "output_file": str(output_file)
            }
            
            logger.info(f"Command execution {task_id} completed")
            
        except Exception as e:
            logger.error(f"Command execution {task_id} error: {e}")
            self.active_scans[task_id] = {
                "status": "failed",
                "progress": 0,
                "results": None,
                "error": str(e)
            }
    
    async def execute_nmap_command(self, command: str, arguments: List[str]) -> Dict[str, Any]:
        """Execute Nmap command"""
        try:
            # Build full command
            full_command = [self.tool_paths["nmap"]] + arguments
            
            # Execute
            process = await asyncio.create_subprocess_exec(
                *full_command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            return {
                "command": " ".join(full_command),
                "return_code": process.returncode,
                "stdout": stdout.decode(),
                "stderr": stderr.decode()
            }
            
        except Exception as e:
            logger.error(f"Nmap command error: {e}")
            raise
    
    async def execute_sqlmap_command(self, command: str, arguments: List[str]) -> Dict[str, Any]:
        """Execute SQLMap command"""
        try:
            # Build full command
            full_command = [self.tool_paths["sqlmap"]] + arguments
            
            # Execute
            process = await asyncio.create_subprocess_exec(
                *full_command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            return {
                "command": " ".join(full_command),
                "return_code": process.returncode,
                "stdout": stdout.decode(),
                "stderr": stderr.decode()
            }
            
        except Exception as e:
            logger.error(f"SQLMap command error: {e}")
            raise
    
    async def execute_custom_command(self, command: str) -> Dict[str, Any]:
        """Execute custom command"""
        try:
            # Execute command
            process = await asyncio.create_subprocess_exec(
                *command.split(),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            return {
                "command": command,
                "return_code": process.returncode,
                "stdout": stdout.decode(),
                "stderr": stderr.decode()
            }
            
        except Exception as e:
            logger.error(f"Custom command error: {e}")
            raise
    
    def get_scan_status_handler(self, scan_id: str) -> Dict[str, Any]:
        """Get scan status"""
        try:
            if scan_id in self.active_scans:
                return {
                    "success": True,
                    "scan_id": scan_id,
                    **self.active_scans[scan_id]
                }
            else:
                raise HTTPException(status_code=404, detail="Scan not found")
                
        except Exception as e:
            logger.error(f"Status check error: {e}")
            raise
    
    async def get_available_tools_handler(self) -> Dict[str, Any]:
        """Get available security tools"""
        try:
            tools = {
                "nmap": {
                    "name": "Nmap",
                    "description": "Network discovery and security auditing",
                    "available": self.check_tool_availability("nmap"),
                    "commands": [
                        "nmap -sS -sV -p 1-1000 <target>",
                        "nmap -sS -sV -sC -A <target>",
                        "nmap --script=vuln <target>"
                    ]
                },
                "sqlmap": {
                    "name": "SQLMap",
                    "description": "SQL injection and database takeover tool",
                    "available": self.check_tool_availability("sqlmap"),
                    "commands": [
                        "sqlmap -u <url>",
                        "sqlmap -u <url> --dbs",
                        "sqlmap -u <url> --tables"
                    ]
                }
            }
            
            return {
                "success": True,
                "tools": tools
            }
            
        except Exception as e:
            logger.error(f"Tools listing error: {e}")
            raise
    
    def check_tool_availability(self, tool: str) -> bool:
        """Check if security tool is available"""
        try:
            if tool in self.tool_paths:
                result = subprocess.run(
                    [self.tool_paths[tool], "--version"],
                    capture_output=True,
                    timeout=5
                )
                return result.returncode == 0
            return False
        except Exception as e:
            logger.error(f"Tool availability check error for {tool}: {e}")
            return False
    
    async def get_scan_results_handler(self) -> Dict[str, Any]:
        """Get all scan results"""
        try:
            results = []
            
            # Get results from active scans
            for scan_id, scan_data in self.active_scans.items():
                if scan_data["status"] == "completed":
                    results.append({
                        "id": scan_id,
                        "status": scan_data["status"],
                        "results": scan_data["results"],
                        "output_file": scan_data.get("output_file")
                    })
            
            # Get results from files
            for result_file in self.output_path.glob("*.json"):
                try:
                    with open(result_file, 'r') as f:
                        file_data = json.load(f)
                    
                    results.append({
                        "id": result_file.stem,
                        "file": str(result_file),
                        "data": file_data
                    })
                except Exception as e:
                    logger.warning(f"Error reading result file {result_file}: {e}")
                    continue
            
            return {
                "success": True,
                "results": results,
                "total_results": len(results)
            }
            
        except Exception as e:
            logger.error(f"Results listing error: {e}")
            raise
    
    def run(self, host: str = "0.0.0.0", port: int = 8006):
        """Run the security lab server"""
        logger.info(f"Starting Jarvis Security Lab on {host}:{port}")
        uvicorn.run(self.app, host=host, port=port, log_level="info")

def main():
    """Main entry point"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    output_path = os.getenv("SECURITY_OUTPUT_PATH", "data/security_output")
    lab = SecurityLab(output_path)
    lab.run()

if __name__ == "__main__":
    main()

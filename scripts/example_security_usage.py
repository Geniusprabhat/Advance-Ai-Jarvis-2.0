#!/usr/bin/env python3
"""
Example: Using Jarvis Security Lab API

This script demonstrates how to interact with the Jarvis Security Lab
for network scanning and pentesting tools.

⚠️  WARNING: This is for PRIVATE USE ONLY on your own networks.
    Never use these tools against systems you don't own or have
    explicit permission to test.
"""

import requests
import json
import time
from typing import Dict, Any

class JarvisSecurityClient:
    def __init__(self, base_url: str = "http://localhost:8006"):
        self.base_url = base_url
        
    def get_tools(self) -> Dict[str, Any]:
        """Get available security tools"""
        try:
            response = requests.get(f"{self.base_url}/tools")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting tools: {e}")
            return {"error": str(e)}
    
    def scan_network(self, target: str, scan_type: str = "basic", ports: str = "1-1000") -> Dict[str, Any]:
        """Start a network scan"""
        try:
            response = requests.post(f"{self.base_url}/scan/network", json={
                "target": target,
                "scan_type": scan_type,
                "ports": ports
            })
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error starting network scan: {e}")
            return {"error": str(e)}
    
    def scan_vulnerability(self, target: str, scan_type: str = "default", options: Dict = None) -> Dict[str, Any]:
        """Start a vulnerability scan"""
        try:
            response = requests.post(f"{self.base_url}/scan/vulnerability", json={
                "target": target,
                "scan_type": scan_type,
                "options": options or {}
            })
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error starting vulnerability scan: {e}")
            return {"error": str(e)}
    
    def execute_command(self, command: str, tool: str = "custom", arguments: list = None) -> Dict[str, Any]:
        """Execute a security tool command"""
        try:
            response = requests.post(f"{self.base_url}/execute", json={
                "command": command,
                "tool": tool,
                "arguments": arguments or []
            })
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error executing command: {e}")
            return {"error": str(e)}
    
    def get_scan_status(self, scan_id: str) -> Dict[str, Any]:
        """Get scan status and results"""
        try:
            response = requests.get(f"{self.base_url}/status/{scan_id}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting scan status: {e}")
            return {"error": str(e)}
    
    def get_scan_results(self) -> Dict[str, Any]:
        """Get all scan results"""
        try:
            response = requests.get(f"{self.base_url}/results")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting scan results: {e}")
            return {"error": str(e)}

def wait_for_scan_completion(client: JarvisSecurityClient, scan_id: str, timeout: int = 300):
    """Wait for scan to complete"""
    print(f"⏳ Waiting for scan {scan_id} to complete...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        status = client.get_scan_status(scan_id)
        
        if "status" in status:
            if status["status"] == "completed":
                print("✅ Scan completed!")
                return status
            elif status["status"] == "failed":
                print("❌ Scan failed!")
                return status
            elif status["status"] == "running":
                progress = status.get("progress", 0)
                print(f"🔄 Scan in progress: {progress}%")
        
        time.sleep(5)
    
    print("⏰ Scan timeout reached")
    return None

def main():
    """Main example function"""
    client = JarvisSecurityClient()
    
    print("🔒 Jarvis Security Lab API Example")
    print("=" * 50)
    print("⚠️  WARNING: For PRIVATE USE ONLY on your own networks!")
    print("=" * 50)
    
    # Check available tools
    print("\n🛠️ Available Tools:")
    tools = client.get_tools()
    if "tools" in tools:
        for tool_name, tool_info in tools["tools"].items():
            status = "✅ Available" if tool_info.get("available") else "❌ Not Available"
            print(f"  - {tool_info['name']}: {status}")
            print(f"    Description: {tool_info['description']}")
            if tool_info.get("commands"):
                print(f"    Example commands:")
                for cmd in tool_info["commands"][:2]:  # Show first 2 commands
                    print(f"      {cmd}")
            print()
    else:
        print("  No tools available or error occurred")
    
    print("\n" + "=" * 50)
    
    # Example 1: Network scan (localhost only for safety)
    print("\n🌐 Example 1: Network Scan (Localhost)")
    print("-" * 30)
    print("Target: 127.0.0.1 (localhost only for safety)")
    
    result = client.scan_network(
        target="127.0.0.1",
        scan_type="basic",
        ports="1-1000"
    )
    
    if "success" in result and result["success"]:
        scan_id = result["scan_id"]
        print(f"✅ Network scan started: {scan_id}")
        
        # Wait for completion
        scan_result = wait_for_scan_completion(client, scan_id, timeout=60)
        
        if scan_result and "results" in scan_result:
            results = scan_result["results"]
            print(f"\n📊 Scan Results:")
            print(f"  - Hosts found: {len(results.get('hosts', []))}")
            
            for host in results.get("hosts", []):
                print(f"  - Host: {host.get('ip')} ({host.get('status', 'unknown')})")
                if "ports" in host:
                    open_ports = [port for port, info in host["ports"].items() if info.get("state") == "open"]
                    print(f"    Open ports: {', '.join(open_ports) if open_ports else 'None'}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 50)
    
    # Example 2: Vulnerability scan (localhost only)
    print("\n🔍 Example 2: Vulnerability Scan (Localhost)")
    print("-" * 30)
    print("Target: 127.0.0.1 (localhost only for safety)")
    
    result = client.scan_vulnerability(
        target="127.0.0.1",
        scan_type="default"
    )
    
    if "success" in result and result["success"]:
        scan_id = result["scan_id"]
        print(f"✅ Vulnerability scan started: {scan_id}")
        
        # Wait for completion
        scan_result = wait_for_scan_completion(client, scan_id, timeout=120)
        
        if scan_result and "results" in scan_result:
            results = scan_result["results"]
            print(f"\n📊 Vulnerability Results:")
            print(f"  - Vulnerabilities found: {len(results.get('vulnerabilities', []))}")
            
            for vuln in results.get("vulnerabilities", []):
                print(f"  - Port {vuln.get('port')}: {vuln.get('service')}")
                print(f"    Script: {vuln.get('script')}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 50)
    
    # Example 3: Execute custom command (safe commands only)
    print("\n⚡ Example 3: Custom Command Execution")
    print("-" * 30)
    print("Command: whoami (safe system command)")
    
    result = client.execute_command(
        command="whoami",
        tool="custom"
    )
    
    if "success" in result and result["success"]:
        task_id = result["task_id"]
        print(f"✅ Command execution started: {task_id}")
        
        # Wait for completion
        time.sleep(2)
        status = client.get_scan_status(task_id)
        
        if status and "results" in status:
            results = status["results"]
            print(f"\n📊 Command Results:")
            print(f"  Return code: {results.get('return_code')}")
            print(f"  Output: {results.get('stdout', 'No output')}")
            if results.get("stderr"):
                print(f"  Errors: {results['stderr']}")
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")

def get_historical_results():
    """Get historical scan results"""
    client = JarvisSecurityClient()
    
    print("\n📚 Example 4: Historical Results")
    print("-" * 30)
    
    results = client.get_scan_results()
    
    if "success" in results and results["success"]:
        print(f"📊 Found {results.get('total_results', 0)} historical results")
        
        for result in results.get("results", [])[:5]:  # Show first 5 results
            print(f"\n  - ID: {result.get('id')}")
            print(f"    Status: {result.get('status')}")
            if "file" in result:
                print(f"    File: {result['file']}")
    else:
        print(f"❌ Error: {results.get('error', 'Unknown error')}")

if __name__ == "__main__":
    # Run main examples
    main()
    
    # Get historical results
    print("\n" + "=" * 50)
    get_historical_results()
    
    print("\n✅ Examples completed!")
    print("\n⚠️  IMPORTANT REMINDERS:")
    print("1. This is for PRIVATE USE ONLY")
    print("2. Only scan networks you own or have permission to test")
    print("3. Never use against production systems without authorization")
    print("4. Be responsible and ethical with security testing")
    
    print("\nTo use this script:")
    print("1. Make sure Jarvis Security Lab is running on localhost:8006")
    print("2. Install required packages: pip install requests")
    print("3. Run: python scripts/example_security_usage.py")
    
    print("\n🔧 Available scan types:")
    print("- basic: Quick port scan")
    print("- full: Comprehensive scan with service detection")
    print("- stealth: Slow, stealthy scan")

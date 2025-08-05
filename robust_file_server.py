# robust_file_server.py - Fixed version that handles multiple calls
"""
ELI5: Same file server but more robust for multiple async calls
"""

import os
import json
import asyncio
from pathlib import Path
from datetime import datetime
import mimetypes
import traceback

class RobustFileServer:
    def __init__(self, root_path: str = "./data"):
        """
        ELI5: Create our file librarian with better error handling
        """
        self.root_path = Path(root_path).resolve()
        self.name = "athena-file-server"
        
        # Create the data directory if it doesn't exist
        self.root_path.mkdir(exist_ok=True)
        print(f"📁 Robust file server watching: {self.root_path}")
        
        # Define what tools (commands) we support
        self.tools = {
            "list_files": self.list_files,
            "read_file": self.read_file, 
            "file_info": self.file_info
        }
        
        # Add some debug info
        self._call_count = 0
    
    def _is_safe_path(self, path: str) -> bool:
        """
        ELI5: Security guard function with better error handling
        """
        try:
            if not path or path == "":
                return False
            requested_path = (self.root_path / path).resolve()
            return requested_path.is_relative_to(self.root_path)
        except Exception as e:
            print(f"🔒 Path safety check failed for '{path}': {e}")
            return False
    
    async def list_files(self, directory: str = ".", pattern: str = "*"):
        """
        List files with enhanced error handling and debugging
        """
        self._call_count += 1
        print(f"📋 [Call #{self._call_count}] Listing files in '{directory}' with pattern '{pattern}'")
        
        try:
            # Validate inputs
            if not directory:
                directory = "."
            if not pattern:
                pattern = "*"
            
            # Security check
            if not self._is_safe_path(directory):
                return {
                    "error": f"Access denied - path '{directory}' outside allowed directory",
                    "allowed_root": str(self.root_path)
                }
            
            # Build search path
            search_path = self.root_path / directory
            print(f"🔍 Searching in: {search_path}")
            
            if not search_path.exists():
                return {
                    "files": [], 
                    "message": f"Directory {directory} not found",
                    "search_path": str(search_path)
                }
            
            if not search_path.is_dir():
                return {
                    "error": f"Path {directory} is not a directory",
                    "search_path": str(search_path)
                }
            
            # Find files matching the pattern
            files = []
            try:
                for file_path in search_path.glob(pattern):
                    if file_path.is_file():
                        try:
                            # Get file info safely
                            stat = file_path.stat()
                            file_info = {
                                "name": file_path.name,
                                "path": str(file_path.relative_to(self.root_path)),
                                "size": stat.st_size,
                                "type": mimetypes.guess_type(file_path)[0] or "unknown",
                                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                            }
                            files.append(file_info)
                        except Exception as file_error:
                            print(f"⚠️ Error processing file {file_path}: {file_error}")
                            # Continue with other files
                            continue
                
                result = {
                    "files": files, 
                    "count": len(files),
                    "directory": directory,
                    "pattern": pattern,
                    "search_path": str(search_path)
                }
                print(f"✅ Found {len(files)} files")
                return result
                
            except Exception as glob_error:
                return {
                    "error": f"Failed to search files: {str(glob_error)}",
                    "search_path": str(search_path),
                    "pattern": pattern
                }
        
        except Exception as e:
            error_msg = f"Unexpected error in list_files: {str(e)}"
            print(f"❌ {error_msg}")
            print(f"📍 Traceback: {traceback.format_exc()}")
            return {
                "error": error_msg,
                "traceback": traceback.format_exc()
            }
    
    async def read_file(self, path: str, max_size: int = 1000000):
        """
        Read file with enhanced error handling
        """
        self._call_count += 1
        print(f"📖 [Call #{self._call_count}] Reading file '{path}'")
        
        try:
            if not path:
                return {"error": "No file path provided"}
            
            # Handle max_size parameter properly
            if max_size is None:
                max_size = 1000000  # Default 1MB limit
            
            if not self._is_safe_path(path):
                return {
                    "error": f"Access denied - path '{path}' outside allowed directory",
                    "allowed_root": str(self.root_path)
                }
            
            file_path = self.root_path / path
            print(f"📂 Full path: {file_path}")
            
            if not file_path.exists():
                return {
                    "error": f"File {path} not found",
                    "full_path": str(file_path)
                }
            
            if not file_path.is_file():
                return {
                    "error": f"{path} is not a file",
                    "full_path": str(file_path)
                }
            
            # Check file size
            file_size = file_path.stat().st_size
            if file_size > max_size:
                return {
                    "error": f"File too large ({file_size} bytes, max {max_size} bytes)",
                    "file_size": file_size,
                    "max_size": max_size
                }
            
            # Try to read as text
            try:
                content = file_path.read_text(encoding='utf-8')
                result = {
                    "content": content,
                    "path": path,
                    "size": len(content),
                    "encoding": "utf-8",
                    "full_path": str(file_path)
                }
                print(f"✅ Successfully read {len(content)} characters")
                return result
                
            except UnicodeDecodeError:
                # If it's not text, return basic info
                return {
                    "error": "File is not readable as text (binary file)",
                    "path": path,
                    "size": file_size,
                    "type": mimetypes.guess_type(file_path)[0] or "binary"
                }
        
        except Exception as e:
            error_msg = f"Unexpected error reading file: {str(e)}"
            print(f"❌ {error_msg}")
            print(f"📍 Traceback: {traceback.format_exc()}")
            return {
                "error": error_msg,
                "traceback": traceback.format_exc()
            }
    
    async def file_info(self, path: str):
        """
        Get file info with enhanced error handling
        """
        self._call_count += 1
        print(f"ℹ️ [Call #{self._call_count}] Getting info for '{path}'")
        
        try:
            if not path:
                return {"error": "No file path provided"}
            
            if not self._is_safe_path(path):
                return {
                    "error": f"Access denied - path '{path}' outside allowed directory",
                    "allowed_root": str(self.root_path)
                }
            
            file_path = self.root_path / path
            if not file_path.exists():
                return {
                    "error": f"File {path} not found",
                    "full_path": str(file_path)
                }
            
            stat = file_path.stat()
            result = {
                "name": file_path.name,
                "path": path,
                "size": stat.st_size,
                "type": mimetypes.guess_type(file_path)[0] or "unknown",
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "is_file": file_path.is_file(),
                "is_directory": file_path.is_dir(),
                "extension": file_path.suffix,
                "full_path": str(file_path)
            }
            print(f"✅ Got info for {file_path.name}")
            return result
        
        except Exception as e:
            error_msg = f"Unexpected error getting file info: {str(e)}"
            print(f"❌ {error_msg}")
            print(f"📍 Traceback: {traceback.format_exc()}")
            return {
                "error": error_msg,
                "traceback": traceback.format_exc()
            }
    
    async def call_tool(self, tool_name: str, **kwargs):
        """
        Enhanced tool calling with better error handling and debugging
        """
        print(f"🔧 Tool call: {tool_name} with args: {kwargs}")
        
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}. Available: {list(self.tools.keys())}"
            }
        
        try:
            result = await self.tools[tool_name](**kwargs)
            
            # Wrap result
            if "error" in result:
                return {
                    "success": False,
                    "tool": tool_name,
                    "result": result,
                    "call_count": self._call_count
                }
            else:
                return {
                    "success": True,
                    "tool": tool_name,
                    "result": result,
                    "call_count": self._call_count
                }
                
        except Exception as e:
            error_msg = f"Tool execution failed: {str(e)}"
            print(f"❌ {error_msg}")
            print(f"📍 Traceback: {traceback.format_exc()}")
            return {
                "success": False,
                "tool": tool_name,
                "error": error_msg,
                "traceback": traceback.format_exc(),
                "call_count": self._call_count
            }
    
    def get_available_tools(self):
        """
        Enhanced tool info with debug stats
        """
        return {
            "server_name": self.name,
            "root_path": str(self.root_path),
            "call_count": self._call_count,
            "tools": [
                {
                    "name": "list_files",
                    "description": "List files in a directory with optional pattern matching",
                    "parameters": ["directory", "pattern"]
                },
                {
                    "name": "read_file", 
                    "description": "Read the contents of a text file",
                    "parameters": ["path", "max_size"]
                },
                {
                    "name": "file_info",
                    "description": "Get detailed information about a file",
                    "parameters": ["path"]
                }
            ]
        }

# Quick test
async def test_robust_server():
    print("🧪 Testing robust file server...")
    server = RobustFileServer("./data")
    
    # Test multiple calls
    for i in range(3):
        print(f"\n--- Test {i+1} ---")
        result = await server.call_tool("list_files", directory=".", pattern="*")
        print(f"Result: {result.get('success', False)}")
        if not result.get('success'):
            print(f"Error: {result.get('error')}")

if __name__ == "__main__":
    asyncio.run(test_robust_server())
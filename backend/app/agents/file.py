"""File agent implementation for file operations."""
import os
import fnmatch
from datetime import datetime
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent


class FileAgent(BaseAgent):
    """Agent for file operations.
    
    Supports:
    - read_file(path) - 讀取檔案內容
    - write_file(path, content, mode) - 寫入檔案
    - list_files(directory, pattern) - 列出目錄內容
    
    Security:
    - 只能在指定的允許目錄中操作
    - 預設允許目錄為 backend/data/
    """

    name = "file"
    description = "Read, write, and list files. Operations are restricted to allowed directories for security."

    # Allowed base directories (relative to project root or absolute)
    # Configure this based on your security requirements
    ALLOWED_DIRECTORIES = [
        "data",
        "uploads",
        "temp",
        "output",
    ]

    # Maximum file size for read/write (5 MB)
    MAX_FILE_SIZE = 5 * 1024 * 1024

    # Blocked file extensions
    BLOCKED_EXTENSIONS = {
        ".exe", ".dll", ".so", ".dylib",
        ".sh", ".bash", ".bat", ".cmd", ".ps1",
        ".py", ".pyc", ".pyo",
        ".js", ".ts", ".jsx", ".tsx",
        ".env", ".pem", ".key", ".crt",
    }

    def __init__(self):
        """Initialize the file agent."""
        super().__init__()
        # Get the base directory (project root)
        self._base_dir = Path(__file__).parent.parent.parent.parent.resolve()
        # Create data directory if it doesn't exist
        data_dir = self._base_dir / "data"
        data_dir.mkdir(exist_ok=True)

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["read", "write", "list", "info", "delete"],
                    "description": "File operation type: 'read', 'write', 'list', 'info', or 'delete'",
                },
                "path": {
                    "type": "string",
                    "description": "File or directory path (relative to allowed directories)",
                },
                "content": {
                    "type": "string",
                    "description": "Content to write (required for 'write' action)",
                },
                "mode": {
                    "type": "string",
                    "enum": ["overwrite", "append"],
                    "default": "overwrite",
                    "description": "Write mode: 'overwrite' (replace file) or 'append' (add to end)",
                },
                "pattern": {
                    "type": "string",
                    "default": "*",
                    "description": "File name pattern filter for 'list' action (e.g., '*.txt', '*.json')",
                },
                "recursive": {
                    "type": "boolean",
                    "default": False,
                    "description": "Whether to list files recursively (for 'list' action)",
                },
            },
            "required": ["action", "path"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute file operation."""
        action = input_data.get("action", "")
        path = input_data.get("path", "")

        if not action:
            return {"error": "Action is required"}
        if not path:
            return {"error": "Path is required"}

        # Resolve and validate path
        resolved_path = self._resolve_path(path)
        if resolved_path is None:
            return {
                "error": f"Access denied. Path must be within allowed directories: {self.ALLOWED_DIRECTORIES}"
            }

        actions_map = {
            "read": self._read_file,
            "write": self._write_file,
            "list": self._list_files,
            "info": self._file_info,
            "delete": self._delete_file,
        }

        handler = actions_map.get(action)
        if handler:
            return await handler(resolved_path, input_data)
        else:
            return {"error": f"Unknown action: {action}"}

    def _resolve_path(self, path: str) -> Path | None:
        """Resolve and validate a path.
        
        Returns the resolved Path if valid, None if access is denied.
        """
        # Clean the path
        path = path.strip()
        
        # Handle paths that start with allowed directory names
        path_parts = Path(path).parts
        if not path_parts:
            return None

        # Check if path starts with an allowed directory
        first_part = path_parts[0].lower()
        
        for allowed_dir in self.ALLOWED_DIRECTORIES:
            if first_part == allowed_dir.lower():
                # Path starts with allowed directory
                resolved = (self._base_dir / path).resolve()
                
                # Verify the resolved path is still within allowed directories
                for allowed in self.ALLOWED_DIRECTORIES:
                    allowed_path = (self._base_dir / allowed).resolve()
                    try:
                        resolved.relative_to(allowed_path)
                        return resolved
                    except ValueError:
                        continue
                
                return None

        # Try prepending 'data/' if not starting with an allowed directory
        resolved = (self._base_dir / "data" / path).resolve()
        data_dir = (self._base_dir / "data").resolve()
        
        try:
            resolved.relative_to(data_dir)
            return resolved
        except ValueError:
            return None

    def _check_extension(self, path: Path) -> tuple[bool, str | None]:
        """Check if file extension is allowed.
        
        Returns (is_allowed, error_message).
        """
        suffix = path.suffix.lower()
        if suffix in self.BLOCKED_EXTENSIONS:
            return False, f"File extension '{suffix}' is not allowed for security reasons"
        return True, None

    async def _read_file(self, path: Path, input_data: dict[str, Any]) -> dict[str, Any]:
        """Read file contents."""
        if not path.exists():
            return {"error": f"File not found: {path.name}"}

        if not path.is_file():
            return {"error": f"Not a file: {path.name}"}

        # Check file size
        file_size = path.stat().st_size
        if file_size > self.MAX_FILE_SIZE:
            return {
                "error": f"File too large ({file_size} bytes). Maximum size is {self.MAX_FILE_SIZE} bytes"
            }

        try:
            content = path.read_text(encoding="utf-8")
            return {
                "action": "read",
                "path": str(path.relative_to(self._base_dir)),
                "filename": path.name,
                "content": content,
                "size": file_size,
                "lines": len(content.splitlines()),
            }
        except UnicodeDecodeError:
            return {"error": "File is not a valid UTF-8 text file"}
        except Exception as e:
            return {"error": f"Failed to read file: {str(e)}"}

    async def _write_file(self, path: Path, input_data: dict[str, Any]) -> dict[str, Any]:
        """Write content to file."""
        content = input_data.get("content", "")
        mode = input_data.get("mode", "overwrite")

        if content is None:
            return {"error": "Content is required for 'write' action"}

        # Check extension
        is_allowed, error = self._check_extension(path)
        if not is_allowed:
            return {"error": error}

        # Check content size
        content_bytes = len(content.encode("utf-8"))
        if content_bytes > self.MAX_FILE_SIZE:
            return {
                "error": f"Content too large ({content_bytes} bytes). Maximum size is {self.MAX_FILE_SIZE} bytes"
            }

        try:
            # Create parent directories if needed
            path.parent.mkdir(parents=True, exist_ok=True)

            if mode == "append" and path.exists():
                with path.open("a", encoding="utf-8") as f:
                    f.write(content)
                message = "Content appended successfully"
            else:
                path.write_text(content, encoding="utf-8")
                message = "File written successfully"

            return {
                "action": "write",
                "path": str(path.relative_to(self._base_dir)),
                "filename": path.name,
                "mode": mode,
                "message": message,
                "size": path.stat().st_size,
            }
        except Exception as e:
            return {"error": f"Failed to write file: {str(e)}"}

    async def _list_files(self, path: Path, input_data: dict[str, Any]) -> dict[str, Any]:
        """List files in directory."""
        pattern = input_data.get("pattern", "*")
        recursive = input_data.get("recursive", False)

        # If path is a file, use its parent directory
        if path.is_file():
            path = path.parent

        if not path.exists():
            # Create the directory
            path.mkdir(parents=True, exist_ok=True)

        if not path.is_dir():
            return {"error": f"Not a directory: {path.name}"}

        try:
            files = []
            directories = []

            if recursive:
                items = list(path.rglob(pattern))
            else:
                items = list(path.glob(pattern))

            for item in items:
                rel_path = str(item.relative_to(path))
                
                if item.is_file():
                    stat = item.stat()
                    files.append({
                        "name": item.name,
                        "path": rel_path,
                        "size": stat.st_size,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    })
                elif item.is_dir() and item != path:
                    directories.append({
                        "name": item.name,
                        "path": rel_path,
                    })

            # Sort by name
            files.sort(key=lambda f: f["name"].lower())
            directories.sort(key=lambda d: d["name"].lower())

            return {
                "action": "list",
                "path": str(path.relative_to(self._base_dir)),
                "pattern": pattern,
                "recursive": recursive,
                "file_count": len(files),
                "directory_count": len(directories),
                "files": files,
                "directories": directories,
            }
        except Exception as e:
            return {"error": f"Failed to list directory: {str(e)}"}

    async def _file_info(self, path: Path, input_data: dict[str, Any]) -> dict[str, Any]:
        """Get file or directory information."""
        if not path.exists():
            return {"error": f"Path not found: {path.name}"}

        try:
            stat = path.stat()
            info = {
                "action": "info",
                "path": str(path.relative_to(self._base_dir)),
                "name": path.name,
                "type": "directory" if path.is_dir() else "file",
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(stat.st_atime).isoformat(),
            }

            if path.is_file():
                info["extension"] = path.suffix
            elif path.is_dir():
                children = list(path.iterdir())
                info["child_count"] = len(children)
                info["file_count"] = sum(1 for c in children if c.is_file())
                info["directory_count"] = sum(1 for c in children if c.is_dir())

            return info
        except Exception as e:
            return {"error": f"Failed to get file info: {str(e)}"}

    async def _delete_file(self, path: Path, input_data: dict[str, Any]) -> dict[str, Any]:
        """Delete a file (not directories)."""
        if not path.exists():
            return {"error": f"File not found: {path.name}"}

        if path.is_dir():
            return {"error": "Cannot delete directories for safety. Only files can be deleted."}

        try:
            filename = path.name
            rel_path = str(path.relative_to(self._base_dir))
            path.unlink()

            return {
                "action": "delete",
                "path": rel_path,
                "filename": filename,
                "message": "File deleted successfully",
            }
        except Exception as e:
            return {"error": f"Failed to delete file: {str(e)}"}

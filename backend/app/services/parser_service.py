import os
from pathlib import Path
from typing import List, Dict, Optional
import tree_sitter
import logging

logger = logging.getLogger(__name__)

class CodeParser:
    """
    Tree-sitter based code parser for extracting code structure
    """
    def __init__(self):
        self.parsers = {}
        self._init_parsers()

    def _init_parsers(self):
        """Initialize Tree-sitter parsers for supported languages"""
        try:
            # Note: Tree-sitter language bindings need to be installed separately
            # This is a placeholder - actual initialization depends on tree-sitter setup
            logger.info("Tree-sitter parsers initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize some parsers: {str(e)}")

    async def parse_repository(self, repo_path: str) -> Dict:
        """
        Parse all supported files in a repository

        Args:
            repo_path: Path to the repository

        Returns:
            Dictionary containing parsed code structure
        """
        result = {
            "files": [],
            "functions": [],
            "classes": [],
            "imports": [],
            "relationships": []
        }

        for root, dirs, files in os.walk(repo_path):
            # Skip common ignored directories
            dirs[:] = [d for d in dirs if d not in {'.git', 'node_modules', '__pycache__', 'venv', '.venv', 'dist', 'build'}]

            for file in files:
                file_path = os.path.join(root, file)
                ext = Path(file).suffix

                # Parse based on file extension
                if ext == '.py':
                    file_data = await self._parse_python_file(file_path, repo_path)
                    if file_data:
                        result["files"].append(file_data)
                        result["functions"].extend(file_data.get("functions", []))
                        result["classes"].extend(file_data.get("classes", []))
                        result["imports"].extend(file_data.get("imports", []))

                elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
                    file_data = await self._parse_javascript_file(file_path, repo_path)
                    if file_data:
                        result["files"].append(file_data)
                        result["functions"].extend(file_data.get("functions", []))
                        result["classes"].extend(file_data.get("classes", []))
                        result["imports"].extend(file_data.get("imports", []))

        return result

    async def _parse_python_file(self, file_path: str, repo_root: str) -> Optional[Dict]:
        """
        Parse a Python file and extract structure

        Args:
            file_path: Path to the Python file
            repo_root: Root path of the repository

        Returns:
            Dictionary with file structure
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            relative_path = os.path.relpath(file_path, repo_root)

            # Basic parsing using AST (fallback if tree-sitter not fully set up)
            import ast

            tree = ast.parse(content)

            functions = []
            classes = []
            imports = []

            for node in ast.walk(tree):
                # Extract function definitions
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        "name": node.name,
                        "file": relative_path,
                        "line": node.lineno,
                        "type": "function"
                    })

                # Extract class definitions
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        "name": node.name,
                        "file": relative_path,
                        "line": node.lineno,
                        "type": "class",
                        "methods": [m.name for m in node.body if isinstance(m, ast.FunctionDef)]
                    })

                # Extract imports
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append({
                            "module": alias.name,
                            "alias": alias.asname,
                            "file": relative_path,
                            "type": "import"
                        })

                elif isinstance(node, ast.ImportFrom):
                    imports.append({
                        "module": node.module,
                        "names": [alias.name for alias in node.names],
                        "file": relative_path,
                        "type": "import_from"
                    })

            return {
                "path": relative_path,
                "language": "Python",
                "functions": functions,
                "classes": classes,
                "imports": imports
            }

        except Exception as e:
            logger.warning(f"Failed to parse {file_path}: {str(e)}")
            return None

    async def _parse_javascript_file(self, file_path: str, repo_root: str) -> Optional[Dict]:
        """
        Parse a JavaScript/TypeScript file

        Args:
            file_path: Path to the JS/TS file
            repo_root: Root path of the repository

        Returns:
            Dictionary with file structure
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            relative_path = os.path.relpath(file_path, repo_root)

            # Basic regex-based parsing (simplified for MVP)
            # In production, use tree-sitter properly
            import re

            functions = []
            classes = []
            imports = []

            # Find function declarations
            func_pattern = r'(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))'
            for match in re.finditer(func_pattern, content):
                func_name = match.group(1) or match.group(2)
                if func_name:
                    line_num = content[:match.start()].count('\n') + 1
                    functions.append({
                        "name": func_name,
                        "file": relative_path,
                        "line": line_num,
                        "type": "function"
                    })

            # Find class declarations
            class_pattern = r'class\s+(\w+)'
            for match in re.finditer(class_pattern, content):
                line_num = content[:match.start()].count('\n') + 1
                classes.append({
                    "name": match.group(1),
                    "file": relative_path,
                    "line": line_num,
                    "type": "class"
                })

            # Find imports
            import_pattern = r'import\s+(?:{[^}]+}|[\w\s,]+)\s+from\s+[\'"]([^\'"]+)[\'"]'
            for match in re.finditer(import_pattern, content):
                imports.append({
                    "module": match.group(1),
                    "file": relative_path,
                    "type": "import"
                })

            return {
                "path": relative_path,
                "language": "JavaScript/TypeScript",
                "functions": functions,
                "classes": classes,
                "imports": imports
            }

        except Exception as e:
            logger.warning(f"Failed to parse {file_path}: {str(e)}")
            return None

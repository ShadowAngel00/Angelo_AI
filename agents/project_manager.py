"""
Project manager for creating and organizing generated projects.
"""

import os
import re
import html
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime


class ProjectManager:
    """Manages project creation and file organization."""
    
    def __init__(self, base_path: str = "projects"):
        """Initialize the project manager."""
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
        self.current_project: Optional[str] = None
    
    def create_project(self, project_name: str) -> Path:
        """
        Create a new project directory.
        
        Args:
            project_name: Name of the project
            
        Returns:
            Path to the created project directory
        """
        # Clean project name (remove invalid characters)
        clean_name = self._clean_project_name(project_name)
        
        # Add timestamp to avoid conflicts
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_dir_name = f"{clean_name}_{timestamp}"
        
        # Create project directory
        project_path = self.base_path / project_dir_name
        project_path.mkdir(exist_ok=True)
        
        self.current_project = str(project_path)
        return project_path
    
    def _clean_project_name(self, name: str) -> str:
        """Clean project name by removing invalid characters."""
        # Remove or replace invalid characters
        clean_name = re.sub(r'[<>:"/\\|?*]', '_', name)
        # Remove extra spaces and replace with underscores
        clean_name = re.sub(r'\s+', '_', clean_name.strip())
        # Remove multiple underscores
        clean_name = re.sub(r'_+', '_', clean_name)
        # Remove leading/trailing underscores
        clean_name = clean_name.strip('_')
        # Limit length
        if len(clean_name) > 50:
            clean_name = clean_name[:50]
        return clean_name
    
    def _decode_html_entities(self, content: str) -> str:
        """Decode HTML entities in content."""
        return html.unescape(content)
    
    def get_project_path(self) -> Optional[Path]:
        """Get the current project path."""
        if self.current_project:
            return Path(self.current_project)
        return None
    
    def create_file(self, filename: str, content: str) -> Path:
        """
        Create a file in the current project.
        
        Args:
            filename: Name of the file
            content: Content of the file
            
        Returns:
            Path to the created file
        """
        if not self.current_project:
            raise ValueError("No current project. Create a project first.")
        
        project_path = Path(self.current_project)
        file_path = project_path / filename
        
        # Create subdirectories if needed
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Decode HTML entities in content
        decoded_content = self._decode_html_entities(content)
        
        # Write file content
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(decoded_content)
        
        return file_path
    
    def create_website_project(self, project_name: str, html_content: str, css_content: str = "", js_content: str = "") -> Dict[str, Path]:
        """
        Create a complete website project.
        
        Args:
            project_name: Name of the project
            html_content: HTML content
            css_content: CSS content (optional)
            js_content: JavaScript content (optional)
            
        Returns:
            Dictionary with file paths
        """
        project_path = self.create_project(project_name)
        
        files = {}
        
        # Create HTML file
        if html_content:
            files['html'] = self.create_file('index.html', html_content)
        
        # Create CSS file
        if css_content:
            files['css'] = self.create_file('style.css', css_content)
        
        # Create JavaScript file
        if js_content:
            files['js'] = self.create_file('script.js', js_content)
        
        # Create README
        readme_content = f"""# {project_name}

Progetto generato automaticamente da Angelo AI Assistant.

## File inclusi:
- index.html - Pagina principale
- style.css - Stili CSS
- script.js - JavaScript (se presente)

## Come utilizzare:
1. Apri index.html in un browser web
2. Personalizza i contenuti secondo le tue esigenze

Generato il: {datetime.now().strftime("%d/%m/%Y alle %H:%M:%S")}
"""
        files['readme'] = self.create_file('README.md', readme_content)
        
        return files
    
    def create_python_project(self, project_name: str, python_content: str, requirements: str = "") -> Dict[str, Path]:
        """
        Create a Python project.
        
        Args:
            project_name: Name of the project
            python_content: Python code content
            requirements: Requirements.txt content (optional)
            
        Returns:
            Dictionary with file paths
        """
        project_path = self.create_project(project_name)
        
        files = {}
        
        # Create main Python file
        if python_content:
            files['python'] = self.create_file('main.py', python_content)
        
        # Create requirements.txt
        if requirements:
            files['requirements'] = self.create_file('requirements.txt', requirements)
        
        # Create README
        readme_content = f"""# {project_name}

Progetto Python generato automaticamente da Angelo AI Assistant.

## File inclusi:
- main.py - Codice Python principale
- requirements.txt - Dipendenze (se presente)

## Come utilizzare:
1. Installa le dipendenze: `pip install -r requirements.txt`
2. Esegui il programma: `python main.py`

Generato il: {datetime.now().strftime("%d/%m/%Y alle %H:%M:%S")}
"""
        files['readme'] = self.create_file('README.md', readme_content)
        
        return files
    
    def list_projects(self) -> list:
        """List all created projects."""
        projects = []
        for item in self.base_path.iterdir():
            if item.is_dir():
                projects.append({
                    'name': item.name,
                    'path': str(item),
                    'created': datetime.fromtimestamp(item.stat().st_ctime).strftime("%d/%m/%Y %H:%M:%S")
                })
        return sorted(projects, key=lambda x: x['created'], reverse=True)
    
    def get_project_info(self, project_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific project."""
        project_path = self.base_path / project_name
        if not project_path.exists() or not project_path.is_dir():
            return None
        
        files = []
        for item in project_path.rglob('*'):
            if item.is_file():
                files.append({
                    'name': item.name,
                    'path': str(item),
                    'size': item.stat().st_size,
                    'modified': datetime.fromtimestamp(item.stat().st_mtime).strftime("%d/%m/%Y %H:%M:%S")
                })
        
        return {
            'name': project_name,
            'path': str(project_path),
            'created': datetime.fromtimestamp(project_path.stat().st_ctime).strftime("%d/%m/%Y %H:%M:%S"),
            'files': files
        }


# Global project manager instance
project_manager = ProjectManager()

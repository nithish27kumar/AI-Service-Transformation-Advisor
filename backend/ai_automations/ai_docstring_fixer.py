"""
Automatic Module Docstring Fixer
Adds missing module docstrings to Python files
"""
from pathlib import Path

class DocstringFixer:
    """Fixes missing docstrings in Python modules"""
    
    def __init__(self, project_path):
        self.project_path = Path(project_path)
    
    def add_module_docstrings(self):
        """Add missing module docstrings"""
        for py_file in self.project_path.rglob("*.py"):
            if "__pycache__" in str(py_file):
                continue
            
            with open(py_file, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Check if file lacks module docstring
            if content.strip() and not content.strip()[0] in ('"""', "'"):
                # Add docstring
                doc_start = '''"""' + f"
{py_file.name}: Module for {py_file.stem}

Auto-generated module documentation.
" + '''"""'
                new_content = doc_start + "
" + content
                
                with open(py_file, "w", encoding="utf-8") as f:
                    f.write(new_content)
                
                print(f"Added docstring to {py_file.name}")

if __name__ == "__main__":
    fixer = DocstringFixer(".")
    fixer.add_module_docstrings()

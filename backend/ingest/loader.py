import os
from pathlib import Path
import hashlib
from typing import List, Dict


def get_files_from_folder(folder_path: str) -> List[Dict]:
    """
    Scan folder and return list of files with metadata
    
    Args:
        folder_path: Path to folder containing documents
        
    Returns:
        List of dictionaries containing file metadata
    """
    files = []
    folder = Path(folder_path)
    
    # Check if folder exists
    if not folder.exists():
        print(f"⚠️  Folder {folder_path} does not exist")
        return files
    
    # Supported file extensions
    supported_extensions = ['.txt', '.md', '.pdf', '.docx']
    
    for file_path in folder.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            files.append({
                'path': str(file_path),
                'name': file_path.name,
                'extension': file_path.suffix.lower(),
                'hash': compute_file_hash(str(file_path))
            })
    
    return files


def compute_file_hash(file_path: str) -> str:
    """
    Compute SHA-256 hash of file contents
    
    Args:
        file_path: Path to file
        
    Returns:
        SHA-256 hash as hex string
    """
    sha256 = hashlib.sha256()
    
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    
    return sha256.hexdigest()


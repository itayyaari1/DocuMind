from pathlib import Path
import pypdf
from docx import Document as DocxDocument


def extract_text(file_path: str) -> str:
    """
    Extract text from various file formats
    
    Args:
        file_path: Path to file
        
    Returns:
        Extracted text content
        
    Raises:
        ValueError: If file type is not supported
    """
    extension = Path(file_path).suffix.lower()
    
    if extension in ['.txt', '.md']:
        return extract_text_plain(file_path)
    elif extension == '.pdf':
        return extract_text_pdf(file_path)
    elif extension == '.docx':
        return extract_text_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {extension}")


def extract_text_plain(file_path: str) -> str:
    """
    Extract text from plain text or markdown files
    
    Args:
        file_path: Path to file
        
    Returns:
        File contents as string
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def extract_text_pdf(file_path: str) -> str:
    """
    Extract text from PDF files
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        Extracted text from all pages
    """
    text = []
    
    with open(file_path, 'rb') as f:
        pdf = pypdf.PdfReader(f)
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    
    return '\n'.join(text)


def extract_text_docx(file_path: str) -> str:
    """
    Extract text from DOCX files
    
    Args:
        file_path: Path to DOCX file
        
    Returns:
        Extracted text from all paragraphs
    """
    doc = DocxDocument(file_path)
    return '\n'.join([para.text for para in doc.paragraphs if para.text.strip()])


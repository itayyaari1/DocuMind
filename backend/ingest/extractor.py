from pathlib import Path
import pypdf
from docx import Document as DocxDocument


def clean_text(text: str) -> str:
    """
    Clean text by removing problematic characters
    
    Args:
        text: Raw text
        
    Returns:
        Cleaned text without NUL bytes and other problematic characters
    """
    # Remove NUL bytes (0x00) which PostgreSQL doesn't allow
    text = text.replace('\x00', '')
    # Remove other control characters except newlines and tabs
    text = ''.join(char for char in text if ord(char) >= 32 or char in ['\n', '\t', '\r'])
    return text


def extract_text(file_path: str) -> str:
    """
    Extract text from various file formats
    
    Args:
        file_path: Path to file
        
    Returns:
        Extracted text content (cleaned)
        
    Raises:
        ValueError: If file type is not supported
    """
    extension = Path(file_path).suffix.lower()
    
    if extension in ['.txt', '.md']:
        text = extract_text_plain(file_path)
    elif extension == '.pdf':
        text = extract_text_pdf(file_path)
    elif extension == '.docx':
        text = extract_text_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {extension}")
    
    # Clean the text before returning
    return clean_text(text)


def extract_text_plain(file_path: str) -> str:
    """
    Extract text from plain text or markdown files
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def extract_text_pdf(file_path: str) -> str:
    """
    Extract text from PDF files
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
    """
    doc = DocxDocument(file_path)
    return '\n'.join([para.text for para in doc.paragraphs if para.text.strip()])


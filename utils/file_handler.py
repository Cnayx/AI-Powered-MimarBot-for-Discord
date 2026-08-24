# utils/file_handler.py - File Reading and Writing Operations
import os
import logging
from typing import Optional

import PyPDF2
from docx import Document

logger = logging.getLogger("MimarBot.FileHandler")

# Supported file extensions
SUPPORTED_EXTENSIONS = [".pdf", ".docx", ".txt"]

async def read_file(file_path: str) -> Optional[str]:
    """
    Reads a file and extracts its text content.
    
    Args:
        file_path (str): Full path to the file (e.g., data/temp/document.pdf).
    
    Returns:
        str: The extracted text content. Returns None on failure.
    """
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        return None

    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".txt":
            return await _read_txt(file_path)
        elif ext == ".pdf":
            return await _read_pdf(file_path)
        elif ext == ".docx":
            return await _read_docx(file_path)
        else:
            logger.warning(f"Unsupported file type: {ext}")
            return None
    except Exception as e:
        logger.error(f"File read error ({file_path}): {e}")
        return None

async def _read_txt(path: str) -> str:
    """Reads a TXT file."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

async def _read_pdf(path: str) -> str:
    """Reads a PDF file."""
    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()

async def _read_docx(path: str) -> str:
    """Reads a DOCX file."""
    doc = Document(path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text.strip()

async def write_docx(content: str, output_path: str) -> bool:
    """
    Writes the given content to a new DOCX file.
    
    Args:
        content (str): The text content to write.
        output_path (str): Output file path (e.g., data/temp/report.docx).
    
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        doc = Document()
        # Add a heading
        doc.add_heading("MimarBot Report", level=1)
        # Split content into paragraphs
        for paragraph in content.split("\n"):
            if paragraph.strip():
                doc.add_paragraph(paragraph.strip())
        doc.save(output_path)
        logger.info(f"DOCX created: {output_path}")
        return True
    except Exception as e:
        logger.error(f"DOCX write error: {e}")
        return False

async def write_pdf(content: str, output_path: str) -> bool:
    """
    Writes the given content to a simple PDF file.
    (Note: PyPDF2 has limited write support. This creates a plain text PDF as a temporary solution.)
    
    Args:
        content (str): The text content to write.
        output_path (str): Output file path.
    
    Returns:
        bool: True if successful, False otherwise.
    """
    try:
        # Temporary workaround: save as text with .pdf extension
        # Will be replaced with proper PDF generation (reportlab) later
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"PDF (temporary) created: {output_path}")
        return True
    except Exception as e:
        logger.error(f"PDF write error: {e}")
        return False
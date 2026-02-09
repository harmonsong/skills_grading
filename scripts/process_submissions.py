import os
import sys
import subprocess
import traceback
from pypdf import PdfReader

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

import tempfile
import shutil

def extract_pdf_ocr(filepath):
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            # Convert PDF to images
            image_prefix = os.path.join(temp_dir, "page")
            subprocess.run(
                ["magick", "-density", "300", filepath, "-depth", "8", "-strip", "-background", "white", "-alpha", "off", f"{image_prefix}-%03d.png"],
                check=True, capture_output=True
            )
            
            text = ""
            # Process each image with tesseract
            images = sorted([f for f in os.listdir(temp_dir) if f.endswith(".png")])
            for i, img_file in enumerate(images):
                img_path = os.path.join(temp_dir, img_file)
                result = subprocess.run(
                    ["tesseract", img_path, "stdout"],
                    capture_output=True, text=True, check=True
                )
                if result.stdout.strip():
                    text += f"\n--- Page {i+1} (OCR) ---\n"
                    text += result.stdout
            
            return text
    except Exception as e:
        return f"Error running OCR on {filepath}: {e}"

def clean_extracted_text(text):
    """
    Clean up fragmented PDF text extraction.
    pypdf sometimes outputs each word on a separate line.
    This function merges them back into coherent paragraphs.
    
    Strategy: Join everything first, then intelligently split by sections.
    """
    import re
    
    lines = text.split('\n')
    sections = []  # Each section is a page or logical unit
    current_section = []
    current_section_header = None
    
    for line in lines:
        stripped = line.strip()
        
        # Page markers start new sections
        if stripped.startswith('--- Page') or stripped.startswith('=== '):
            if current_section:
                sections.append((current_section_header, ' '.join(current_section)))
                current_section = []
            current_section_header = stripped
            continue
        
        # Skip empty lines
        if not stripped:
            continue
        
        # Add to current section
        current_section.append(stripped)
    
    # Flush
    if current_section:
        sections.append((current_section_header, ' '.join(current_section)))
    
    # Now format each section
    result = []
    for header, content in sections:
        if header:
            result.append(header)
        
        # Clean up multiple spaces
        content = re.sub(r'\s+', ' ', content)
        
        # Fix spacing around punctuation
        content = re.sub(r'\s+([.,;:!?])', r'\1', content)
        
        # Put bullet points on new lines with proper formatting
        content = re.sub(r'\s*(●)\s*', r'\n● ', content)
        content = re.sub(r'\s*(○)\s*', r'\n  ○ ', content)
        content = re.sub(r'\s*(■)\s*', r'\n    ■ ', content)
        content = re.sub(r'\s*(•)\s*', r'\n• ', content)
        
        # Put headers on new lines (ALL CAPS words followed by content)
        content = re.sub(r'\s+(BIG IDEAS)\s*', r'\n\n**\1**\n', content)
        content = re.sub(r'\s+(VOCABULARY)\s*', r'\n\n**\1**\n', content)
        content = re.sub(r'\s+(QUANTITATIVE FACTS)\s*', r'\n\n**\1**\n', content)
        content = re.sub(r'\s+(REAL-WORLD EXAMPLES)\s*', r'\n\n**\1**\n', content)
        
        result.append(content.strip())
    
    return '\n'.join(result)

def extract_pdf_text(filepath):
    try:
        reader = PdfReader(filepath)
        text = ""
        for i, page in enumerate(reader.pages):
            extracted = False
            try:
                # Try standard extraction first
                page_text = page.extract_text()
                
                # If standard fails or is empty, try layout mode which helps with some Word conversions
                if not page_text or not page_text.strip():
                    try:
                        page_text = page.extract_text(extraction_mode="layout")
                    except:
                        pass # Fallback to empty string if layout fails too
                    
                if page_text and len(page_text.strip()) > 50:
                    text += f"\n--- Page {i+1} ---\n"
                    text += page_text
                    extracted = True
            except Exception as e:
                print(f"Error on page {i+1} of {filepath}: {e}", file=sys.stderr)
        
        # Fallback to OCR if very little text found
        if len(text.strip()) < 100:
            print(f"Warning: Low text content ({len(text.strip())} chars) in {filepath}. Attempting OCR...", file=sys.stderr)
            ocr_text = extract_pdf_ocr(filepath)
            
            # Check if OCR also failed
            if ocr_text.startswith("Error"):
                # Return a message that tells the model to read the PDF directly
                return f"[TEXT EXTRACTION FAILED] Cannot extract text from this PDF.\nPDF Path: {filepath}\nPlease use view_file tool to read this PDF directly for grading."
            
            if len(ocr_text.strip()) > len(text.strip()):
                return clean_extracted_text(ocr_text)
        
        # Clean up the extracted text
        return clean_extracted_text(text)
    except Exception as e:
        return f"[TEXT EXTRACTION FAILED] Error reading PDF.\nPDF Path: {filepath}\nError: {e}\nPlease use view_file tool to read this PDF directly for grading."

def extract_pptx_text(filepath):
    if not Presentation:
        return "Error: python-pptx not installed."
    try:
        prs = Presentation(filepath)
        text = []
        for i, slide in enumerate(prs.slides):
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    slide_text.append(shape.text)
            if slide_text:
                text.append(f"--- Slide {i+1} ---")
                text.append("\n".join(slide_text))
        return "\n".join(text)
    except Exception as e:
        return f"Error reading PPTX {filepath}: {e}"

def extract_doc_text(filepath):
    # Use macOS textutil for .doc and .docx
    try:
        result = subprocess.run(
            ['textutil', '-convert', 'txt', '-stdout', filepath],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            return result.stdout
        else:
            return f"Error extracting text from DOC/DOCX: {result.stderr}"
    except Exception as e:
        return f"Error running textutil: {e}"

def process_folder(folder_path):
    if not os.path.exists(folder_path):
        print(f"Error: Folder not found: {folder_path}")
        return

    files = sorted([f for f in os.listdir(folder_path) if not f.startswith('.')])
    
    # Check if empty
    if not files:
        print(f"No files found in {folder_path}")
        return

    print(f"Found {len(files)} files to process in {folder_path}\n")

    for filename in files:
        filepath = os.path.join(folder_path, filename)
        
        # Skip directories
        if os.path.isdir(filepath):
            continue

        print(f"=== START SUBMISSION: {filename} ===")
        
        content = ""
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == '.pdf':
            content = extract_pdf_text(filepath)
        elif ext == '.pptx':
            content = extract_pptx_text(filepath)
        elif ext in ['.doc', '.docx']:
            content = extract_doc_text(filepath)
        else:
            content = f"[Skipping unsupported file type: {ext}]"
            
        print(content)
        print(f"=== END SUBMISSION: {filename} ===\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        process_folder(sys.argv[1])
    else:
        print("Usage: python process_submissions.py <folder_path>")

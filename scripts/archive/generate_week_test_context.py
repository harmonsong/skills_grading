
import os
import traceback
from pptx import Presentation
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None
import subprocess

def extract_ppt_text(ppt_path, start_slide=1, end_slide=None):
    try:
        prs = Presentation(ppt_path)
        text_content = []
        for i, slide in enumerate(prs.slides):
            slide_num = i + 1
            if start_slide <= slide_num <= (end_slide if end_slide else float('inf')):
                slide_text = []
                # Extract text from shapes
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        # Clean up text
                        clean_text = shape.text.strip()
                        if clean_text:
                            slide_text.append(clean_text)
                
                # Add slide number and text to output
                if slide_text:
                    text_content.append(f"--- Slide {slide_num} ---\n" + "\n".join(slide_text))
        return "\n\n".join(text_content)
    except Exception as e:
        return f"Error reading PPT: {e}"

def extract_pdf_text(pdf_path):
    if not PdfReader:
        return "Error: pypdf not installed."
    
    try:
        reader = PdfReader(pdf_path)
        text_content = []
        num_pages = len(reader.pages)
        print(f"PDF has {num_pages} pages.")
        
        for i in range(num_pages):
            try:
                page = reader.pages[i]
                text = page.extract_text()
                if text:
                    text_content.append(f"--- Student Submission Page {i+1} ---\n{text}")
                else:
                    text_content.append(f"--- Student Submission Page {i+1} ---\n[No text extracted]")
            except Exception as e:
                print(f"Error reading page {i+1}: {e}")
                text_content.append(f"--- Error Reading Page {i+1} ---\n{str(e)}")
                
        return "\n\n".join(text_content)
    except Exception as e:
        traceback.print_exc()
        return f"Error opening PDF: {e}"

def extract_doc_text(doc_path):
    try:
        if not os.path.exists(doc_path):
            return f"Error: File not found: {doc_path}"

        cmd = ["textutil", "-convert", "txt", "-stdout", doc_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return f"--- Midterm Content ---\n{result.stdout}"
        else:
            return f"Error running textutil: {result.stderr}"
            
    except Exception as e:
        return f"Error reading DOC: {e}"

if __name__ == "__main__":
    base_dir = "/Users/mac/OneDrive - Yale University/2_26SP/Plate Tectonics/Weekly Summary/Week test"
    
    # Paths
    ppt_path = os.path.join(base_dir, "EPS212_PPT01_Plate Tectonics.pptx")
    student_pdf_path = os.path.join(base_dir, "All.pdf")
    midterm_doc_path = os.path.join(base_dir, "EPS 212 midterm 2025_KEY.doc")
    
    output_dir = "/Users/mac/.gemini/antigravity/skills/grading-assistant"

    # Extract PPT
    if os.path.exists(ppt_path):
        print("Extracting PPT (Slides 22-42)...")
        ppt_txt = extract_ppt_text(ppt_path, start_slide=22, end_slide=42)
        with open(os.path.join(output_dir, "extracted_ppt.txt"), "w") as f:
            f.write(ppt_txt)
    else:
        print("PPT file not found.")

    # Extract Midterm
    if os.path.exists(midterm_doc_path):
        print("Extracting Midterm...")
        midterm_txt = extract_doc_text(midterm_doc_path)
        with open(os.path.join(output_dir, "extracted_midterm.txt"), "w") as f:
            f.write(midterm_txt)
    else:
        print("Midterm file not found.")

    # Extract Submissions
    if os.path.exists(student_pdf_path):
        print("Extracting Student Submissions...")
        submissions_txt = extract_pdf_text(student_pdf_path)
        with open(os.path.join(output_dir, "extracted_submissions.txt"), "w") as f:
            f.write(submissions_txt)
    else:
        print("Submissions file not found.")

    print("Extraction complete.")

import sys
import traceback
from pypdf import PdfReader

def extract_text(pdf_path):
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for i, page in enumerate(reader.pages):
            try:
                # Try standard extraction first
                page_text = page.extract_text()
                
                # If standard fails or is empty, try layout mode which helps with some Word conversions
                if not page_text or not page_text.strip():
                    page_text = page.extract_text(extraction_mode="layout")
                    
                if page_text and page_text.strip():
                    text += f"\n--- Page {i+1} ---\n"
                    text += page_text
            except Exception as e:
                print(f"Error on page {i+1}: {e}", file=sys.stderr)
                traceback.print_exc()
        return text
    except Exception as e:
        return f"File Error: {e}"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(extract_text(sys.argv[1]))
    else:
        print("Usage: python extract_text_test.py <path_to_pdf>")

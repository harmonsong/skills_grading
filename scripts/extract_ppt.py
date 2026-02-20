import sys
from pptx import Presentation
import tempfile
import subprocess
import os
def extract_ppt_text(ppt_path, start_page=None, end_page=None):
    """
    Extract text from PowerPoint slides.
    
    Args:
        ppt_path: Path to the .pptx file
        start_page: First slide to extract (1-indexed, inclusive). None = start from 1.
        end_page: Last slide to extract (1-indexed, inclusive). None = go to end.
    """
    try:
        prs = Presentation(ppt_path)
        text = []
        total_slides = len(prs.slides)
        
        # Handle page range (convert to 0-indexed)
        start_idx = (start_page - 1) if start_page else 0
        end_idx = end_page if end_page else total_slides
        
        # Validate range
        start_idx = max(0, start_idx)
        end_idx = min(total_slides, end_idx)
        
        print(f"# Extracting slides {start_idx + 1} to {end_idx} (of {total_slides} total)", file=sys.stderr)
        
        for i, slide in enumerate(prs.slides):
            # Skip slides outside the range
            if i < start_idx or i >= end_idx:
                continue
                
            slide_text = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text.strip())
                
                # Check for images and run OCR
                if hasattr(shape, "image"):
                    try:
                        image = shape.image
                        image_bytes = image.blob
                        image_ext = image.ext
                        
                        with tempfile.TemporaryDirectory() as temp_dir:
                            img_path = os.path.join(temp_dir, f"image.{image_ext}")
                            with open(img_path, "wb") as f:
                                f.write(image_bytes)
                            
                            # Run tesseract
                            result = subprocess.run(
                                ["tesseract", img_path, "stdout"],
                                capture_output=True, text=True, check=False
                            )
                            ocr_text = result.stdout.strip()
                            if ocr_text:
                                slide_text.append(f"[Image OCR]: {ocr_text}")
                    except Exception as e:
                        print(f"Warning: Failed to extract text from image on slide {i+1}: {e}", file=sys.stderr)

            if slide_text:
                text.append(f"--- Slide {i+1} ---\n" + "\n".join(slide_text))
        
        return "\n\n".join(text)
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_ppt.py <path_to_pptx> [start_page] [end_page]")
        print("Example: python extract_ppt.py lecture.pptx 22 44")
        sys.exit(1)
    
    ppt_path = sys.argv[1]
    start_page = int(sys.argv[2]) if len(sys.argv) > 2 else None
    end_page = int(sys.argv[3]) if len(sys.argv) > 3 else None
    
    print(extract_ppt_text(ppt_path, start_page, end_page))

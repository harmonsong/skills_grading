
import re
import os

INPUT_FILE = "/Users/mac/.gemini/antigravity/skills/grading-assistant/extracted_submissions.txt"
OUTPUT_FILE = "/Users/mac/.gemini/antigravity/skills/grading-assistant/parsed_submissions.txt"

def parse_submissions():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        with open(INPUT_FILE, "r", encoding="latin-1") as f:
            content = f.read()

    # Regex to split by page headers
    regex = r'(--- (?:Student Submission|Error Reading) Page \d+ ---)'
    parts = re.split(regex, content)
    
    pages = []
    
    # Iterate through parts (Header -> Content)
    for i in range(1, len(parts), 2):
        header = parts[i]
        content_chunk = parts[i+1] if i+1 < len(parts) else ""
        lines = [l.strip() for l in content_chunk.strip().split('\n') if l.strip()]
        is_error = "Error" in header
        
        signature = None
        if lines and not is_error:
            # Check last line for signature (heuristic: short line at bottom)
            last = lines[-1]
            if len(last) < 40:
                signature = last
        
        pages.append({"header": header, "lines": lines, "signature": signature, "is_error": is_error})

    students = []
    current_sig = None
    current_lines = []
    
    for page in pages:
        if page["is_error"]:
            if current_lines:
                students.append({"name": current_sig if current_sig else "Unknown", "lines": current_lines})
                current_lines = []
                current_sig = None
            students.append({"name": "_ERROR_", "lines": ["Error Parsing Page Details"]})
            continue
            
        if page["signature"]:
            if current_sig is None:
                current_sig = page["signature"]
                current_lines = page["lines"][:-1] # Remove signature
            elif page["signature"] == current_sig:
                current_lines.extend(page["lines"][:-1]) # Remove signature
            else:
                # New student
                students.append({"name": current_sig, "lines": current_lines})
                current_sig = page["signature"]
                current_lines = page["lines"][:-1]
        else:
            # No signature (middle page or unknown)
            if current_sig:
                current_lines.extend(page["lines"])
            else:
                current_sig = "Unknown"
                current_lines = page["lines"]
                
    if current_lines:
        students.append({"name": current_sig if current_sig else "Unknown", "lines": current_lines})

    # Write Output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for student in students:
            name = student["name"]
            text = "\n".join(student["lines"])
            f.write(f"=== STUDENT: {name} ===\n")
            f.write(text)
            f.write("\n==============================\n\n")
            
    print(f"Parsed {len(students)} student entries. Saved to {OUTPUT_FILE}")
    for s in students:
        print(f"- {s['name']}")

if __name__ == "__main__":
    parse_submissions()

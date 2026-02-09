
import re

input_file = "/Users/songshuhao/OneDrive - Yale University/2_26SP/Plate Tectonics/Weekly Summary/Week test gemini pro 2/extracted_submissions.txt"
output_file = "/Users/songshuhao/OneDrive - Yale University/2_26SP/Plate Tectonics/Weekly Summary/Week test gemini pro 2/flattened_submissions.txt"

def flatten_text(text):
    # Remove "--- Page X ---"
    text = re.sub(r'--- Page \d+ ---', '', text)
    # Join lines that are likely part of the same paragraph
    # The current file seems to have one word per line often
    # We can just replace newlines with spaces, unless it's a double newline?
    # Let's see the structure.
    # It seems like "word \n word \n"
    # So replacing all single \n with space, and double \n with double \n might work.
    
    # Simple approach: Replace single newlines with spaces.
    # But preserve submission boundaries.
    lines = text.split('\n')
    flattened_lines = []
    
    current_submission = []
    
    for line in lines:
        if line.startswith("=== START SUBMISSION"):
            if current_submission:
                flattened_lines.append(" ".join(current_submission))
                current_submission = []
            flattened_lines.append("\n" + line + "\n")
        elif line.startswith("=== END SUBMISSION"):
            if current_submission:
                flattened_lines.append(" ".join(current_submission))
                current_submission = []
            flattened_lines.append("\n" + line + "\n")
        else:
            stripped = line.strip()
            if stripped:
                current_submission.append(stripped)
    
    if current_submission:
        flattened_lines.append(" ".join(current_submission))
        
    return "\n".join(flattened_lines)

with open(input_file, 'r', encoding='utf-8') as f:
    content = f.read()

flattened = flatten_text(content)

with open(output_file, 'w', encoding='utf-8') as f:
    f.write(flattened)

print(f"Flattened file saved to {output_file}")

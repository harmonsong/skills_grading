import sys
import re

def get_student_submissions(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Split by the start marker
    # The first split will be empty or prologue, subsequent will be submissions
    chunks = content.split("=== START SUBMISSION: ")
    submissions = []
    
    for chunk in chunks:
        if not chunk.strip():
            continue
            
        # Extract filename (the line continues until " ===")
        match = re.search(r"(.*?) ===", chunk)
        if match:
            filename = match.group(1)
            # The rest is the body
            body = chunk[match.end():].strip()
            submissions.append({"filename": filename, "body": body})
            
    return submissions

def print_batch(file_path, start_index, count):
    submissions = get_student_submissions(file_path)
    end_index = min(start_index + count, len(submissions))
    
    print(f"Printing submissions {start_index+1} to {end_index} of {len(submissions)}\n")
    
    for i in range(start_index, end_index):
        if i >= len(submissions):
            break
        sub = submissions[i]
        print(f"--- Student {i+1}: {sub['filename']} ---")
        print(sub['body'])
        print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python print_submissions_batch.py <file_path> <start_index> <count>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    start_index = int(sys.argv[2])
    count = int(sys.argv[3])
    
    print_batch(file_path, start_index, count)

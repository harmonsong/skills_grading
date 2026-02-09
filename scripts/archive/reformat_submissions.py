
import sys

def reformat_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"File not found: {filepath}")
        return

    current_text = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith("=== START SUBMISSION") or line.startswith("=== END SUBMISSION"):
            if current_text:
                print(" ".join(current_text))
                print("\n")
                current_text = []
            print(f"\n{line}\n")
        elif line.startswith("--- Page"):
            # Skip page markers or print them clearly? Skip to make flow better.
            continue
        else:
            current_text.append(line)
            
    if current_text:
        print(" ".join(current_text))

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        reformat_file(sys.argv[1])
    else:
        print("Usage: python3 reformat_submissions.py <filepath>")

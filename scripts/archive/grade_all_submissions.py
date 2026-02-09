
import re
import os

INPUT_FILE = "submissions_output.txt"
OUTPUT_FILE = "grading_report.md"

RUBRIC_KEYWORDS = {
    "Coverage": [
        "isostasy", "lithosphere", "asthenosphere", "archimedes", "rebound", 
        "viscosity", "hudson bay", "airy", "moho", "crust", "mantle", 
        "float", "buoyancy", "equilibrium", "flexure", "load", "iceberg",
        "plate tectonics", "shear", "stress", "strain"
    ],
    "Interest": [
        "visited", "trip", "personal", "experience", "saw", "traveled", 
        "hike", "museum", "vacation", "remember", "my uncle", "my aunt", 
        "my family", "i went", "i saw", "when i was", "yellowstone"
    ],
    "Creativity": [
        "?", "wonder", "curious", "question", "why", "how", "what if", 
        "perhaps", "maybe", "could it be", "future", "implication"
    ],
    "Midterm": [
        "7 km", "40 km", "4.4 ga", "180 ma", "root", "sqrt", "square root", 
        "basalt", "gabbro", "sheeted dike", "pillow basalt", "moho", 
        "average thickness", "oceanic crust", "continental crust", 
        "cooling", "heat equation", "1300 c", "isotherm", "density"
    ]
}

def analyze_text(text):
    text_lower = text.lower()
    scores = {}
    
    # Coverage
    coverage_hits = []
    for kw in RUBRIC_KEYWORDS["Coverage"]:
        if kw in text_lower:
            coverage_hits.append(kw)
    scores["Coverage_Count"] = len(coverage_hits)
    scores["Coverage_Keywords"] = coverage_hits
    
    # Interest
    interest_hits = []
    for kw in RUBRIC_KEYWORDS["Interest"]:
        if kw in text_lower:
            interest_hits.append(kw)
    scores["Interest_Count"] = len(interest_hits)
    scores["Interest_Keywords"] = interest_hits
    
    # Creativity
    creativity_hits = []
    for kw in RUBRIC_KEYWORDS["Creativity"]:
        if kw in text_lower:
            creativity_hits.append(kw)
    scores["Creativity_Count"] = len(creativity_hits)
    scores["Question_Count"] = text.count("?")
    
    # Midterm
    midterm_hits = []
    for kw in RUBRIC_KEYWORDS["Midterm"]:
        if kw in text_lower:
            midterm_hits.append(kw)
    scores["Midterm_Count"] = len(midterm_hits)
    scores["Midterm_Keywords"] = midterm_hits
    
    return scores

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    # Split by submission
    submissions = content.split("=== START SUBMISSION: ")
    results = []

    for sub in submissions:
        if not sub.strip():
            continue
            
        lines = sub.split("\n")
        filename = lines[0].strip(" =")
        body = "\n".join(lines[1:])
        
        # Clean text
        # Remove "--- Page X ---"
        body = re.sub(r'--- Page \d+ ---', '', body)
        # Fix the word-per-line issue if possible, though keywords search works on multiline too.
        # But for snippet extraction, better to have readable text.
        # Simple heuristic: join lines if they don't end in punctuation?
        # Actually keyword search is fine on raw text.
        
        analysis = analyze_text(body)
        
        # Calculate Tentative Grade
        grade = 0
        
        # Coverage (Max 3)
        # Heuristic: >5 keywords = 3, 3-5 = 2, 1-2 = 1
        cv = analysis["Coverage_Count"]
        if cv >= 6: cov_pts = 3
        elif cv >= 3: cov_pts = 2
        elif cv >= 1: cov_pts = 1
        else: cov_pts = 0
        grade += cov_pts
        
        # Logic (Max 3) - Default 3 if enough length
        if len(body) > 500: log_pts = 3
        elif len(body) > 200: log_pts = 2
        else: log_pts = 0 # Empty or very short
        grade += log_pts
        
        # Interest (Max 1)
        # Requires manual check but if keywords found give 1?
        int_pts = 1 if analysis["Interest_Count"] > 0 else 0
        grade += int_pts
        
        # Creativity (Max 2)
        # Question mark or keywords
        creat_pts = 0
        if analysis["Question_Count"] > 0: creat_pts = 2
        elif analysis["Creativity_Count"] > 0: creat_pts = 1
        grade += creat_pts
        
        # Midterm (Max 1)
        mid_pts = 1 if analysis["Midterm_Count"] > 0 else 0
        grade += mid_pts
        
        # Cap logic (Logic + Coverage shouldn't exceed 6, etc)
        # Total
        total = min(grade, 10)
        
        results.append({
            "filename": filename,
            "grade": total,
            "breakdown": {
                "Coverage": cov_pts,
                "Logic": log_pts,
                "Interest": int_pts,
                "Creativity": creat_pts,
                "Midterm": mid_pts
            },
            "analysis": analysis,
            "text_snippet": body[:200].replace("\n", " ")
        })

    # Sort results by filename
    results.sort(key=lambda x: x["filename"])
    
    # Determine Median Coverage Concepts
    all_keywords = []
    for r in results:
        all_keywords.extend(r["analysis"]["Coverage_Keywords"])
    
    from collections import Counter
    common_concepts = Counter(all_keywords).most_common(5)
    
    # Write Report
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("# Grading Report\n\n")
        f.write(f"Common Concepts (Top 5): {', '.join([k for k,v in common_concepts])}\n\n")
        f.write("| File | Total | Cov | Log | Int | Cre | Mid | Key Concepts | Notes |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        
        for r in results:
            bk = r["breakdown"]
            concepts = ", ".join(r["analysis"]["Coverage_Keywords"][:3]) + "..."
            interest_note = "Yes" if bk["Interest"] else "No"
            creat_note = "Q?" if r["analysis"]["Question_Count"] > 0 else ("Key" if bk["Creativity"] else "No")
            mid_note = "Yes" if bk["Midterm"] else "No"
            
            f.write(f"| {r['filename'][:20]}... | **{r['grade']}** | {bk['Coverage']} | {bk['Logic']} | {bk['Interest']} | {bk['Creativity']} | {bk['Midterm']} | {concepts} | Int:{interest_note} Cre:{creat_note} Mid:{mid_note} |\n")

    print(f"Grading complete. Report saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()

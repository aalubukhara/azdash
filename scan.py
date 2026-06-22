import os
import re
import json

MEDIA_DIR = "/home/dns/Videos/scenes/"
THUMB_DIR = "/home/dns/Videos/scenes/images/thumbnails/"
OUTPUT_FILE = "/home/dns/Desktop/azdash/database.json"

def parse_filename(filename):
    name_without_ext, _ = os.path.splitext(filename)
    
    if " - " not in name_without_ext:
        return None
        
    actresses_part, remaining = name_without_ext.split(" - ", 1)
    actresses = [a.strip() for a in actresses_part.split(",")]
    
    year_match = re.search(r"\((\d{4})\)", remaining)
    if year_match:
        year = year_match.group(1)
        remaining = remaining.replace(year_match.group(0), "")
    else:
        year = None

    # --- UPDATED PARSING LOGIC ---
    scene_match = re.search(r"(?:-|\b)(\d{1,2})\b(?!\d)", remaining)
    
    if scene_match:
        scene = scene_match.group(1).zfill(2)
        parts = re.split(r"(?:-\s*)?\b\d{1,2}\b", remaining, maxsplit=1)
        title_part = parts[0]
        desc_part = parts[1] if len(parts) > 1 else ""
    else:
        # Default scene number if missing
        scene = "01" 
        
        # Check if a description exists separated by a dash even without a scene number
        if " - " in remaining:
            title_part, desc_part = remaining.rsplit(" - ", 1)
        else:
            title_part = remaining
            desc_part = ""

    title = re.sub(r'\s+-\s*$', '', title_part).strip()
    title = re.sub(r'\s+', ' ', title)
    description = desc_part.replace("-", "").strip()
    description = re.sub(r'\s+', ' ', description)
    # ------------------------------

    title = re.sub(r'\s+-\s*$', '', title_part).strip()
    title = re.sub(r'\s+', ' ', title)
    description = desc_part.replace("-", "").strip()
    description = re.sub(r'\s+', ' ', description)
    
    # --- WebP Asset Detection Scan Block ---
    thumbnails = []
    if os.path.exists(THUMB_DIR):
        escaped_base = re.escape(name_without_ext)
        thumb_pattern = re.compile(rf"^{escaped_base}\s+-\s+thumb(\d+)\.webp$")
        
        for thumb_file in os.listdir(THUMB_DIR):
            match = thumb_pattern.match(thumb_file)
            if match:
                thumbnails.append(thumb_file)
                
        # Numeric sort based on the specific webp filename frame index
        thumbnails.sort(key=lambda x: int(re.search(r"thumb(\d+)\.webp$", x).group(1)))
    
    return {
        "filename": filename,
        "actresses": actresses,
        "title": title if title else "Unknown Title",
        "year": year,
        "scene": scene,
        "description": description if description else None,
        "thumbnails": thumbnails  
    }

def scan_library():
    library = []
    if not os.path.exists(MEDIA_DIR):
        print(f"Error: {MEDIA_DIR} does not exist.")
        return

    for file in os.listdir(MEDIA_DIR):
        if os.path.isdir(os.path.join(MEDIA_DIR, file)) or file.startswith('.'):
            continue
            
        video_data = parse_filename(file)
        if video_data:
            library.append(video_data)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(library, f, indent=4, ensure_ascii=False)
        
    print(f"Success: Indexed {len(library)} files into WebP-ready database layouts.")

if __name__ == "__main__":
    scan_library()
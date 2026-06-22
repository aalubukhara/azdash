import os
import subprocess
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

VIDEO_DIR = "/home/dns/Videos/scenes"
THUMB_DIR = "/home/dns/Videos/scenes/images/thumbnails"

# Safe processing limit to protect your system memory
MAX_WORKERS = 2

os.makedirs(THUMB_DIR, exist_ok=True)

def get_video_duration(file_path):
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration", 
        "-of", "json", file_path
    ]
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        data = json.loads(result.stdout)
        return float(data['format']['duration'])
    except Exception:
        return None

def extract_frames(file_path):
    filename = os.path.basename(file_path)
    name_without_ext, _ = os.path.splitext(filename)
    
    # Check if a WebP thumbnail already exists to skip re-processing
    first_thumb_check = os.path.join(THUMB_DIR, f"{name_without_ext} - thumb01.webp")
    if os.path.exists(first_thumb_check):
        return f"⏭️ Skipped (Already Exists): {filename}"

    duration = get_video_duration(file_path)
    if not duration:
        return f"❌ Skipped (Duration Error): {filename}"

    # Set up the clean WebP output naming convention
    output_pattern = os.path.join(THUMB_DIR, f"{name_without_ext} - thumb%02d.webp")
    cmd = ["ffmpeg", "-y", "-i", file_path]

    # --- Time-conditional Cadence Selection ---
    if duration <= 10:
        cmd.extend(["-vf", "fps=1/2"])  # Every 2 seconds
        mode_desc = "Every 2s"
    elif duration <= 30:
        cmd.extend(["-vf", "fps=1/5"])  # Every 5 seconds
        mode_desc = "Every 5s"
    elif duration <= 60:
        cmd.extend(["-vf", "fps=1/6"])  # Every 6 seconds
        mode_desc = "Every 6s"
    elif duration <= 90:
        cmd.extend(["-vf", "fps=1/7"])  # Every 7 seconds
        mode_desc = "Every 7s"
    elif duration <= 120:
        cmd.extend(["-vf", "fps=1/8"])  # Every 8 seconds
        mode_desc = "Every 8s"
    else:
        cmd.extend(["-vf", "fps=1/10"]) # Every 10 seconds
        mode_desc = "Every 10s"

    # --- High-Efficiency WebP Compression Arguments ---
    cmd.extend([
        "-vcodec", "libwebp", 
        "-quality", "75", 
        "-vsync", "vfr", 
        output_pattern
    ])

    try:
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return f"✅ Done: {filename} [{mode_desc}]"
    except subprocess.CalledProcessError as e:
        # Extract the deep error log line if the local FFmpeg build lacks WebP support
        lines = [line.strip() for line in e.stderr.decode('utf-8', errors='ignore').split('\n') if line.strip()]
        error_log = lines[-1] if lines else "Codec initialization failed"
        return f"❌ Failed: {filename} | Reason: {error_log}"

def main():
    if not os.path.exists(VIDEO_DIR):
        print(f"Error: {VIDEO_DIR} does not exist.")
        return

    video_files = [os.path.join(VIDEO_DIR, f) for f in os.listdir(VIDEO_DIR) if f.endswith(('.mp4', '.mkv', '.avi', '.mov'))]
    total_files = len(video_files)
    print(f"🚀 Launching WebP Performance Extraction Engine...")
    print(f"Processing {total_files} files...\n")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(extract_frames, f): f for f in video_files}
        
        for index, future in enumerate(as_completed(futures), start=1):
            print(f"[{index}/{total_files}] {future.result()}")

    print("\n🎉 WebP extraction run completed!")

if __name__ == "__main__":
    main()
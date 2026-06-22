import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AZDash Media Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MEDIA_DIR = "/home/dns/Videos/scenes"
DB_FILE = "/home/dns/Desktop/azdash/database.json"

# 1. API Endpoints First
@app.get("/api/scenes")
def get_scenes():
    if not os.path.exists(DB_FILE):
        raise HTTPException(status_code=404, detail="Database file not found. Run scan.py first.")
        
    with open(DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

# 2. Specific Static Asset Folders (Unique Names)
app.mount("/stream", StaticFiles(directory=MEDIA_DIR), name="stream_assets")
app.mount("/thumbnails", StaticFiles(directory="/home/dns/Videos/scenes/images/thumbnails"), name="thumb_assets")

# 3. Global Frontend Catch-All (Exactly Once at the Very Bottom)
app.mount("/", StaticFiles(directory="/home/dns/Desktop/azdash/static", html=True), name="frontend_root")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
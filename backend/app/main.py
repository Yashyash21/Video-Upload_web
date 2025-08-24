from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.routes import auth_routes, video_routes, admin_routes
from app.config import UPLOAD_DIR
import os

# Make sure the upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Create database tables
Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(title="Video App API")

# CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Static mount (uploads folder → /media)
app.mount("/media", StaticFiles(directory=UPLOAD_DIR), name="media")

# Routers
app.include_router(auth_routes.router)
app.include_router(video_routes.router)
app.include_router(admin_routes.router)

# Root endpoint
@app.get("/")
def root():
    return {"message": "Video App API running. Visit /docs or /admin"}

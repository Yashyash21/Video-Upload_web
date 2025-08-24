from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import os, shutil, uuid

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user
from app.config import UPLOAD_DIR

router = APIRouter(prefix="/api/videos", tags=["videos"])


# ✅ Upload a video
@router.post("/upload", response_model=schemas.VideoOut)
async def upload_video(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user)
):
    if not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="Only video files are allowed")

    # Generate safe filename
    ext = os.path.splitext(file.filename)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Save DB record
    video = models.Video(user_id=user.id, video_filename=unique_name)
    db.add(video)
    db.commit()
    db.refresh(video)

    return video


# ✅ Get all videos for logged-in user
@router.get("/", response_model=List[schemas.VideoOut])
def list_videos(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user)
):
    videos = db.query(models.Video).filter(models.Video.user_id == user.id).all()
    return videos


# ✅ Delete a video by ID
@router.delete("/{video_id}")
def delete_video(
    video_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user)
):
    video = db.query(models.Video).filter(
        models.Video.id == video_id,
        models.Video.user_id == user.id
    ).first()

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    # Delete file from disk
    file_path = os.path.join(UPLOAD_DIR, video.video_filename)
    if os.path.exists(file_path):
        os.remove(file_path)

    # Delete from DB
    db.delete(video)
    db.commit()

    return {"message": "Video deleted successfully"}

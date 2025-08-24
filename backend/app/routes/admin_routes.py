# from fastapi import APIRouter, Depends, HTTPException
# from fastapi.responses import HTMLResponse, JSONResponse
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app import models
# from app.config import UPLOAD_DIR
# import os

# router = APIRouter(prefix="/admin", tags=["admin"])

# # Full HTML + JS for admin panel
# ADMIN_HTML = """
# <!DOCTYPE html>
# <html>
# <head>
# <meta charset="utf-8">
# <title>Admin Panel</title>
# <style>
# body { font-family: Arial, sans-serif; padding: 20px; }
# table { border-collapse: collapse; width: 100%; }
# th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
# button { padding: 4px 8px; cursor: pointer; }
# </style>
# </head>
# <body>
# <h1>Admin Panel</h1>
# <h2>Users</h2>
# <div id="users">Loading...</div>
# <h2>Videos</h2>
# <div id="videos">Loading...</div>

# <script>
# async function load() {
#     // Load users
#     const uRes = await fetch('/admin/api/users');
#     const users = await uRes.json();
#     document.getElementById('users').innerHTML = renderUsers(users);

#     // Load videos
#     const vRes = await fetch('/admin/api/videos');
#     const videos = await vRes.json();
#     document.getElementById('videos').innerHTML = renderVideos(videos);
# }

# function renderUsers(users) {
#     if (!users.length) return "<p>No users</p>";
#     let html = "<table><tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Actions</th></tr>";
#     users.forEach(u => {
#         html += `<tr>
#             <td>${u.id}</td>
#             <td>${u.name}</td>
#             <td>${u.email || ''}</td>
#             <td>${u.phone || ''}</td>
#             <td><button onclick="delUser(${u.id})">Delete</button></td>
#         </tr>`;
#     });
#     html += "</table>";
#     return html;
# }

# function renderVideos(videos) {
#     if (!videos.length) return "<p>No videos</p>";
#     let html = "<table><tr><th>ID</th><th>User ID</th><th>Filename</th><th>Time</th><th>Actions</th></tr>";
#     videos.forEach(v => {
#         html += `<tr>
#             <td>${v.id}</td>
#             <td>${v.user_id}</td>
#             <td><a href="/media/${v.video_filename}" target="_blank">${v.video_filename}</a></td>
#             <td>${new Date(v.upload_time).toLocaleString()}</td>
#             <td><button onclick="delVideo(${v.id})">Delete</button></td>
#         </tr>`;
#     });
#     html += "</table>";
#     return html;
# }

# async function delUser(id) {
#     if (!confirm("Delete user " + id + "?")) return;
#     await fetch('/admin/api/users/' + id, { method: 'DELETE' });
#     load();
# }

# async function delVideo(id) {
#     if (!confirm("Delete video " + id + "?")) return;
#     await fetch('/admin/api/videos/' + id, { method: 'DELETE' });
#     load();
# }

# // Initial load
# load();
# </script>
# </body>
# </html>
# """

# @router.get("", response_class=HTMLResponse)
# def admin_page():
#     return HTMLResponse(ADMIN_HTML)

# @router.get("/api/users")
# def api_users(db: Session = Depends(get_db)):
#     users = db.query(models.User).all()
#     out = [{"id": u.id, "name": u.name, "email": u.email, "phone": u.phone} for u in users]
#     return JSONResponse(out)

# @router.get("/api/videos")
# def api_videos(db: Session = Depends(get_db)):
#     videos = db.query(models.Video).all()
#     out = [{"id": v.id, "user_id": v.user_id, "video_filename": v.video_filename, "upload_time": v.upload_time.isoformat()} for v in videos]
#     return JSONResponse(out)

# @router.delete("/api/users/{user_id}")
# def delete_user(user_id: int, db: Session = Depends(get_db)):
#     u = db.query(models.User).filter(models.User.id == user_id).first()
#     if not u: raise HTTPException(status_code=404, detail="User not found")
#     for vid in u.videos:
#         try: os.remove(os.path.join(UPLOAD_DIR, vid.video_filename))
#         except: pass
#     db.delete(u)
#     db.commit()
#     return {"status": "ok"}

# @router.delete("/api/videos/{video_id}")
# def delete_video(video_id: int, db: Session = Depends(get_db)):
#     v = db.query(models.Video).filter(models.Video.id == video_id).first()
#     if not v: raise HTTPException(status_code=404, detail="Video not found")
#     try: os.remove(os.path.join(UPLOAD_DIR, v.video_filename))
#     except: pass
#     db.delete(v)
#     db.commit()
#     return {"status": "ok"}
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.config import UPLOAD_DIR
import os

router = APIRouter(prefix="/admin", tags=["admin"])

# Full HTML + JS for admin panel
ADMIN_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Admin Panel</title>
<style>
body { font-family: Arial, sans-serif; padding: 20px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
button { padding: 4px 8px; cursor: pointer; }
</style>
</head>
<body>
<h1>Admin Panel</h1>
<h2>Users</h2>
<div id="users">Loading...</div>
<h2>Videos</h2>
<div id="videos">Loading...</div>

<!-- Video player -->
<div style="margin-top:20px;">
  <video id="videoPlayer" width="600" controls>
    <source id="videoSource" src="" type="video/mp4">
    Your browser does not support the video tag.
  </video>
</div>

<script>
async function load() {
    // Load users
    const uRes = await fetch('/admin/api/users');
    const users = await uRes.json();
    document.getElementById('users').innerHTML = renderUsers(users);

    // Load videos
    const vRes = await fetch('/admin/api/videos');
    const videos = await vRes.json();
    document.getElementById('videos').innerHTML = renderVideos(videos);
}

function renderUsers(users) {
    if (!users.length) return "<p>No users</p>";
    let html = "<table><tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Actions</th></tr>";
    users.forEach(u => {
        html += `<tr>
            <td>${u.id}</td>
            <td>${u.name}</td>
            <td>${u.email || ''}</td>
            <td>${u.phone || ''}</td>
            <td><button onclick="delUser(${u.id})">Delete</button></td>
        </tr>`;
    });
    html += "</table>";
    return html;
}

function renderVideos(videos) {
    if (!videos.length) return "<p>No videos</p>";
    let html = "<table><tr><th>ID</th><th>User ID</th><th>Filename</th><th>Time</th><th>Actions</th></tr>";
    videos.forEach(v => {
        html += `<tr>
            <td>${v.id}</td>
            <td>${v.user_id}</td>
            <td><a href="#" onclick="playVideo('${v.video_filename}')">${v.video_filename}</a></td>
            <td>${new Date(v.upload_time).toLocaleString()}</td>
            <td><button onclick="delVideo(${v.id})">Delete</button></td>
        </tr>`;
    });
    html += "</table>";
    return html;
}

async function delUser(id) {
    if (!confirm("Delete user " + id + "?")) return;
    await fetch('/admin/api/users/' + id, { method: 'DELETE' });
    load();
}

async function delVideo(id) {
    if (!confirm("Delete video " + id + "?")) return;
    await fetch('/admin/api/videos/' + id, { method: 'DELETE' });
    load();
}

function playVideo(filename) {
    document.getElementById("videoSource").src = "/media/" + filename;
    const player = document.getElementById("videoPlayer");
    player.load();
    player.play();
}

// Initial load
load();
</script>
</body>
</html>
"""

@router.get("", response_class=HTMLResponse)
def admin_page():
    return HTMLResponse(ADMIN_HTML)

@router.get("/api/users")
def api_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    out = [{"id": u.id, "name": u.name, "email": u.email, "phone": u.phone} for u in users]
    return JSONResponse(out)

@router.get("/api/videos")
def api_videos(db: Session = Depends(get_db)):
    videos = db.query(models.Video).all()
    out = [{"id": v.id, "user_id": v.user_id, "video_filename": v.video_filename, "upload_time": v.upload_time.isoformat()} for v in videos]
    return JSONResponse(out)

@router.delete("/api/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    u = db.query(models.User).filter(models.User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    for vid in u.videos:
        try:
            os.remove(os.path.join(UPLOAD_DIR, vid.video_filename))
        except:
            pass
    db.delete(u)
    db.commit()
    return {"status": "ok"}

@router.delete("/api/videos/{video_id}")
def delete_video(video_id: int, db: Session = Depends(get_db)):
    v = db.query(models.Video).filter(models.Video.id == video_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Video not found")
    try:
        os.remove(os.path.join(UPLOAD_DIR, v.video_filename))
    except:
        pass
    db.delete(v)
    db.commit()
    return {"status": "ok"}

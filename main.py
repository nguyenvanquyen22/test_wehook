import os
import json
import shutil
import mimetypes
from datetime import datetime, timezone
from typing import List, Dict, Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.datastructures import UploadFile
from starlette.requests import ClientDisconnect

# =====================================================
# APP SETUP
# =====================================================
app = FastAPI(title="Webhook Monitor")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# IN-MEMORY WEBHOOK LOGS
# =====================================================
WEBHOOK_LOGS: List[Dict] = []
MAX_LOGS = 50


def add_log(data: Dict):
    WEBHOOK_LOGS.insert(0, data)
    del WEBHOOK_LOGS[MAX_LOGS:]


# =====================================================
# TIME UTILS (🔥 CHUẨN TUYỆT ĐỐI)
# =====================================================
def now_utc_iso() -> str:
    """
    Trả ISO 8601 UTC string
    Ví dụ: 2026-02-03T09:37:12.123Z
    """
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


# =====================================================
# FILE UTILS
# =====================================================
def detect_file_type(content_type: Optional[str]) -> str:
    if not content_type:
        return "other"
    if content_type.startswith("image/"):
        return "image"
    if content_type == "application/json":
        return "json"
    if "zip" in content_type:
        return "zip"
    if "csv" in content_type:
        return "csv"
    return "other"


# =====================================================
# UI
# =====================================================
@app.get("/")
def index():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))


# =====================================================
# FILE SERVE
# =====================================================
@app.get("/files/{filename}")
def get_uploaded_file(filename: str):
    filename = os.path.basename(filename)
    file_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    content_type, _ = mimetypes.guess_type(file_path)

    return FileResponse(
        file_path,
        media_type=content_type or "application/octet-stream",
        headers={
            "Content-Disposition": f'inline; filename="{filename}"'
        },
    )


# =====================================================
# GET LOGS
# =====================================================
@app.get("/webhook/logs")
async def get_webhook_logs():
    return {"logs": WEBHOOK_LOGS}


# =====================================================
# DATASET EXPORT WEBHOOK
# =====================================================
@app.post("/webhook/dataset-export")
async def dataset_export_webhook(request: Request):
    if "multipart/form-data" not in request.headers.get("content-type", ""):
        return JSONResponse({"error": "multipart/form-data required"}, status_code=400)

    try:
        form = await request.form()
    except ClientDisconnect:
        return JSONResponse({"status": "client_disconnected"})

    files_info = []
    form_data = {}

    for key, value in form.items():
        if isinstance(value, UploadFile):
            safe_name = os.path.basename(value.filename)
            saved_name = f"{int(datetime.now().timestamp())}_{safe_name}"
            file_path = os.path.join(UPLOAD_DIR, saved_name)

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(value.file, buffer)

            files_info.append({
                "field": key,
                "original_name": value.filename,
                "filename": saved_name,
                "content_type": value.content_type,
                "type": detect_file_type(value.content_type),
                "size": os.path.getsize(file_path),
                "url": f"/files/{saved_name}",
            })
        else:
            form_data[key] = value

    log = {
        "time": now_utc_iso(),   # 🔥 ISO UTC
        "type": "dataset-export",
        "form": form_data,
        "files": files_info,
    }

    add_log(log)
    print(json.dumps(log, indent=2, ensure_ascii=False))
    return JSONResponse({"status": "ok"})


# =====================================================
# MODEL INTEGRATE WEBHOOK
# =====================================================
@app.post("/webhook/model-integrate")
async def model_integrate_webhook(request: Request):
    if "application/json" not in request.headers.get("content-type", ""):
        return JSONResponse({"error": "application/json required"}, status_code=400)

    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "invalid json"}, status_code=400)

    log = {
        "time": now_utc_iso(),   # 🔥 ISO UTC
        "type": "model-integrate",
        "data": data,
    }

    add_log(log)
    print(json.dumps(log, indent=2, ensure_ascii=False))
    return JSONResponse({"status": "ok"})

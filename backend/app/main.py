from __future__ import annotations
import hashlib, os, secrets, uuid
from datetime import datetime
from pathlib import Path
import psycopg
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ExifTags
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

DATA_DIR=Path(os.getenv("ATLAS_DATA_DIR","/atlas-data"))
TOKEN=os.getenv("ATLAS_API_TOKEN","")
DATABASE_URL=os.environ["DATABASE_URL"]
MAX_BYTES=int(os.getenv("ATLAS_MAX_UPLOAD_BYTES",str(1024**3)))
OWNER_ID="00000000-0000-4000-8000-000000000001"
app=FastAPI(title="Atlas API",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:8080","http://127.0.0.1:8080"],allow_methods=["GET","POST"],allow_headers=["Authorization","Content-Type"])

def db():
    return psycopg.connect(DATABASE_URL,row_factory=dict_row)

def authorize(authorization: str|None=Header(default=None)):
    if not TOKEN:
        raise HTTPException(503,"Configure ATLAS_API_TOKEN")
    if not authorization or not secrets.compare_digest(authorization,"Bearer "+TOKEN):
        raise HTTPException(401,"Invalid bearer token")
    return OWNER_ID

def photo_metadata(path:Path):
    result={"captured_at":None,"exif":{}}
    try:
        with Image.open(path) as image:
            tags={ExifTags.TAGS.get(k,str(k)):v for k,v in image.getexif().items()}
            date=tags.get("DateTimeOriginal") or tags.get("DateTime")
            if date:
                try: result["captured_at"]=datetime.strptime(str(date),"%Y:%m:%d %H:%M:%S")
                except ValueError: pass
            result["exif"]={k:str(v)[:200] for k,v in tags.items() if k in {"Make","Model","LensModel","Orientation"}}
    except Exception:
        pass
    return result

@app.get("/api/health")
def health():
    try:
        with db() as conn: conn.execute("SELECT PostGIS_Version()")
        return {"status":"ok","database":"connected","version":app.version}
    except Exception as exc:
        raise HTTPException(503,"Database unavailable: "+type(exc).__name__)

@app.post("/api/media",status_code=201)
async def upload_media(file:UploadFile=File(...),user_id:str=Depends(authorize)):
    name=Path(file.filename or "upload.bin").name
    media_id=str(uuid.uuid4())
    ext=Path(name).suffix.lower()[:12]
    directory=DATA_DIR/"originals"/user_id
    directory.mkdir(parents=True,exist_ok=True)
    target=directory/(media_id+ext)
    digest=hashlib.sha256()
    size=0
    try:
        with target.open("xb") as out:
            while chunk:=await file.read(1024*1024):
                size+=len(chunk)
                if size>MAX_BYTES: raise HTTPException(413,"File exceeds upload limit")
                digest.update(chunk); out.write(chunk)
    except Exception:
        target.unlink(missing_ok=True); raise
    finally:
        await file.close()
    sha=digest.hexdigest()
    mime=file.content_type or "application/octet-stream"
    kind="photo" if mime.startswith("image/") else "video" if mime.startswith("video/") else "other"
    metadata=photo_metadata(target) if kind=="photo" else {"captured_at":None,"exif":{}}
    key=f"originals/{user_id}/{media_id}{ext}"
    try:
        with db() as conn:
            duplicate=conn.execute("SELECT id FROM media_assets WHERE user_id=%s AND sha256=%s",(user_id,sha)).fetchone()
            if duplicate:
                target.unlink(missing_ok=True)
                return {"status":"duplicate","existing_media_id":str(duplicate["id"])}
            conn.execute("""INSERT INTO media_assets
              (id,user_id,media_type,original_filename,storage_key,mime_type,file_size_bytes,sha256,captured_at,exif_json)
              VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
              (media_id,user_id,kind,name,key,mime,size,sha,metadata["captured_at"],Jsonb(metadata["exif"])))
    except Exception:
        target.unlink(missing_ok=True); raise
    return {"id":media_id,"status":"stored","media_type":kind,"filename":name,"size":size,"sha256":sha}

@app.get("/api/media")
def list_media(user_id:str=Depends(authorize)):
    with db() as conn:
        return conn.execute("""SELECT id,media_type,original_filename,file_size_bytes,captured_at,
          original_latitude,original_longitude,created_at FROM media_assets
          WHERE user_id=%s ORDER BY captured_at DESC NULLS LAST LIMIT 500""",(user_id,)).fetchall()

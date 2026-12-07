import os, secrets, tempfile, shutil
from contextlib import asynccontextmanager
from urllib.parse import quote

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from telethon import TelegramClient
from telethon.tl.types import DocumentAttributeFilename

load_dotenv()
API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
CHANNEL = os.environ["CHANNEL"]
if CHANNEL.lstrip("-").isdigit():
    CHANNEL = int(CHANNEL)

client = TelegramClient("tgdrive", API_ID, API_HASH)
security = HTTPBasic()


def auth(cred: HTTPBasicCredentials = Depends(security)):
    ok_u = secrets.compare_digest(cred.username, os.environ.get("APP_USER", "admin"))
    ok_p = secrets.compare_digest(cred.password, os.environ["APP_PASSWORD"])
    if not (ok_u and ok_p):
        raise HTTPException(401, "نام کاربری یا رمز اشتباه است",
                            headers={"WWW-Authenticate": "Basic"})


@asynccontextmanager
async def lifespan(_):
    await client.connect()
    if not await client.is_user_authorized():
        raise SystemExit("اول python login.py را اجرا کن.")
    await client.get_dialogs()  # برای شناخته شدن کانال
    app.state.channel = await client.get_entity(CHANNEL)
    yield
    await client.disconnect()


app = FastAPI(lifespan=lifespan, dependencies=[Depends(auth)])


def file_info(m):
    d = m.document
    name = next((a.file_name for a in d.attributes
                 if isinstance(a, DocumentAttributeFilename)), f"file_{m.id}")
    return {"id": m.id, "name": name, "size": d.size,
            "mime": d.mime_type, "date": m.date.isoformat()}


@app.get("/api/files")
async def list_files():
    out = []
    async for m in client.iter_messages(app.state.channel, limit=2000):
        if m.document:
            out.append(file_info(m))
    return out


@app.post("/api/upload")
async def upload(file: UploadFile):
    name = os.path.basename(file.filename or "file")
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, name)
    try:
        with open(path, "wb") as f:
            shutil.copyfileobj(file.file, f, 1024 * 1024)
        m = await client.send_file(app.state.channel, path, force_document=True)
        return file_info(m)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@app.delete("/api/files/{msg_id}")
async def delete(msg_id: int):
    await client.delete_messages(app.state.channel, [msg_id])
    return {"ok": True}


@app.get("/api/files/{msg_id}/download")
async def download(msg_id: int):
    m = await client.get_messages(app.state.channel, ids=msg_id)
    if not m or not m.document:
        raise HTTPException(404, "فایل پیدا نشد")
    info = file_info(m)
    headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(info['name'])}",
               "Content-Length": str(info["size"])}
    return StreamingResponse(client.iter_download(m.document),
                             media_type=info["mime"] or "application/octet-stream",
                             headers=headers)


@app.get("/")
async def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

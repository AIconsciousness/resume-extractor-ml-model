
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn, json
from extractor import extract_all
from parsers import read_any
from pathlib import Path

app = FastAPI(title="Resume Extractor", version="1.0.0")

# preload vocab
VOCAB = json.loads(Path("skills_vocab.json").read_text(encoding="utf-8"))

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/extract")
async def extract(file: UploadFile = File(...)):
    # Save to temp and read
    data = await file.read()
    tmp_path = Path("tmp_upload_" + file.filename)
    tmp_path.write_bytes(data)
    try:
        text, ext = read_any(str(tmp_path))
        result = extract_all(text, VOCAB)
        return JSONResponse({"ok": True, "ext": ext, "result": result})
    finally:
        try:
            tmp_path.unlink()
        except Exception:
            pass

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)

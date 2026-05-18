import os
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from src.video_processor import VideoProcessor
from src.ai_analyzer import VideoAnalyzer
from src.azure_storage import AzureStorageClient
from src.config import INPUT_DIR, OUTPUT_DIR, APP_PORT

app = FastAPI(
    title="Video Editor AI",
    description="AI 驱动的自动视频剪辑服务",
    version="1.0.0",
)


class EditRequest(BaseModel):
    filename: str
    ai_provider: str = "anthropic"
    scene_interval: float = 5.0


@app.get("/")
def root():
    return {"status": "ok", "message": "Video Editor AI is running"}


@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    """上传视频素材"""
    allowed = {".mp4", ".avi", ".mov", ".mkv"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}")

    os.makedirs(INPUT_DIR, exist_ok=True)
    save_path = os.path.join(INPUT_DIR, file.filename)

    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return {"message": "上传成功", "filename": file.filename}


@app.post("/analyze")
def analyze_video(request: EditRequest):
    """分析视频并返回 AI 剪辑建议"""
    video_path = os.path.join(INPUT_DIR, request.filename)
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="视频文件未找到")

    with VideoProcessor(video_path) as processor:
        metadata = processor.get_metadata()
        scenes = processor.extract_scenes(interval=request.scene_interval)
        scene_changes = processor.detect_scene_changes()

    analyzer = VideoAnalyzer(provider=request.ai_provider)
    suggestions = analyzer.analyze_scenes(scenes)
    clip_suggestions = analyzer.suggest_clips({**metadata, "scene_changes": scene_changes})

    return {
        "metadata": metadata,
        "scene_changes": scene_changes,
        "ai_suggestions": suggestions,
        "clip_suggestions": clip_suggestions,
    }


@app.post("/edit")
def auto_edit_video(request: EditRequest):
    """根据 AI 建议自动剪辑视频"""
    video_path = os.path.join(INPUT_DIR, request.filename)
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="视频文件未找到")

    with VideoProcessor(video_path) as processor:
        metadata = processor.get_metadata()
        scenes = processor.extract_scenes(interval=request.scene_interval)

    analyzer = VideoAnalyzer(provider=request.ai_provider)
    suggestions = analyzer.analyze_scenes(scenes)

    keep_timestamps = suggestions.get("keep", [])
    if not keep_timestamps:
        raise HTTPException(status_code=422, detail="AI 未能生成有效的剪辑方案")

    keep_segments = []
    for ts in keep_timestamps:
        keep_segments.append((ts, ts + request.scene_interval))

    output_filename = f"edited_{request.filename}"
    with VideoProcessor(video_path) as processor:
        output_path = processor.auto_edit(keep_segments, output_filename)

    return {
        "message": "剪辑完成",
        "output_file": output_filename,
        "output_path": output_path,
    }


@app.get("/download/{filename}")
def download_video(filename: str):
    """下载剪辑完成的视频"""
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="输出文件未找到")
    return FileResponse(file_path, media_type="video/mp4", filename=filename)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=APP_PORT, reload=False)

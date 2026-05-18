import os
import cv2
from moviepy.editor import VideoFileClip, concatenate_videoclips
from src.config import OUTPUT_DIR, TEMP_DIR, DEFAULT_FPS


class VideoProcessor:
    """核心视频处理模块：分析、剪辑、拼接"""

    def __init__(self, video_path: str):
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")
        self.video_path = video_path
        self.clip = VideoFileClip(video_path)

    def get_metadata(self) -> dict:
        """获取视频元数据"""
        return {
            "path": self.video_path,
            "filename": os.path.basename(self.video_path),
            "duration": round(self.clip.duration, 2),
            "fps": self.clip.fps,
            "size": self.clip.size,
            "width": self.clip.size[0],
            "height": self.clip.size[1],
        }

    def extract_scenes(self, interval: float = 5.0) -> list[dict]:
        """
        按时间间隔提取场景信息

        :param interval: 场景间隔秒数
        :return: 场景描述列表
        """
        scenes = []
        duration = self.clip.duration
        t = 0.0
        while t < duration:
            end = min(t + interval, duration)
            scenes.append({
                "timestamp": round(t, 2),
                "duration": round(end - t, 2),
                "description": f"场景 {len(scenes) + 1}（{t:.1f}s - {end:.1f}s）",
            })
            t += interval
        return scenes

    def cut_clip(self, start: float, end: float) -> VideoFileClip:
        """截取视频片段"""
        end = min(end, self.clip.duration)
        return self.clip.subclip(start, end)

    def auto_edit(self, keep_segments: list[tuple[float, float]], output_filename: str) -> str:
        """
        根据保留片段列表自动剪辑并拼接

        :param keep_segments: [(start, end), ...] 需要保留的时间段
        :param output_filename: 输出文件名（不含路径）
        :return: 输出文件完整路径
        """
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        clips = [self.clip.subclip(s, min(e, self.clip.duration)) for s, e in keep_segments]

        if not clips:
            raise ValueError("没有可用的剪辑片段")

        final_clip = concatenate_videoclips(clips, method="compose")
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        final_clip.write_videofile(
            output_path,
            fps=DEFAULT_FPS,
            codec="libx264",
            audio_codec="aac",
            verbose=False,
            logger=None,
        )
        final_clip.close()
        return output_path

    def detect_scene_changes(self, threshold: float = 30.0) -> list[float]:
        """
        使用 OpenCV 检测场景切换点

        :param threshold: 帧差阈值（越小越敏感）
        :return: 场景切换时间点列表（秒）
        """
        cap = cv2.VideoCapture(self.video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        prev_frame = None
        scene_changes = []
        frame_idx = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if prev_frame is not None:
                diff = cv2.absdiff(prev_frame, gray)
                score = diff.mean()
                if score > threshold:
                    scene_changes.append(round(frame_idx / fps, 2))
            prev_frame = gray
            frame_idx += 1

        cap.release()
        return scene_changes

    def close(self):
        self.clip.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

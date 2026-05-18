import os
import json
import anthropic
import openai
from src.config import ANTHROPIC_API_KEY, OPENAI_API_KEY


class VideoAnalyzer:
    """使用 AI 分析视频内容，提供剪辑建议"""

    def __init__(self, provider: str = "anthropic"):
        self.provider = provider
        if provider == "anthropic":
            self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        else:
            self.client = openai.OpenAI(api_key=OPENAI_API_KEY)

    def analyze_scenes(self, scene_descriptions: list[dict]) -> dict:
        """
        分析场景列表，返回 AI 推荐的剪辑方案

        :param scene_descriptions: 每个场景的描述信息列表
            示例: [{"timestamp": 0.0, "duration": 5.0, "description": "开场白"}]
        :return: AI 推荐的剪辑方案
        """
        prompt = f"""你是一个专业的视频剪辑师。以下是视频中各个场景的描述：

{json.dumps(scene_descriptions, ensure_ascii=False, indent=2)}

请分析这些场景，并给出：
1. 推荐保留的场景（timestamp 列表）
2. 建议删除的场景及原因
3. 整体剪辑建议
4. 推荐的视频时长

请以 JSON 格式返回，格式如下：
{{
  "keep": [0.0, 10.5, ...],
  "remove": [{{"timestamp": 5.0, "reason": "..."}}],
  "suggestions": "整体建议",
  "recommended_duration": 60
}}"""

        if self.provider == "anthropic":
            message = self.client.messages.create(
                model="claude-opus-4-5",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            response_text = message.content[0].text
        else:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
            )
            response_text = response.choices[0].message.content

        try:
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            return json.loads(response_text[start:end])
        except (json.JSONDecodeError, ValueError):
            return {"raw_response": response_text}

    def suggest_clips(self, video_metadata: dict) -> list[dict]:
        """
        根据视频元数据，建议自动剪辑片段

        :param video_metadata: 视频元数据（时长、分辨率等）
        :return: 推荐的剪辑片段列表
        """
        prompt = f"""你是一个专业的视频剪辑师。视频信息如下：

{json.dumps(video_metadata, ensure_ascii=False, indent=2)}

请根据视频时长和内容类型，推荐最佳的素材剪辑点。
以 JSON 数组格式返回，每个对象包含：
- start: 开始时间（秒）
- end: 结束时间（秒）
- reason: 选择原因
"""
        if self.provider == "anthropic":
            message = self.client.messages.create(
                model="claude-opus-4-5",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            response_text = message.content[0].text
        else:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
            )
            response_text = response.choices[0].message.content

        try:
            start = response_text.find("[")
            end = response_text.rfind("]") + 1
            return json.loads(response_text[start:end])
        except (json.JSONDecodeError, ValueError):
            return []

from __future__ import annotations

import subprocess
from pathlib import Path

from video_agent.config import SETTINGS

GENERAL_VISUAL_PROMPT = """只根据图片中确实可见的内容做通用画面识别，不做主题或风格评价。
用中文简洁描述：画面内容、场景、人物/主体、动作、可见物体、景别/构图、镜头是否明显运动、光线、可见文字、识别不确定之处。
不要猜图片之外的信息。不要判断是否值得剪辑。"""


class LlamaVisionBackend:
    def __init__(self, threads: int = SETTINGS.threads) -> None:
        self.threads = threads

    def describe_image(self, image: Path) -> str:
        command = [
            str(SETTINGS.llama_mtmd), "-m", str(SETTINGS.model), "--mmproj", str(SETTINGS.mmproj),
            "--image", str(image), "-p", GENERAL_VISUAL_PROMPT, "-n", "180", "-t", str(self.threads),
            "-c", "4096", "--no-mmproj-offload",
        ]
        try:
            result = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        except FileNotFoundError as exc:
            raise RuntimeError(f"找不到 llama.cpp：{SETTINGS.llama_mtmd}") from exc
        except subprocess.CalledProcessError as exc:
            detail = (exc.stderr or exc.stdout or str(exc)).strip()
            raise RuntimeError(f"本地视觉模型执行失败：{detail[-2000:]}") from exc
        return result.stdout.strip()


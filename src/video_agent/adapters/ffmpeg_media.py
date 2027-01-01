from __future__ import annotations

import json
import subprocess
from pathlib import Path

from video_agent.config import SETTINGS


def _run(args: list[str]) -> str:
    try:
        result = subprocess.run(args, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as exc:
        raise RuntimeError(f"找不到可执行文件：{args[0]}") from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or str(exc)).strip()
        raise RuntimeError(f"命令执行失败：{detail[-2000:]}") from exc
    return result.stdout.strip()


class FFmpegMediaBackend:
    def probe(self, video: Path) -> dict:
        raw = _run([
            str(SETTINGS.ffprobe), "-v", "error", "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of", "json", str(video),
        ])
        return json.loads(raw)

    def extract_frames(self, video: Path, output_dir: Path, interval: int, max_frames: int, width: int = 640) -> list[Path]:
        if interval <= 0:
            raise ValueError("抽帧间隔必须大于 0")
        if max_frames <= 0:
            raise ValueError("max_frames 必须大于 0")
        output_dir.mkdir(parents=True, exist_ok=True)
        for old in output_dir.glob("frame_*.jpg"):
            old.unlink()
        _run([
            str(SETTINGS.ffmpeg), "-hide_banner", "-loglevel", "error", "-i", str(video),
            "-vf", f"fps=1/{interval},scale={width}:-2", "-frames:v", str(max_frames), "-q:v", "3",
            str(output_dir / "frame_%03d.jpg"),
        ])
        return sorted(output_dir.glob("frame_*.jpg"))


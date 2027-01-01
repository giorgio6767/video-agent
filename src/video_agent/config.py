from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _path_from_env(name: str, default: str) -> Path:
    return Path(os.environ.get(name, default)).expanduser()


@dataclass(frozen=True)
class Settings:
    ffmpeg: Path = _path_from_env("VIDEO_AGENT_FFMPEG", r"D:\soft\ffmpeg\bin\ffmpeg.exe")
    ffprobe: Path = _path_from_env("VIDEO_AGENT_FFPROBE", r"D:\soft\ffmpeg\bin\ffprobe.exe")
    llama_mtmd: Path = _path_from_env("VIDEO_AGENT_LLAMA_MTMD", r"D:\AI-Video\tools\llama.cpp\llama-mtmd-cli.exe")
    model: Path = _path_from_env(
        "VIDEO_AGENT_MODEL",
        r"D:\AI-Video\models\Qwen2.5-VL-3B-Instruct-GGUF\Qwen2.5-VL-3B-Instruct-Q4_K_M.gguf",
    )
    mmproj: Path = _path_from_env(
        "VIDEO_AGENT_MMPROJ",
        r"D:\AI-Video\models\Qwen2.5-VL-3B-Instruct-GGUF\mmproj-Qwen2.5-VL-3B-Instruct-Q8_0.gguf",
    )
    threads: int = int(os.environ.get("VIDEO_AGENT_THREADS", "8"))


SETTINGS = Settings()


from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol


class MediaBackend(Protocol):
    def probe(self, video: Path) -> dict[str, Any]: ...
    def extract_frames(self, video: Path, output_dir: Path, interval: int, max_frames: int, width: int) -> list[Path]: ...


class VisionBackend(Protocol):
    def describe_image(self, image: Path) -> str: ...


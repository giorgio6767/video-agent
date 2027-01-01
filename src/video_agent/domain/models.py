from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class FrameDescription:
    frame_id: str
    timestamp_seconds_approx: float
    image: str
    visual_description: str


@dataclass(frozen=True)
class MediaCatalog:
    schema_version: str
    source_video: str
    duration_seconds: float
    video_metadata: dict[str, Any]
    analysis_type: str
    sampling_interval_seconds: int
    frames: list[FrameDescription] = field(default_factory=list)
    note: str = "通用画面识别；不包含主题匹配或风格判断。"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_catalog(catalog: MediaCatalog) -> None:
    if not catalog.source_video:
        raise ValueError("source_video 不能为空")
    if catalog.duration_seconds < 0:
        raise ValueError("duration_seconds 不能为负数")
    if catalog.sampling_interval_seconds <= 0:
        raise ValueError("sampling_interval_seconds 必须大于 0")
    seen: set[str] = set()
    for frame in catalog.frames:
        if frame.frame_id in seen:
            raise ValueError(f"重复 frame_id: {frame.frame_id}")
        seen.add(frame.frame_id)
        if frame.timestamp_seconds_approx < 0 or frame.timestamp_seconds_approx > catalog.duration_seconds + 1:
            raise ValueError(f"帧时间戳越界: {frame.frame_id}")
        if not Path(frame.image).is_file():
            raise ValueError(f"帧图片不存在: {frame.image}")


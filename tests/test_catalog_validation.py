from pathlib import Path

import pytest

from video_agent.domain.models import FrameDescription, MediaCatalog, validate_catalog


def test_catalog_rejects_missing_frame_file(tmp_path: Path) -> None:
    catalog = MediaCatalog(
        schema_version="0.1",
        source_video="source.mp4",
        duration_seconds=10,
        video_metadata={},
        analysis_type="general_visual_recognition_only",
        sampling_interval_seconds=5,
        frames=[FrameDescription("frame_001", 0, str(tmp_path / "missing.jpg"), "description")],
    )
    with pytest.raises(ValueError, match="帧图片不存在"):
        validate_catalog(catalog)


def test_catalog_accepts_existing_frame(tmp_path: Path) -> None:
    image = tmp_path / "frame.jpg"
    image.write_bytes(b"test")
    catalog = MediaCatalog(
        schema_version="0.1",
        source_video="source.mp4",
        duration_seconds=10,
        video_metadata={},
        analysis_type="general_visual_recognition_only",
        sampling_interval_seconds=5,
        frames=[FrameDescription("frame_001", 0, str(image), "description")],
    )
    validate_catalog(catalog)


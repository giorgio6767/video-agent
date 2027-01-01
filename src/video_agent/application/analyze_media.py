'''输入视频
→ 检查参数
→ 获取视频信息
→ 抽帧
→ 每帧调用视觉模型识别
→ 组织成结构化结果
→ 校验结果
→ 保存 catalog.json
→ 返回结果文件路径'''

from __future__ import annotations

import json
from pathlib import Path

from video_agent.domain.models import FrameDescription, MediaCatalog, validate_catalog
from video_agent.ports.backends import MediaBackend, VisionBackend


def analyze_media(
    video: Path,    #要分析的视频路径
    output_dir: Path,   #输出目录
    interval: int,      #抽帧间隔
    max_frames: int,    #最大分析帧数
    media_backend: MediaBackend,    #负责处理视频的工具
    vision_backend: VisionBackend,  #负责识别图片的工具
) -> Path:
    #规范化视频路径
    video = video.expanduser().resolve()

    if not video.is_file():
        raise FileNotFoundError(f"找不到视频：{video}")
    if interval <= 0:
        raise ValueError("interval 必须大于 0")
    if max_frames <= 0:
        raise ValueError("max_frames 必须大于 0")

    output_dir = output_dir.expanduser().resolve()
    frames_dir = output_dir / "frames"
    output_dir.mkdir(parents=True, exist_ok=True)
    #处理视频
    metadata = media_backend.probe(video)
    #获取视频时长
    duration = float(metadata.get("format", {}).get("duration", 0))
    #抽帧
    images = media_backend.extract_frames(video, frames_dir, interval, max_frames, 640)

    #对每一帧调用视觉模型识别，并组织成结构化结果
    frame_records: list[FrameDescription] = []
    #对每一帧调用视觉模型识别
    for index, image in enumerate(images, start=1):
        timestamp = min(float((index - 1) * interval), duration)
        print(f"分析第 {index}/{len(images)} 帧（约 {timestamp:.0f} 秒）…")
        description = vision_backend.describe_image(image)
        frame_records.append(FrameDescription(
            frame_id=f"frame_{index:03d}",
            timestamp_seconds_approx=timestamp,
            image=str(image),
            visual_description=description,
        ))

    #组织成结构化结果
    catalog = MediaCatalog(
        schema_version="0.1",
        source_video=str(video),
        duration_seconds=duration,
        video_metadata=metadata,
        analysis_type="general_visual_recognition_only",
        sampling_interval_seconds=interval,
        frames=frame_records,
        note="只记录通用画面识别，不包含主题匹配或风格判断；稀疏抽样不等同于完整镜头分析。",
    )
    #校验 catalog 的结构和内容是否符合预期
    validate_catalog(catalog)
    #保存 catalog.json
    target = output_dir / "catalog.json"
    target.write_text(json.dumps(catalog.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return target


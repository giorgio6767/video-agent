from __future__ import annotations

import argparse
from pathlib import Path

from video_agent.adapters.ffmpeg_media import FFmpegMediaBackend
from video_agent.adapters.llama_vision import LlamaVisionBackend
from video_agent.application.analyze_media import analyze_media

#定义这个程序允许用户在命令行里输入哪些参数，以及这些参数应该怎么解析。
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="通用视频画面识别：FFmpeg 抽帧 + 本地 Qwen-VL 描述")
    parser.add_argument("video", type=Path, help="输入视频文件")
    parser.add_argument("--interval", type=int, default=45, help="抽帧间隔秒数，默认 45")
    parser.add_argument("--max-frames", type=int, default=3, help="最多分析帧数，默认 3")
    parser.add_argument("--output", type=Path, default=Path("workspace/projects/demo"), help="项目输出目录")
    return parser


def main() -> None:
    #创建一个命令行参数解析器，并解析用户输入的参数。
    args = build_parser().parse_args()
    #调用视频分析的业务流程，将用户输入的视频文件、输出目录、抽帧间隔和最大分析帧数传递给 analyze_media 函数，同时指定使用 FFmpeg 作为媒体处理后端，使用 LlamaVision 作为视觉分析后端。
    target = analyze_media(
        video=args.video,
        output_dir=args.output,
        interval=args.interval,
        max_frames=args.max_frames,
        media_backend=FFmpegMediaBackend(),
        vision_backend=LlamaVisionBackend(),
    )
    print(f"完成：{target}")


if __name__ == "__main__":
    main()


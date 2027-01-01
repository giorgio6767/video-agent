# Video Agent：可扩展的视频剪辑工作流

这是一个 **local-first、模块化单体** 项目。当前只实现第一阶段：

```text
视频 → FFmpeg 抽帧 → 本地 Qwen2.5-VL 描述画面 → catalog.json
```

它故意不把“健身”“忧郁”“蓝色调”等偏好写进通用识别层。后续主题匹配、风格选择、时间线和渲染都应当是独立阶段。

## 为什么这样拆

项目的长期边界是：

```text
画面识别：看到了什么？
主题策划：哪些素材服务当前主题？
风格设计：这些素材怎样呈现？
时间线：具体怎样排列和裁切？
渲染：怎样生成并校验成片？
```

当前代码已经把第一阶段拆成：

```text
src/video_agent/
├─ domain/       # 数据结构和校验，不依赖 FFmpeg 或模型
├─ ports/        # 后端抽象接口
├─ adapters/     # FFmpeg 与 llama.cpp 的具体实现
├─ application/  # 用例和工作流编排
└─ cli/          # 命令行入口
```

以后新增主题、风格或 MCP 时，不需要把所有逻辑重新塞回一个脚本。

## 在 VS Code 运行

在 VS Code 打开 `D:\AI-Video\video-agent`，然后在终端执行：

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m video_agent.cli.main --help
```

跑一个很小的测试：

```powershell
python -m video_agent.cli.main `
  "D:\AI-Video\mp4\video_vlog｜在法国的居家生活_0.mp4" `
  --interval 45 `
  --max-frames 3 `
  --output "workspace\projects\demo"
```

结果会写入：

```text
workspace/projects/demo/catalog.json
workspace/projects/demo/frames/
```

如果之后安装了开发依赖，可以运行测试：

```powershell
python -m pip install pytest
python -m pytest -q
```

当前环境没有预装 pytest；源码已用 `python -m compileall -q src` 做语法检查，并完成过一次单帧端到端冒烟运行。

分析完整一些：

```powershell
python -m video_agent.cli.main `
  "D:\AI-Video\mp4\video_vlog｜在法国的居家生活_0.mp4" `
  --interval 20 `
  --max-frames 8 `
  --output "workspace\projects\france-demo"
```

## 本机依赖路径

默认配置在 `src/video_agent/config.py`，也可以用环境变量覆盖：

- `VIDEO_AGENT_FFMPEG`
- `VIDEO_AGENT_FFPROBE`
- `VIDEO_AGENT_LLAMA_MTMD`
- `VIDEO_AGENT_MODEL`
- `VIDEO_AGENT_MMPROJ`
- `VIDEO_AGENT_THREADS`

这样项目未来换电脑、换模型或换 FFmpeg，不需要修改业务代码。

## 当前阶段的输出

`catalog.json` 只包含：

- 视频元数据；
- 抽帧时间；
- 帧文件路径；
- 本地视觉模型对画面的通用描述；
- 分析版本和抽样策略。

它不包含：

- 是否适合某种风格；
- 是否应该保留；
- 音乐选择；
- 最终剪辑顺序。

## 下一阶段路线

1. **镜头检测**：从固定间隔抽帧升级为 PySceneDetect/FFmpeg 镜头边界 + 每个镜头代表帧。
2. **结构化识别**：让模型输出经过校验的字段，而不是只有一大段文本。
3. **主题匹配**：新增 `theme_brief.json` 和 `match_theme` 用例。
4. **剪辑计划**：生成 `edit_plan.json`，记录每个镜头的角色、理由和置信度。
5. **风格配置**：新增 `styles/*.yaml`，与主题独立。
6. **时间线与渲染**：生成经过校验的 `timeline.json`，由 FFmpeg 适配器渲染预览和成片。
7. **MCP**：最后把稳定的应用用例包装成 `probe_media`、`analyze_visuals`、`create_edit_plan`、`render_preview` 等工具。

不要先做一个万能的 `auto_edit_video` 工具，也不要让模型直接生成任意 shell 命令。
